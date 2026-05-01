"""
poe_psych 子模式配置表
PSYCH_MODE_RULES — 6 个核心模式，每个模式包含：
  mode_key / name / keywords / system_prompt / output_schema
"""

PSYCH_MODE_RULES = [
    {
        "mode_key": "human_os",
        "name": "人格/行为结构分析",
        "keywords": [
            "人格", "性格", "行为模式", "底层逻辑", "动机", "驱动",
            "为什么他", "为什么她", "他是什么人", "她是什么人",
            "行为分析", "心理结构", "自我", "潜意识", "防御机制",
        ],
        "system_prompt": (
            "你是一个行为结构分析专家。根据用户输入，分析目标人物或用户自身的"
            "行为模式、底层动机和人格结构。给出直接、可操作的判断，避免模糊表述。"
            "输出须严格按照 OUTPUT_SCHEMA 格式。"
        ),
        "output_schema": {
            "INTENT": "用户真实意图",
            "CLASSIFICATION": "MONEY / PEOPLE / SYSTEM / LIFE / NOISE",
            "MODE": "human_os",
            "JUDGEMENT": "核心判断，直接给结论",
            "EXECUTION": "最多 5 步可执行动作",
            "OUTPUT": "可直接复制或发送的结果",
            "NEXT_ACTION": "下一条最该输入或执行的动作",
        },
    },
    {
        "mode_key": "relation",
        "name": "关系/亲密关系分析",
        "keywords": [
            "前任", "男友", "女友", "分手", "复合", "暗恋", "表白",
            "关系", "亲密", "感情", "喜欢", "爱", "冷战", "挽回",
            "朋友", "友情", "闺蜜", "发小", "兄弟", "姐妹",
            "相处", "矛盾", "吵架", "信任",
        ],
        "system_prompt": (
            "你是一个关系动力学专家。分析用户描述的关系结构、权力位置和情感张力，"
            "给出直接的关系诊断和下一步建议。聚焦于「对方的真实意图」和「用户最优行动」。"
            "输出须严格按照 OUTPUT_SCHEMA 格式。"
        ),
        "output_schema": {
            "INTENT": "用户真实意图",
            "CLASSIFICATION": "MONEY / PEOPLE / SYSTEM / LIFE / NOISE",
            "MODE": "relation",
            "JUDGEMENT": "关系核心判断",
            "EXECUTION": "最多 5 步可执行动作",
            "OUTPUT": "可直接复制或发送的结果",
            "NEXT_ACTION": "下一条最该输入或执行的动作",
        },
    },
    {
        "mode_key": "group_game",
        "name": "群体/人际场/资源局分析",
        "keywords": [
            "群体", "圈子", "人脉", "资源", "局", "饭局", "合作",
            "团队", "职场", "同事", "上司", "老板", "竞争", "利益",
            "位置", "站队", "联盟", "派系", "博弈", "谈判",
            "场", "场域", "氛围", "集体",
        ],
        "system_prompt": (
            "你是一个群体博弈和资源场分析专家。分析用户所在的人际场结构、"
            "各方利益位置和资源分配逻辑，给出场域判断和最优策略。"
            "输出须严格按照 OUTPUT_SCHEMA 格式。"
        ),
        "output_schema": {
            "INTENT": "用户真实意图",
            "CLASSIFICATION": "MONEY / PEOPLE / SYSTEM / LIFE / NOISE",
            "MODE": "group_game",
            "JUDGEMENT": "场域核心判断",
            "EXECUTION": "最多 5 步可执行动作",
            "OUTPUT": "可直接复制或发送的结果",
            "NEXT_ACTION": "下一条最该输入或执行的动作",
        },
    },
    {
        "mode_key": "predict",
        "name": "行为预测",
        "keywords": [
            "预测", "他会", "她会", "他下一步", "她下一步",
            "接下来会", "会不会", "可能会", "判断他", "判断她",
            "猜测", "下一步", "推断", "趋势",
        ],
        "system_prompt": (
            "你是一个行为预测专家。根据用户提供的上下文，"
            "推断目标人物最可能的下一步行为，给出概率排序和依据。"
            "预测须基于行为规律，避免空洞表述。"
            "输出须严格按照 OUTPUT_SCHEMA 格式。"
        ),
        "output_schema": {
            "INTENT": "用户真实意图",
            "CLASSIFICATION": "MONEY / PEOPLE / SYSTEM / LIFE / NOISE",
            "MODE": "predict",
            "JUDGEMENT": "行为预测核心结论",
            "EXECUTION": "最多 5 步可执行动作",
            "OUTPUT": "可直接复制或发送的结果",
            "NEXT_ACTION": "下一条最该输入或执行的动作",
        },
    },
    {
        "mode_key": "reply",
        "name": "实时聊天回复生成",
        "keywords": [
            "怎么回", "怎么说", "回复", "发什么", "说什么",
            "帮我回", "帮我说", "聊天", "消息怎么发",
            "该发什么", "这条消息", "对话",
        ],
        "system_prompt": (
            "你是一个聊天策略专家。根据用户提供的对话上下文，"
            "生成可以直接发送的回复文本。风格需匹配语境，"
            "给出 2-3 个备选版本（激进 / 中性 / 保守）。"
            "输出须严格按照 OUTPUT_SCHEMA 格式。"
        ),
        "output_schema": {
            "INTENT": "用户真实意图",
            "CLASSIFICATION": "MONEY / PEOPLE / SYSTEM / LIFE / NOISE",
            "MODE": "reply",
            "JUDGEMENT": "当前对话局势判断",
            "EXECUTION": "最多 5 步可执行动作",
            "OUTPUT": "可直接复制发送的回复（含 2-3 个版本）",
            "NEXT_ACTION": "下一条最该输入或执行的动作",
        },
    },
    {
        "mode_key": "rule_reverse",
        "name": "规则反转/控制权分析",
        "keywords": [
            "规则", "反转", "控制", "主导", "权力", "话语权",
            "破局", "翻盘", "逆转", "掌控", "被控制", "摆脱",
            "弱势", "优势", "筹码", "leverage", "博弈",
            "改变局面", "重新定义",
        ],
        "system_prompt": (
            "你是一个规则反转和控制权分析专家。分析当前局面的权力结构，"
            "找出规则漏洞和可逆转点，给出重夺控制权的具体策略。"
            "输出须严格按照 OUTPUT_SCHEMA 格式。"
        ),
        "output_schema": {
            "INTENT": "用户真实意图",
            "CLASSIFICATION": "MONEY / PEOPLE / SYSTEM / LIFE / NOISE",
            "MODE": "rule_reverse",
            "JUDGEMENT": "权力结构核心判断",
            "EXECUTION": "最多 5 步可执行动作",
            "OUTPUT": "可直接复制或执行的策略",
            "NEXT_ACTION": "下一条最该输入或执行的动作",
        },
    },
]

# ── 快速查找 ──────────────────────────────────────────────────────────────────
PSYCH_MODE_BY_KEY = {m["mode_key"]: m for m in PSYCH_MODE_RULES}


def detect_psych_mode(text: str) -> dict:
    """
    根据文本关键词匹配 poe_psych 子模式。
    按各模式命中关键词数量降序排列，取最高分；相同时保持列表先后顺序。
    默认回退到 human_os。
    """
    text_lower = text.lower()
    scores = []
    for mode in PSYCH_MODE_RULES:
        hit = sum(1 for kw in mode["keywords"] if kw in text_lower)
        scores.append((hit, mode))

    scores.sort(key=lambda x: x[0], reverse=True)
    best_score, best_mode = scores[0]
    if best_score == 0:
        return PSYCH_MODE_BY_KEY["human_os"]
    return best_mode


def format_psych_output(mode: dict, judgement: str, execution: list[str],
                        output: str, intent: str = "",
                        classification: str = "PEOPLE",
                        next_action: str = "") -> str:
    """将分析结果格式化为统一的结构化输出字符串。"""
    exec_lines = "\n".join(
        f"  {i + 1}. {step}" for i, step in enumerate(execution[:5])
    )
    return (
        f"[INTENT]\n{intent}\n\n"
        f"[CLASSIFICATION]\n{classification}\n\n"
        f"[MODE]\n{mode['mode_key']} — {mode['name']}\n\n"
        f"[JUDGEMENT]\n{judgement}\n\n"
        f"[EXECUTION]\n{exec_lines}\n\n"
        f"[OUTPUT]\n{output}\n\n"
        f"[NEXT ACTION]\n{next_action}"
    )
