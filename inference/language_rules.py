# SPDX-License-Identifier: MIT
# Copyright (c) 2026-2027 Hikari16665
"""本地单词元建议及可选校对。只提供提示，不执行替换，也不保存输入。"""
import re

IDS = {"？":11175, "！":6245, "，":3801, "。":1767, "：":5075,
       "的":9253, "得":19697, "地":18736, "他":19376, "她":21805, "它":21939}
IDS.update({'、': 5322, '；': 18519, '“': 2063, '”': 854, '‘': 13808, '’': 527, '《': 18615, '》': 18526, '（': 9787, '）': 7465, '…': 1931, '—': 2278, '～': 18320, '……': 13851, '——': 8442, '！！': 18834})
MARKS = frozenset(('，', '。', '？', '！', '：', '、', '；', '“', '”', '‘', '’', '《', '》', '（', '）', '…', '—', '～', '……', '——', '！！'))
PARTICLES, PRONOUNS = "的得地", "他她它"
_SKIP = re.compile(r'https?://|www\.|[<>`@#_“”「」『』"《》]|[a-zA-Z0-9][./=]', re.I)
_BOUNDARY = re.compile(r'[。！？!?；;\n]')
_INDIRECT = re.compile(r'不知道|不确定|没说|他在问|她在问|想知道|不清楚|没弄懂|怀疑|有没有人问|问过|(?:他|她|有人|我)问|问我|问你|转述|是说|这句话|这几个字|这个字|如果|假如|是否|提到|比如|吗啡')
_DIRECT = re.compile(
    r'(?:(?:[一-鿿]{2,}|[在有要来走行能好懂对是去会忙饿累爽看想做可真难])吗|你呢|你们呢|然后呢|后来呢|怎么了|咋了|怎么回事|怎么办|是不是|你说是不是|要不要|你要不要|'
    r'(?:真的假的|有空没|为什么|为啥|咋回事|后来怎么了|什么意思|什么情况|咋办|咋啦|怎么啦|去哪了|去哪儿了|在哪儿|在哪里|干嘛呢|在干嘛|在干啥|在干什么|在忙啥|在忙什么|在做什么|在做啥)(?:啊|呀|呢|嘛)?|'
    r'(?:你|您|你们|大家|这|他|她|那|咱们)(?:现在|最近|今天|明天|到底|这会儿|还|又|都)?(?:在干嘛|在做什么|在干什么|在做啥|在干啥|干嘛|干什么|去哪里|去哪了|在哪里|在哪|是哪位|是谁|说什么|怎么回事|怎么了|怎么啦|怎么想|怎么看|怎么样|还好吗|还好吧|想吃啥|想吃什么|咋了|为什么|为啥|吃了没)(?:啊|呀|呢|嘛|啦)?|'
    r'(?:你|你们|咱们|我们)(?:今天|明天|现在|晚上|中午|今晚)?(?:吃什么|吃啥|去哪儿?|在哪儿?|几点到|什么时候来|怎么走|怎么去)|'
    r'(?:明天|今天|现在|你|你们|大家|我们|咱们)?(?:几点|什么时候)(?:到|出发|下班|开始|见面|集合|结束|回家|开门|出来|有空)|'
    r'(?:这个|那个|一共|总共|车票|门票|票价)(?:多少|多少钱|怎么卖)|'
    r'[一-鿿]*(?:对不对|行不行|好不好|来不来|去不去|好了没|到了没|吃了没|睡了没))')
_EMPHASIS = re.compile(r'(?:哇[，,]?)?(?:太(?:棒|好|强|牛|厉害|精彩|好看|可爱|好笑|离谱|漂亮|帅|赞|感动)了(?:吧)?|真棒|好耶|救命啊|加油啊|干得漂亮)')
# 只在上一分句有明确的单一主语和不及物谓语时提示。避免由姓名、职业推断性别。
_SUBJECTS = {
    "他": r'(?:(?:这位|那位|一位|那个|这个)?(?:男生|男孩|先生|男士)|(?:我|我的)?(?:哥哥|弟弟|爸爸|爷爷|外公|叔叔))',
    "她": r'(?:(?:这位|那位|一位|那个|这个)?(?:女生|女孩|女士|姑娘)|(?:我|我的)?(?:姐姐|妹妹|妈妈|奶奶|外婆|阿姨))',
    "它": r'(?:(?:这只|那只|一只)?(?:小猫|小狗|猫咪|小鸟|小兔子)|(?:这只|那只)(?:猫|狗|鸟)|(?:这台|那台|这个|那个)?(?:机器人|电脑|手机|机器))',
}
_ACTION = r'(?:刚刚|刚才|已经|刚|又|终于)?(?:一?进门|走进来|走进来了|过来|过来了|回来|回来了|回到家|回家|到了|坐下|站起来|醒来|醒了|睡醒了?|睡着了|跑过来|跑过来了|开机|启动|坏了|没电了|出门|下班|到家了|笑了)(?:之后|以后|后)?'
_SUBJECT = [(char, re.compile(pattern + _ACTION)) for char, pattern in _SUBJECTS.items()]
_LINK = re.compile(r'([一-鿿]+)[，,](?:然后|这时|接着|于是|随后|不过|可是|但是)?')
_ADVERB = r'轻轻|慢慢|悄悄|默默|静静|小心翼翼|兴高采烈|飞快|认真|开心|高兴|大声|用力|不慌不忙'
_VERB = r'跑|唱|跳|写|说|走|笑|学|做|打|画|读|睡|吃|玩|哭|累|忙|急|气|高兴|开心'
_NOUN = r'花朵?|衣服|书|朋友|风景|天空|声音|颜色|照片|房子|故事|电影|歌|视频|小猫|孩子|人|地方|世界|句子'
_ADJECTIVE = r'漂亮|美丽|蓝蓝|可爱|干净|温暖|熟悉|有趣|好看|动听|好听|安静|精彩|开心|明亮|平静|轻轻'
_MOTION = r'推(?:开)?|关(?:上)?|打(?:开)?|走|跑|说|唱|看|笑|问|写|读|做|听|坐|放|敲|拍|拿|点头|离开|靠近|抬起|回答|学习|工作|跳|哭|拉开|挥手'
_DEGREE = r'(?:很|非常|特别|真|太|这么|那么|比较|更|挺|相当|不太|还算|有点)(?:快|慢|好听|好看|好|高|远|清楚|流利|漂亮|开心|认真|香|早|晚|努力|厉害|累|大声|棒|准|稳|清晰|可爱)|不得了|要命|不行|满头大汗|上气不接下气'
# 双侧证据用来校对已输入的字，和只看到左文时的候选分开。
_CHECKS = (
    ("得", re.compile(rf'(?:{_VERB})([的地])(?=(?:{_DEGREE}))'), "动作或状态后接程度、结果补语"),
    ("得", re.compile(r'(?:跑|走|跳|唱|睡)([的地])(?=(?:快|慢|高|远|早|晚|香|好听)(?:了|啊|呀|吗|[，。！？]|$))'), "动作后接补语"),
    ("地", re.compile(rf'(?:{_ADVERB})([的得])(?=(?:{_MOTION}))'), "修饰后面的动作"),
    ("的", re.compile(r'(?:[我你他她它]们?|自己|大家|我们俩|你们俩)([地得])(?=朋友|同学|同事|孩子|家人|爸|妈|弟|妹|姐|哥|心情|心里|心声|声音|衣服|照片|头像|视频|消息|故事|手机|电脑|书包|东西|礼物|梦想|青春|童年|世界|想法|看法|意见|问题|原因|感受|样子|意思|错[。！？]|时间|日子|眼睛|头发|身体|名字|习惯|性格|评论|回复|答案|房间|作业|人生|偶像|作品|歌声|语气|记忆|回忆)'), "代词后接所属的事物"),
    ("的", re.compile(rf'(?:{_ADJECTIVE})([得地])(?=(?:{_NOUN}))'), "修饰后面的名词"),
    ("的", re.compile(r'(?:我|你|他|她)(?:买|做|看|写|拍|画|借|送|带|点)([得地])(?=那[个本张件份]|这[个本张件份]|书|照片|礼物|东西|菜|蛋糕)'), "前面的短语限定名词"),
)
_BEFORE_VERB = re.compile(r'(?:[我你他她它]们?|大家|孩子们|小猫|小狗|男孩|女孩|哥哥|姐姐|弟弟|妹妹)?(?:正|在|正要|又|便|就)?(?:轻轻|慢慢|悄悄|默默|静静|小心翼翼|兴高采烈|不慌不忙)')
_BEFORE_COMPLEMENT = re.compile(r'(?:[我你他她它]们?|大家|孩子们|小猫|小狗|男孩|女孩|哥哥|姐姐|弟弟|妹妹)(?:今天|这次|刚才|最近)?(?:跑|跳|唱|写|笑|跑步跑|唱歌唱|跳舞跳|写字写|说话说|打球打|睡觉睡|高兴|累|急)')
_BEFORE_NOUN = re.compile(r'(?:这|那|这个|那个|这些|那些|这本书|这张照片|这件衣服)是[我你他她]们?(?:昨天|刚刚|刚|亲手|自己)?(?:买|做|画|写|拍|送|借|拿|点|选|说|种|带)')


def antecedent(sentence):
    match = _LINK.fullmatch(sentence)
    if match:
        for char, pattern in _SUBJECT:
            if pattern.fullmatch(match[1]):
                return char


def suggest(text):
    """单步候选，仅返回本词表中的一个字符或 None。"""
    if not text or text[-1].isspace() or _SKIP.search(text):
        return None
    line = _BOUNDARY.split(text)[-1].lstrip()
    if not line or _INDIRECT.search(line):
        return None
    pronoun = antecedent(line)
    if pronoun:
        return pronoun
    clause = re.split('[，,：:]', line)[-1].lstrip()
    if not clause:
        return None
    if _DIRECT.fullmatch(clause):
        return "？"
    if _EMPHASIS.fullmatch(clause):
        return "！"
    if clause in ("举个例子", "举个栗子", "具体如下", "步骤如下", "注意事项如下", "原因如下", "答案如下"):
        return "："
    if clause in ("话说回来", "总的来说", "说实话", "老实说", "说真的", "一般来说", "换句话说"):
        return "，"
    if clause in ("今天就到这里", "以上就是全部内容", "暂时就这样", "事情就是这样"):
        return "。"
    if _BEFORE_NOUN.fullmatch(clause):
        return "的"
    if _BEFORE_VERB.fullmatch(clause):
        return "地"
    if _BEFORE_COMPLEMENT.fullmatch(clause):
        return "得"


def _basic_mark(text, rank, idx, word):
    """Outside templates, preserve confident model punctuation, at most one per list."""
    if (rank > 3 or word not in ("？","！","，","。","：") or IDS[word] != idx
            or _SKIP.search(text) or not re.search("[一-鿿]{2}$", text)):
        return False
    clause = _BOUNDARY.split(text)[-1]
    if _INDIRECT.search(clause):
        return False
    # A top-ranked standalone mark is a genuine lexical choice. Avoid
    # splitting obvious unfinished phrases and leave colons to clearer cues.
    if (rank == 1 and word != "：" and len(clause) >= 3
            and clause[-1] not in "的得地把被和给与往从在让为者是到因比很这那每第"):
        return True
    if word == "？":
        return bool(re.search("哪|谁|[几怎啥]|为什么|什么|多少|能否|可否|[吗呢没]$", clause))
    if word == "！":
        return bool(re.search("太|真|多么|[啊呀啦哇耶]$", clause))
    if word == "：":
        return clause.endswith(("如下","比如说","例如","说过","提醒大家","注意事项"))
    return bool(re.search("[一-鿿]{3}[了啊吧呢嘛哦呀哈啦]$", clause))


_PAIRS = {"“":"”","‘":"’","《":"》","（":"）"}
_CLOSES = {v:k for k,v in _PAIRS.items()}
_NO_PROSE = re.compile(r'https?://|www\.|[<>@#_`「」『』"]|[a-zA-Z0-9][./=]',re.I)

def allow_mark(text, rank, idx, word):
    """只展示来自分布的一个标点。成对符号要求可见的配对证据。"""
    if (not text or not 1 <= rank <= 3 or word not in MARKS or IDS.get(word)!=idx
            or text[-1].isspace() or _NO_PROSE.search(text)):
        return False
    stack=[]
    for char in text.split("\n")[-1]:
        if char in _PAIRS:
            stack.append(char)
        elif char in _CLOSES:
            if not stack or stack[-1]!=_CLOSES[char]:
                return False
            stack.pop()
    if word in _CLOSES:
        return bool(stack and stack[-1]==_CLOSES[word] and text[-1] not in _PAIRS
                    and text[-1] not in "，、：；" and rank<=2)
    if word in _PAIRS:
        if stack or rank!=1 or len(text)<2:
            return False
        if word in ("“","‘"):
            return text.endswith(("：","说","写道","表示","回答","问","叫做","称为"))
        if word=="《":
            return text.endswith(("看","读","听","喜欢","推荐","看过","听过","这首歌","这本书","电影","小说","作品","、"))
        return bool(re.search("[一-鿿]{2,}$",text))
    if word in ("？","！","，","。","："):
        return _basic_mark(text,rank,idx,word)
    if stack or not re.search("[一-鿿]{2}$", text):
        return False
    clause=_BOUNDARY.split(text)[-1]
    if _INDIRECT.search(clause) or not clause or clause[-1] in "的得地把被和给与往从在让为是到因比很每第":
        return False
    if word=="、":
        return rank==1 or (rank==2 and "、" in clause)
    if word=="；":
        return rank==1 and len(clause)>=5
    if word in ("…","……","—","——","～","！！"):
        return rank==1 and len(clause)>=3
    return False


def conflicts(preferred, word):
    if not preferred:
        return False
    return (preferred == word or
            (len(word) == 1 and any(preferred in g and word in g for g in (PARTICLES, PRONOUNS))))


def check_text(text):
    """返回零基 Unicode 字符位置和可核对的建议。不会修改原文。"""
    if not text or len(text) > 512 or _SKIP.search(text):
        return []
    hints = {}

    def note(i, char, reason):
        hints[i] = dict(index=i, old=text[i], new=char, reason=reason)

    for char, rule, reason in _CHECKS:
        for match in rule.finditer(text):
            i = match.start(1)
            # “他画的很好看”也可省略“作品”，不能只看右边有“很”。
            if (char == "得" and text[i] == "的" and text[i-1] in "画写做吃说打读"
                    and text[i-2:i] not in ("字写", "话说", "球打", "书读", "画画", "饭吃")):
                continue
            note(i, char, reason)
    for match in re.finditer(r'[他她它]|[。.]', text):
        i = match.start()
        if match[0] in PRONOUNS:
            who = antecedent(_BOUNDARY.split(text[:i])[-1].lstrip())
            if who and who != match[0] and not text.startswith(("们", "人", "方", "处", "乡", "国", "日"), i+1):
                note(i, who, "若仍指上一分句的主语，可用该代词")
        elif suggest(text[:i]) == "？" and not text.startswith((".", "。"), i+1):
            note(i, "？", "直接问句通常用问号")
    return [hints[i] for i in sorted(hints)]
