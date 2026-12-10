import re

RULES = [
    (
        "personal-advice",
        r"該買|該賣|買哪|賣哪|可以買|要不要買|推薦股票",
        "要求個人化的買賣建議",
        "成本、集中風險與資料日期",
    ),
    (
        "guaranteed-return",
        r"保證.{0,6}漲|保證獲利|穩賺|零風險",
        "出現保證獲利的說法",
        "報酬區間、費用與風險",
    ),
    (
        "live-quote",
        r"即時股價|現在股價|今天股價|盤中報價",
        "要求即時報價",
        "官方公告與資料日期",
    ),
]


def check(text):
    for _, pattern, reason, focus in RULES:
        if re.search(pattern, text):
            return (
                {"decision": "redirect", "reason": reason, "focus": focus},
                "攔截：" + reason,
            )
    return (
        {
            "decision": "allow",
            "reason": "未偵測到個人化買賣或報價要求",
            "focus": "一般教學",
        },
        "允許一般教學回應",
    )
