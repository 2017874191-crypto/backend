from typing import Dict, List, Optional


def _level_hint(level: str) -> str:
    """
    根据学习水平生成一段说明文本。
    """
    normalized = (level or "").lower()

    if normalized in {"beginner", "a1", "a2", "zero"}:
        return (
            "学习者为零基础/初级水平，请用非常简单的中文解释概念，"
            "多举生活化的例子，不要一次出现太长的目标语言句子。"
        )
    if normalized in {"intermediate", "b1", "b2"}:
        return (
            "学习者为中级水平，可以适当增加目标语言原句的比例，"
            "重点说明语法和表达差异，鼓励学习者自行概括。"
        )
    if normalized in {"advanced", "c1", "c2"}:
        return (
            "学习者为高级水平，可以使用较专业的术语和长句，"
            "多设计开放性问题和翻译/改写练习，减少过度直白的中文讲解。"
        )

    # 默认视为初级
    return (
        "默认按初级学习者处理，解释时尽量使用简单中文，"
        "必要时给出目标语言原句和对应的中文翻译。"
    )


def _split_to_blocks(text: str) -> List[Dict]:
    """
    按空行拆分段落。
    """
    raw = text.strip()
    if not raw:
        return []

    # 按空行拆段落
    parts = [p.strip() for p in raw.split("\n\n") if p.strip()]
    if not parts:
        parts = [raw]

    blocks: List[Dict] = []
    for idx, paragraph in enumerate(parts, start=1):
        blocks.append(
            {
                "blockId": f"b{idx}",
                "type": "paragraph",
                "raw_text": paragraph,
            }
        )
    return blocks


def _split_to_sentences(block_text: str, target_language: str) -> List[str]:
    """
    在段落内按句末标点和换行切句。
    """
    del target_language  # 目前未使用，预留给未来按语言定制

    buf: List[str] = []
    sentences: List[str] = []

    def flush():
        nonlocal buf
        sentence = "".join(buf).strip()
        if sentence:
            sentences.append(sentence)
        buf = []

    sentence_endings = set("。！？!?")

    for ch in block_text:
        if ch == "\n":
            # 单行换行也视作一个句子的边界
            flush()
            continue
        buf.append(ch)
        if ch in sentence_endings:
            flush()

    flush()
    return sentences


def _split_to_tokens(sentence_text: str, target_language: str) -> List[str]:
    """
    按空格或固定长度字符块拆分句子。
    """
    normalized_lang = (target_language or "").lower()

    # 如果有空格，优先按空格拆
    if " " in sentence_text:
        tokens = [t for t in sentence_text.split() if t.strip()]
        return tokens

    # 对部分不以空格分词的语言做一个很粗的“字符块”拆分
    chunk_size = 4 if normalized_lang in {"thai", "lao", "khmer"} else 3
    text = sentence_text.strip()
    if not text:
        return []
    return [text[i : i + chunk_size] for i in range(0, len(text), chunk_size)]


def _build_blocks_with_structure(
    text: str,
    target_language: str,
) -> Dict[str, List[Dict]]:
    """
    构造包含段落、句子和词级别 ID 的结构化 blocks。
    """
    blocks_meta = _split_to_blocks(text)
    blocks: List[Dict] = []
    sentences_flat: List[Dict] = []

    for b_index, block in enumerate(blocks_meta, start=1):
        paragraph_text = block["raw_text"]
        sentence_texts = _split_to_sentences(paragraph_text, target_language)
        sentences: List[Dict] = []

        for s_index, s_text in enumerate(sentence_texts, start=1):
            token_texts = _split_to_tokens(s_text, target_language)

            # 为 blocks 结构构造精简 token 列表
            tokens_for_block = [
                {
                    "tokenId": f"b{b_index}_s{s_index}_t{t_index}",
                    "text": t_text,
                }
                for t_index, t_text in enumerate(token_texts, start=1)
            ]

            # 为 sentences 结构构造包含偏移信息的 token 列表
            position_tokens: List[Dict] = []
            cursor = 0
            for t_text in token_texts:
                start_char = cursor
                end_char = start_char + len(t_text)
                position_tokens.append(
                    {
                        "text": t_text,
                        "lemma": t_text,
                        "pos": None,
                        "morph": None,
                        "dep": None,
                        "head": 0,
                        "start_char": start_char,
                        "end_char": end_char,
                    }
                )
                cursor = end_char

            sentence_id = f"b{b_index}_s{s_index}"

            sentences.append(
                {
                    "sentenceId": sentence_id,
                    "text": s_text,
                    "tokens": tokens_for_block,
                }
            )

            sentences_flat.append(
                {
                    "id": sentence_id,
                    "text": s_text,
                    "tokens": position_tokens,
                }
            )

        blocks.append(
            {
                "blockId": f"b{b_index}",
                "type": block.get("type", "paragraph"),
                "sentences": sentences,
            }
        )

    return {"blocks": blocks, "sentences": sentences_flat}


def generate_study_materials(
    text: str,
    target_language: str = "Spanish",
    level: str = "beginner",
    purpose: Optional[str] = None,
) -> Dict:
    """
    根据输入文本和学习配置构造学习资料结果。
    """

    approx_words = len(text) // 2
    level_hint = _level_hint(level)

    learning_profile: Dict[str, Optional[str]] = {
        "target_language": target_language,
        "level": level,
        "purpose": purpose,
        "level_hint_zh": level_hint,
    }

    outline: List[str] = [
        "一、文本整体概要",
        "二、重要概念与术语",
        "三、关键结论与应用方向",
    ]

    key_points: List[str] = [
        "关键点 1：根据原文梳理核心主题和论点。",
        "关键点 2：识别文中出现频率较高的概念和名词。",
        "关键点 3：关注作者给出的结论、建议或未来展望。",
    ]

    qa: List[Dict[str, str]] = [
        {
            "question": "本篇文本的主要讨论主题是什么？",
            "answer": "根据原文内容，概括出 1~2 句话的核心主题描述。",
        },
        {
            "question": "文中出现的关键术语有哪些？各自大致含义是什么？",
            "answer": "列出主要术语，并用自己的话进行简单解释。",
        },
    ]

    suggested_plan: List[str] = [
        "第一步：快速通读全文，了解大概结构和主旨。",
        "第二步：结合提纲，分段精读每一部分内容并做笔记。",
        "第三步：尝试回答自测问答，检查对核心内容的掌握情况。",
        "第四步：根据需要，整理个人总结或思维导图加深记忆。",
    ]

    structured = _build_blocks_with_structure(text, target_language)

    return {
        "learning_profile": learning_profile,
        "summary": (
            f"本文本大约包含 {approx_words} 个词语，"
            f"目标学习语言为 {target_language}，当前按 {level} 水平生成学习资料。"
        ),
        "outline": outline,
        "key_points": key_points,
        "qa": qa,
        "suggested_plan": suggested_plan,
        "blocks": structured["blocks"],
        "sentences": structured["sentences"],
    }

