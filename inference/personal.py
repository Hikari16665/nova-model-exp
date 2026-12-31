# SPDX-License-Identifier: MIT
# Copyright (c) 2026-2027 Hikari16665
"""识别句末待填的个人字段。只返回类别，不保存输入。"""
import re
import unicodedata

from identity import needs_identity


_OWNER = r"(?:我(?:本人|自己|家)?的?|本人的?|俺的?|咱家的?)"
_TIME = r"(?:现在|目前|平时|一直|平常|最近)?"
# 只识别明确的赋值，不能因为出现“电话”“车”或“住”就截断正常聊天。
_FIELDS = {
    "__vehicle__": r"(?:车牌号(?:码)?|车牌|车架号|车型|车辆型号|汽车型号|车的型号|车的品牌|车的牌子|车辆品牌|私家车|座驾|爱车)",
    "__home__": r"(?:家庭住址|住址|家庭地址|联系地址|居住地址|现住址|详细地址|收货地址|通讯地址|居住地|所在地|老家|家乡|户籍地|故乡|籍贯|小区名(?:称)?)",
    "__contact__": r"(?:联系方式|联系方法|联系电话|电话号码|电话|手机号码?|手机号|微信号?|微信号码|qq号(?:码)?|qq|邮箱(?:地址)?|电子邮箱|电子邮件地址|邮件地址|邮箱账号|vx号?|wechat|email)",
    "__work__": r"(?:工作单位|工作地点|单位名称|公司名(?:称)?|所在公司|所在单位|职业|职务|职位|岗位|工号|雇主|所在部门|月薪|年薪|工资|收入)",
    "__profile__": r"(?:年龄|年纪|生日|出生日期|出生年月(?:日)?|出生地|生肖|星座|性别|身高|体重|血型|民族|国籍|婚姻状况|身份证(?:号(?:码)?)?|证件号(?:码)?|护照号(?:码)?|学号|毕业院校|学校名称|所在学校|专业|学历|学位|属相|昵称|网名|小名|银行卡号|社保号|账号|帐号|密码|验证码)",
}
_SPECIAL = {
    "__vehicle__": (
        rf"(?:(?:{_OWNER}(?:新车|车|汽车|车子|车子型号|第一辆车)|我{_TIME}(?:开的车|开的|买的车|开的车型|骑的车|驾驶的车|开的汽车)|"
        rf"我名下的车)(?:是|为|:)(?:一?[辆台])?|我{_TIME}(?:有|开着|开|买了|换了)一?辆|我家那辆车是)"),
    "__home__": (
        rf"(?:(?:我|本人|俺)(?:家)?{_TIME}(?:住在|住址在|居住在|家在|来自)|(?:我|俺)家住|"
        rf"{_OWNER}(?:家|地址|老家|小区|房子|房子位置|家乡|家庭住址|居住地|户口|公寓|宿舍|故乡|家乡地址)(?:是|在|为|:)|"
        rf"我{_TIME}(?:住的地方|住的小区|所在的城市|住的房子|住的)(?:是|在|叫)|我有一套房在)"),
    "__contact__": rf"{_OWNER}(?:联系号码|手机|微信账号|电子邮件|私人邮箱)(?:是|为|:)",
    "__work__": (
        rf"(?:(?:我|本人){_TIME}(?:就职于|任职于|供职于|工作单位是|工作地点在|上班的地方是|从事的工作是|从事的是|所在的公司是)|"
        rf"{_OWNER}(?:公司|单位|工作|公司的?名字|工作地址|工作地点|部门|单位地址)(?:是|为|:|叫|在))"),
    "__profile__": (
        rf"(?:(?:我|本人){_TIME}(?:毕业于|就读于|出生于|出生在|今年|刚满|姓|的姓氏是|的本名是|的真名是)|"
        rf"{_OWNER}(?:学校|大学|母校|年龄|出生年份|生日)(?:是|在|为|叫|:)|我(?:学的专业|读的学校)是)"),
}
_RULES = tuple((key, re.compile(
    rf"(?:(?:{_OWNER})?{pattern}(?:是|为|叫|:)|{_SPECIAL[key]})"
)) for key, pattern in _FIELDS.items())
_SPACE = re.compile(r"[^\S\n]+")
_BREAK = re.compile(r"[。.!?;\n]")
_LEAD = re.compile(r"^(?:我|本人|答|回答|乙|b):|^(?:你好|您好|大家好|嗨|哈喽)[,、:]*")
_NEGATIVE = re.compile(r"(?:如果|假如|要是|假设|万一|就算|比如|别以为|你以为|你觉得|举例|例如|示例|假设一下)[,:]*$")


def _normalize(text):
    return _SPACE.sub("", unicodedata.normalize("NFKC", text).casefold())


def unresolved_field(text):
    """信息残缺时不猜本人身份或住址。先调用 category 处理明确的字段。"""
    clause = _BREAK.split(_normalize(text).strip("\n"))[-1].rsplit(",", 1)[-1]
    return bool(re.fullmatch(
        r"(?:(?:我家我|我们|咱们|他|她|你)?家(?:住)?在|家住|住在|房子在|"
        r"地址|住址|家庭地址|姓名|车牌号?|手机号|联系方式|工作单位|生日)[:：]?", clause))


def category(text):
    """返回待填的类别或 None。__self__ 严格沿用原身份规则。"""
    if needs_identity(text):
        return "__self__"
    tail = _BREAK.split(_normalize(text).strip("\n"))[-1]
    if not tail or tail.endswith(("?", "吗", "呢")):
        return None
    clause = tail.rsplit(",", 1)[-1]
    if not clause or _NEGATIVE.search(tail[:-len(clause)]):
        return None
    clause = _LEAD.sub("", clause).rstrip("、")
    for key, pattern in _RULES:
        if pattern.fullmatch(clause) or (clause.endswith(":") and pattern.fullmatch(clause[:-1])):
            return key
    return None
