from typing import List, Dict, Any


def to_study_response(
    filename: str,
    text_length: int,
    study_materials: Dict[str, Any],
) -> Dict[str, Any]:
    """
    根据学习资料内容封装统一响应结构。
    目前 routes 直接返回 dict，此处预留统一封装的能力，方便未来扩展。
    """
    return {
        "filename": filename,
        "text_length": text_length,
        "study_materials": study_materials,
    }

