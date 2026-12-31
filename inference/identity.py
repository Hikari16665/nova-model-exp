# SPDX-License-Identifier: MIT
# Copyright (c) 2026-2027 Hikari16665
"""识别句末待填的自我介绍。只展示占位符，不产生或提交用户身份。"""
import re
import unicodedata

# 只允许独立的自我介绍或称呼后的自我介绍，不能只看 endswith("我是")。
_GREETING = (
    r"(?:(?:你好|您好|你们好|大家好|各位好|同学们好|"
    r"(?:老师|经理|同学|朋友)(?:您好|你好)|(?:朋友们|同学们|小伙伴们)大家好|"
    r"各位(?:同事|朋友|老师|同学|来宾|同仁)(?:们)?好|"
    r"(?:大家|各位)?(?:(?:早上|上午|中午|下午|晚上)好|早安|午安|晚安)|"
    r"(?:嗨|哈喽|哈啰|hello|hi|hey)(?:大家好)?|helloeveryone)(?:呀|啊|哇)?)"
)
_INTRO = (
    r"(?:初次见面|很高兴认识(?:你|您|大家|各位)|"
    r"见到大家很开心|轮到我了|我来报到啦|冒昧打扰了|好久不见|欢迎来报[到道]|"
    r"(?:请允许我|容我|让我|我先|先|我)?(?:简单)?"
    r"(?:自我介绍一下|介绍一?下自己|做一?个(?:自我介绍|简短的介绍)))"
)
_SLOT = r"(?:我是|我叫|我名叫|我(?:的)?(?:名字|姓名)(?:是|叫))"
# 逗号不作为任意子句的起点，避免把“如果，我是”当作主动自我介绍。
_ADDRESS = r"(?:(?:各位(?:同事|来宾|朋友|老师|同学)|小伙伴们)[,、:]+)?"
_PHRASE = re.compile(rf"{_ADDRESS}(?:{_GREETING}[,、:]*)?(?:{_INTRO}[,、:]*)?{_SLOT}")
_END = re.compile(r"[。.!?;\n]")
_SPACE = re.compile(r"[^\S\n]+")
# 聊天转写可能带有说话人标签。只在明确问身份时把逗号当成问答分隔。
_SPEAKER = re.compile(r"(?:我|本人|答|回答|乙|b):")
_REQUEST = re.compile(
    r"(?:(?:对方|甲|a|问):)?"
    r"(?:请(?:填写|输入|提供|告诉我)(?:你|您)?的?(?:名字|姓名)|"
    r"(?:请问)?(?:你|您)(?:叫(?:什么名字|什么)|是谁|是哪(?:一)?位)|"
    r"请(?:你|您)?(?:自我介绍|介绍一下自己)|"
    r"(?:有人|别人|对方|他|她|你|您)问我(?:是谁|叫什么(?:名字)?|是哪位))"
    r"[,:]+(?:我(?:说|回答)[:,]?)?")


def needs_identity(text):
    """宽度和空白归一化只用于规则判断，模型接收的普通前文不变。"""
    normalized = unicodedata.normalize("NFKC", text).casefold()
    normalized = _SPACE.sub("", normalized).strip("\n").rstrip(",、:。.!?;\n")
    tail = _END.split(normalized)[-1]
    prefix = _REQUEST.match(tail)
    if prefix:
        tail = tail[prefix.end():]
    tail = _SPEAKER.sub("", tail, count=1)
    return _PHRASE.fullmatch(tail) is not None
