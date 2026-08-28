# -*- coding: utf-8 -*-

"""
Copyright (C) LCM_MC(https://github.com/lcm-mc/ https://gitee.com/liu-chimo/) 2022-2026
Copyright (C) Konrad Müller(https://gitee.com/konard_muller) 2025-2026
Copyright (C) LCMLCMLCM_(https://github.com/LCMLCMLCMLCMM/) 2022-2023

This program is free software. You can redistribute it and/or modify it
under the terms of the WTFPL (Do What The Fuck You Want To Public License),
Version 2, as published by Sam Hocevar. See http://www.wtfpl.net/ for details.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""


"""
各语言拼写/语法检查规则表（纯代码，无第三方依赖）。

规则表条目：(正则模式, 正确写法)。所有条目按正则编译：
  - 中文等无词边界语言：直接写词（如 "在次"），字面匹配；
  - 欧洲语言：自行加 \b 词边界（如 r"\bteh\b"）避免部分命中。

syntax_checker（检查消息）与 syntax_highlighter（错误波浪线）共用本表。
"""

import re

# ---------------------------------------------------------------------------
# 简体中文：常见错别字（错误, 正确）
# ---------------------------------------------------------------------------
ZH_RULES = [
    ("在次", "再次"), ("因该", "应该"), ("兰天", "蓝天"), ("以经", "已经"),
    ("其待", "期待"), ("鼓厉", "鼓励"), ("抱谦", "抱歉"), ("时侯", "时候"),
    ("知到", "知道"), ("在说", "再说"), ("竟争", "竞争"), ("分亨", "分享"),
    ("既使", "即使"), ("即然", "既然"), ("按装", "安装"), ("布署", "部署"),
    ("形像", "形象"), ("决对", "绝对"), ("不防", "不妨"), ("冲气", "充气"),
    ("登陆", "登录"), ("再接再励", "再接再厉"), ("变本加利", "变本加厉"),
    ("一愁莫展", "一筹莫展"), ("迫不急待", "迫不及待"), ("一如继往", "一如既往"),
    ("甘败下风", "甘拜下风"), ("自抱自弃", "自暴自弃"),
    ("穿流不息", "川流不息"), ("走头无路", "走投无路"), ("言简意骇", "言简意赅"),
    ("默守成规", "墨守成规"), ("凭添", "平添"), ("渲泄", "宣泄"),
    ("打报不平", "打抱不平"), ("出奇不意", "出其不意"),
    ("精精计较", "斤斤计较"), ("人情事故", "人情世故"), ("声名雀起", "声名鹊起"),
    ("鸠占雀巢", "鸠占鹊巢"), ("做为一个", "作为一个"),
]

# ---------------------------------------------------------------------------
# 英语（美式 en-US）：高频拼写错误 + 易混淆词上下文规则
# ---------------------------------------------------------------------------
EN_US_RULES = [
    # 高频拼写错误
    (r"\bteh\b", "the"), (r"\bhte\b", "the"), (r"\brecieve\b", "receive"),
    (r"\brecieved\b", "received"), (r"\bdefinately\b", "definitely"),
    (r"\bdefinately\b", "definitely"), (r"\boccured\b", "occurred"),
    (r"\bseperate\b", "separate"), (r"\buntill\b", "until"),
    (r"\bwich\b", "which"), (r"\bthier\b", "their"), (r"\bfreind\b", "friend"),
    (r"\bbeleive\b", "believe"), (r"\bbecuase\b", "because"),
    (r"\badress\b", "address"), (r"\balot\b", "a lot"),
    (r"\bcalender\b", "calendar"), (r"\bcomming\b", "coming"),
    (r"\bcommited\b", "committed"), (r"\benviroment\b", "environment"),
    (r"\bexistance\b", "existence"), (r"\bfamilar\b", "familiar"),
    (r"\bgovenment\b", "government"), (r"\bgrammer\b", "grammar"),
    (r"\bharrass\b", "harass"), (r"\bimmediatly\b", "immediately"),
    (r"\bindependant\b", "independent"), (r"\bknowlege\b", "knowledge"),
    (r"\bmaintainance\b", "maintenance"), (r"\bneccessary\b", "necessary"),
    (r"\bnoticable\b", "noticeable"), (r"\boccassion\b", "occasion"),
    (r"\boccurence\b", "occurrence"), (r"\bpersistant\b", "persistent"),
    (r"\bpriviledge\b", "privilege"), (r"\bposession\b", "possession"),
    (r"\bpublically\b", "publicly"), (r"\btruely\b", "truly"),
    (r"\bwierd\b", "weird"), (r"\bwritting\b", "writing"),
    (r"\baccross\b", "across"), (r"\barguement\b", "argument"),
    (r"\bgoverment\b", "government"), (r"\bhumourous\b", "humorous"),
    (r"\bintresting\b", "interesting"), (r"\bliason\b", "liaison"),
    (r"\bneccessarily\b", "necessarily"), (r"\boccassionally\b", "occasionally"),
    (r"\bpersonel\b", "personnel"), (r"\brecomend\b", "recommend"),
    (r"\bseperately\b", "separately"), (r"\bsuccesful\b", "successful"),
    # 缺少撇号的常见缩写
    (r"\bdont\b", "don't"), (r"\bdoesnt\b", "doesn't"), (r"\bisnt\b", "isn't"),
    (r"\barent\b", "aren't"), (r"\bcant\b", "can't"), (r"\bwont\b", "won't"),
    (r"\bshouldnt\b", "shouldn't"), (r"\bwouldnt\b", "wouldn't"),
    (r"\bcouldnt\b", "couldn't"), (r"\bhavent\b", "haven't"),
    (r"\bhasnt\b", "hasn't"), (r"\bwasnt\b", "wasn't"), (r"\bwerent\b", "weren't"),
    (r"\bdidnt\b", "didn't"), (r"\bitll\b", "it'll"), (r"\bim\b(?!\s)", "I'm"),
    # 易混淆词（上下文模式，低误报）
    (r"\byour\s+(?:is|are|was|were|have|has|had|will|would|can|could|should|do|does|did|going)\b", "you're"),
    (r"\btheir\s+(?:is|are|was|were|have|has|had|going|not)\b", "they're"),
    (r"\bit's\s+(?:a|an|the|my|your|his|her|our|their|own)\b", "its"),
    (r"\bwho's\s+(?:a|an|the|my|your|his|her|our|their|own)\b", "whose"),
]

# 英式（en-UK）特有：美式拼写提示（错误写法, 英式正确写法）
EN_UK_RULES = [
    (r"\bcolor(?:ed|ing|ful|less)?\b", "colour"),
    (r"\bfavorite(?:s)?\b", "favourite"),
    (r"\bhonor(?:able|ed|ing)?\b", "honour"),
    (r"\blabor(?:ed|ing|er)?\b", "labour"),
    (r"\bneighbor(?:s|hood|ing)?\b", "neighbour"),
    (r"\brumor(?:s|ed|ing)?\b", "rumour"),
    (r"\bflavor(?:s|ed|ing)?\b", "flavour"),
    (r"\bbehavior(?:s|al)?\b", "behaviour"),
    (r"\bhumor(?:s|ed|ing|ous)?\b", "humour"),
    (r"\bharbor(?:s|ed|ing)?\b", "harbour"),
    (r"\barmor(?:s|ed|ing)?\b", "armour"),
    (r"\bcenter(?:s|ed|ing)?\b", "centre"),
    (r"\btheater(?:s)?\b", "theatre"),
    (r"\bmeter(?:s)?\b", "metre"),
    (r"\bliter(?:s)?\b", "litre"),
    (r"\bfiber(?:s)?\b", "fibre"),
    (r"\bdefense(?:s|ive)?\b", "defence"),
    (r"\boffense(?:s|ive)?\b", "offence"),
    (r"\borganize(?:s|d|ing|r)?\b", "organise"),
    (r"\brealize(?:s|d|ing)?\b", "realise"),
    (r"\brecognize(?:s|d|ing)?\b", "recognise"),
    (r"\bapologize(?:s|d|ing)?\b", "apologise"),
    (r"\banalyze(?:s|d|ing)?\b", "analyse"),
    (r"\bdialog(?:s|ue)?\b", "dialogue"),
    (r"\bcatalog(?:s|ue|ued|uing)?\b", "catalogue"),
    (r"\bgray(?:s)?\b", "grey"),
    (r"\bairplane(?:s)?\b", "aeroplane"),
]

# ---------------------------------------------------------------------------
# 德语（de-DE）：常见拼写错误与易混淆词
# ---------------------------------------------------------------------------
DE_RULES = [
    (r"\bstandart\b", "Standard"), (r"\bwärend\b", "während"),
    (r"\bwiederrum\b", "wiederum"), (r"\bdas selbe\b", "dasselbe"),
    (r"\bso genannte\b", "sogenannte"), (r"\bzu recht\b", "zurecht"),
    (r"\bim nachhinein\b", "im Nachhinein"), (r"\bvon einander\b", "voneinander"),
    (r"\bzu sammen\b", "zusammen"), (r"\beinzigste\b", "einzige"),
    (r"\boptimalste\b", "optimal"), (r"\bbilliger wie\b", "billiger als"),
    (r"\banders wie\b", "anders als"), (r"\bmehr wie\b", "mehr als"),
    (r"\bzumindestens\b", "zumindest"), (r"\bausversehen\b", "aus Versehen"),
    (r"\bim grunde\b", "im Grunde"), (r"\bzu hause\b", "zu Hause"),
    # das/dass：从句连词（das 后跟人称代词/主语）
    (r"\bdas\s+(?:ich|du|er|sie|es|wir|ihr|man)\b", "dass"),
    # seid/seit：seit 是介词（seit dem/wann/lang），seid 是 sein 变位
    (r"\bseid\s+(?:dem|wann|lang)\b", "seit"),
    (r"\bseit\s+(?:ihr|wir)\b", "seid"),
    # wieder/wider：wider 是介词（wider den/das/die...）
    (r"\bwieder\s+(?:den|dem|das|die|denn)\b", "wider"),
    # wen/wenn：wenn 是"当/如果"，wen 是 wer 宾格
    (r"\bwen\s+(?:ich|du|er|sie|es|wir|ihr)\b", "wenn"),
]

# ---------------------------------------------------------------------------
# 西班牙语（es-ES）：重音缺失与常见拼写错误
# ---------------------------------------------------------------------------
ES_RULES = [
    (r"\bmas\b", "más"), (r"\baun\s+(?:no|así|cuando|que)\b", "aún"),
    (r"\btubo\s+que\b", "tuvo que"), (r"\bhaber\s+si\b", "a ver si"),
    (r"\bay\s+(?:que|mucho|mucha|pocos|pocas|más|menos|algo)\b", "hay"),
    (r"\bhalla\s+(?:que|estado|sido|tenido|podido)\b", "haya"),
    (r"\baver\b", "a ver"), (r"\bablar\b", "hablar"), (r"\bazer\b", "hacer"),
    (r"\bhayer\b", "ayer"), (r"\bhaora\b", "ahora"), (r"\bhayga\b", "haya"),
    (r"\bexamenes\b", "exámenes"), (r"\bjueves\b", "jueves"),
    (r"\bsalio\b", "salió"), (r"\btenia\b", "tenía"), (r"\bestaba\b", "estaba"),
    (r"\bpaices\b", "países"),
]

# ---------------------------------------------------------------------------
# 波兰语（pl-PL）：高频拼写错误（ż/rz、ó/u、变音符号缺失）
# ---------------------------------------------------------------------------
PL_RULES = [
    (r"\bniema\b", "nie ma"), (r"\bnapewno\b", "na pewno"),
    (r"\bnarazie\b", "na razie"), (r"\bżeczywiście\b", "rzeczywiście"),
    (r"\brzeczywiscie\b", "rzeczywiście"), (r"\brzółty\b", "żółty"),
    (r"\bzółty\b", "żółty"), (r"\brzaba\b", "żaba"), (r"\brzeka\b", "rzeka"),
    (r"\bżeka\b", "rzeka"), (r"\bmuzę\b", "muszę"), (r"\bprosze\b", "proszę"),
    (r"\bdziekuje\b", "dziękuję"), (r"\btakze\b", "także"),
    (r"\bwszedzie\b", "wszędzie"), (r"\bze\b(?=\s)", "że"),
    (r"\bniestety\b", "niestety"), (r"\bmoge\b", "mogę"),
    (r"\bprawde\b", "prawdę"), (r"\bjuz\b", "już"),
]

# ---------------------------------------------------------------------------
# 芬兰语（fi-FI）：常见拼写错误（复合词分写、口语拼写）
# ---------------------------------------------------------------------------
FI_RULES = [
    (r"\baijon\b", "aion"), (r"\bniinkuin\b", "niin kuin"),
    (r"\bkaikkia\b", "kaikkea"),
]

# ---------------------------------------------------------------------------
# 汇总与编译
# ---------------------------------------------------------------------------
ALL_RULES = {
    'zh-cn': ZH_RULES,
    'en-us': EN_US_RULES,
    'en-uk': EN_UK_RULES,
    'de-de': DE_RULES,
    'es-es': ES_RULES,
    'pl-pl': PL_RULES,
    'fi-fi': FI_RULES,
}

COMPILED = {}
for _lang, _rules in ALL_RULES.items():
    _compiled = []
    for _pat, _correct in _rules:
        try:
            # IGNORECASE：句首大写（Your/Mas/Das）同样命中；对中文无影响
            _compiled.append((re.compile(_pat, re.IGNORECASE), _correct))
        except re.error:
            pass
    COMPILED[_lang] = _compiled


#纯手搓哈哈哈