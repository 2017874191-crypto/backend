from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename

from ..utils.text_cleaner import (
    clean_text,
    extract_text_from_pdf,
    extract_text_from_image,
    fetch_and_extract_text_from_url,
)
from ..services.study_generator import generate_study_materials

bp = Blueprint("files", __name__)


@bp.route("/upload-text", methods=["POST"])
def upload_text():
    """
    接收材料（文件、文本或 URL），提取文字并生成学习资料。
    """
    target_language = request.form.get("target_language", "").strip() or "Spanish"
    level = request.form.get("level", "").strip().lower() or "beginner"
    purpose = request.form.get("purpose", "").strip() or None

    raw_text_input = request.form.get("raw_text", "") or ""
    url_input = request.form.get("url", "") or ""

    extracted_text = ""
    filename = None
    source_type = None

    # 1. 优先处理文件上传
    if "file" in request.files and request.files["file"].filename:
        file = request.files["file"]
        filename = secure_filename(file.filename)
        lower_name = filename.lower()
        source_type = "file"

        try:
            if lower_name.endswith((".txt", ".md", ".csv")):
                # 按文本文件处理
                content_bytes = file.read()
                extracted_text = content_bytes.decode("utf-8", errors="ignore")
            elif lower_name.endswith(".pdf"):
                extracted_text = extract_text_from_pdf(file)
            elif lower_name.endswith((".jpg", ".jpeg", ".png")):
                extracted_text = extract_text_from_image(file)
            else:
                return (
                    jsonify(
                        {
                            "detail": "不支持的文件类型，目前支持：.txt/.md/.csv/.pdf/.jpg/.jpeg/.png",
                        }
                    ),
                    400,
                )
        except Exception as exc:  # noqa: BLE001
            return (
                jsonify({"detail": f"文件解析失败：{str(exc) or '未知错误'}"}),
                500,
            )

    # 2. 若无文件，则尝试使用复制的文本
    elif raw_text_input.strip():
        extracted_text = raw_text_input
        source_type = "raw_text"

    # 3. 若也没有文本，则尝试 URL
    elif url_input.strip():
        try:
            extracted_text = fetch_and_extract_text_from_url(url_input.strip())
            filename = url_input.strip()
            source_type = "url"
        except Exception as exc:  # noqa: BLE001
            return (
                jsonify({"detail": f"网页抓取或解析失败：{str(exc) or '未知错误'}"}),
                500,
            )

    else:
        return (
            jsonify({"detail": "请至少提供 file、raw_text 或 url 其中之一作为输入。"}),
            400,
        )

    cleaned_text = clean_text(extracted_text)

    if not cleaned_text:
        # 对图片类文件给出更友好的提示
        if filename and filename.lower().endswith((".jpg", ".jpeg", ".png")):
            return (
                jsonify(
                    {
                        "detail": "图片暂未接入 OCR 识别，当前无法从图片中提取文字。",
                    }
                ),
                400,
            )

        return jsonify({"detail": "输入内容为空或未能成功提取文字。"}), 400

    study_materials = generate_study_materials(
        cleaned_text,
        target_language=target_language,
        level=level,
        purpose=purpose,
    )

    return jsonify(
        {
            "filename": filename,
            "source_type": source_type,
            "text_length": len(cleaned_text),
            "target_language": target_language,
            "level": level,
            "purpose": purpose,
            "study_materials": study_materials,
        }
    ), 200

