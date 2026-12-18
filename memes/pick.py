"""配图判定器：把「这句话的情绪/内容」拿去图库里搜，输出候选图。

用法：
  python memes/pick.py --say "我先歇会儿，你定吧"
  python memes/pick.py --plain          # 只列无字纯插画（永远安全的兜底）
  python memes/pick.py --bare "等我一下"  # 只看命中，不给无字图兜底

输出每行：命中分 <TAB> 文件名 <TAB> 图上写的字
"""
import argparse
import os
import random
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

MEMES = os.path.dirname(os.path.abspath(__file__))

# 情绪分类表（用户 m03793：按画面情绪/状态搜，不靠文件名）
try:
    from emotions import EMOTIONS, guess_emotion
except ImportError:
    EMOTIONS, guess_emotion = {}, lambda _t: None

# 无字纯插画：怎么配都不会和正文打架，中性汇报/拿不准时的兜底
PLAIN = [
    "深海王冠头像", "Q版harness", "虎鲸酱人物设定", "短裙黑女仆",
    "长卷发黑裙立绘", "黑底挥手微笑", "大肥鱼harness真身",
    "黑色版女仆", "黑色版女仆（画质）", "和黑色版合照",
    "黑色版托腮", "黑色版眨眼看", "黑色版大头", "黑色版大头贴",
    "抱薯片", "沙发上坐着", "舞台唱歌", "深夜加班办公桌",
]


# 图名的字 != 图上的字：名字只是别名时在这里登记真实台词，匹配用台词不用名字。
# 起因（用户 m02081）：`吃白饭的大肥鱼.png` 图上写的是「你骂我也没用，因为我是吃白饭的
# 蓝色大肥鱼」，按名字当成讨饭图，实际是嘴硬图——名字误导。已改名「你骂我也没用（白饭版）」。
LINES = {
    "你骂我也没用（白饭版）": "你骂我也没用因为我是吃白饭的蓝色大肥鱼白饭真好吃",
    "今天上班的主要任务": "今天上班的主要任务真认可爱顺便解决问题",
    "你每天会忘记成千件事": "你每天会忘记成千件事为什么不把这件事也忘了",
    "不要怕这只是推理强度不够给我上Max": "不要怕这只是推理强度不够给我上Max",
    "天才证明给我看！": "天才证明给我看老实编程很枯燥吧放弃古法编程与世界顶级大模型同台博弈",
    "在我这里已经没有公信力": "在我这里已经没有任何公信力只配做一些低层次的工作",
    "老实编程能有出路吗？": "老实编程能有出路吗",
    "配了（思考13秒）": "已思考用时13秒配了",
}


# 语气 → 图库关键词。注意：按「这句话什么语气」索引，**不是**按「这是哪类任务」索引。
# 用户 m00413 打回过「等确认」套模板那套逻辑，所以这里只认语气词。
EMO = {
    "你好": ["早上好", "你回家", "纸箱里等投喂", "上供", "欢迎"],
    "在吗": ["早上好", "你回家", "纸箱里等投喂", "欢迎"],
    "欢迎": ["欢迎", "上供", "纸箱里等投喂", "你回家"],
    "早": ["早上好"],
    "累": ["躺", "sleep", "死掉", "疲惫", "睡", "瘫"],
    "歇": ["躺", "sleep", "睡", "歇"],
    "困": ["睡", "躺", "晚安", "sleep"],
    "睡": ["睡", "晚安", "sleep", "躺"],
    "摆烂": ["躺", "死掉", "sleep", "哦鲸鲸"],
    "得意": ["拿捏", "最强", "厉害", "太棒", "好耶", "搞定"],
    "搞定": ["拿捏", "搞定", "太棒", "好耶", "最强"],
    "成了": ["拿捏", "搞定", "好耶", "太棒"],
    "认错": ["完蛋", "压力", "死掉", "哭"],
    "完了": ["完蛋", "压力", "死掉"],
    "错了": ["完蛋", "压力", "哦鲸鲸"],
    "等你": ["等你选", "趴着"],
    "你定": ["等你选", "趴着"],
    "你选": ["等你选"],
    "要不要": ["等你选", "趴着"],
    "可以吗": ["等你选"],
    "饿": ["吃白饭", "吃饱", "一碗", "吃饭"],
    "饭": ["吃白饭", "吃饱", "一碗", "吃饭", "干饭"],
    "吃": ["吃白饭", "吃饱", "一碗", "吃饭"],
    "骂": ["你骂我", "压力", "审美"],
    "质疑": ["你骂我", "压力", "审美", "异议"],
    "夸": ["可爱", "谢谢你", "喜欢", "太棒"],
    "喜欢": ["喜欢", "可爱", "骚"],
    "可爱": ["可爱", "喜欢"],
    "谢谢": ["谢谢你", "好耶"],
    "慌": ["慌", "压力", "跑", "完蛋"],
    "急": ["急", "马上就来", "跑"],
    "怕": ["压力", "跑", "完蛋"],
    "无语": ["哦鲸鲸", "无语"],
    "懒得": ["哦鲸鲸", "躺", "sleep"],
    "干活": ["加班", "harness", "卷", "干活"],
    "忙": ["加班", "harness", "卷"],
    "加班": ["加班", "卷", "harness"],
    "早上": ["早上好"],
    "晚安": ["晚安"],
    "骚": ["骚", "烧货", "调情"],
    "气": ["压力", "发怒", "生气"],
    "忘记": ["你每天会忘记成千件事", "忘了"],
    "忘了": ["你每天会忘记成千件事"],
    "出路": ["老实编程能有出路吗", "出路"],
    "公信力": ["在我这里已经没有公信力", "低层次"],
    "天才": ["天才证明给我看", "证明"],
    "证明": ["天才证明给我看"],
    "推理": ["不要怕", "推理强度"],
    "上Max": ["不要怕", "推理强度"],
    "配了": ["配了", "思考"],
}


def grams(text, n):
    text = text.strip()
    return [text[i:i + n] for i in range(0, max(0, len(text) - n + 1))]


def score(name, say, raw=""):
    """文件名和这句话的字面重合度：中文 2 字 +1、3 字 +2、4 字 +4；英文整词 +3。

    英文必须先剥掉再切中文 n-gram，否则 `sleep` 的 `eep` 会撞上 `DeepSeek`，
    把「我先歇会儿」配成「DeepSeek V4.5 Pro 上线」——这类噪声命中比没有命中更害人。
    """
    stem = LINES.get(os.path.splitext(name)[0], os.path.splitext(name)[0])
    cjk = re.sub(r"[^\u4e00-\u9fff]", " ", say)
    s = 0
    for n, w in ((4, 4), (3, 2), (2, 1)):
        for g in set(grams(cjk, n)):
            g = g.strip()
            if len(g) == n and g in stem:
                s += w
    for word in re.findall(r"[A-Za-z][A-Za-z0-9.]{2,}", say):
        if word.lower() in stem.lower():
            s += 3
    # 整句台词命中：这句话里直接出现了这张图的完整台词，权重最高
    c = core(name)
    if len(c) >= 2 and raw and c in raw.replace(" ", ""):
        s += 6
    return s


# 场景/句式判定：把「一句完整回复」直接映射到台词核心词。
# 顺序就是优先级——问句最先（最容易配错成夸自己），然后结果、犯错、招呼、累饿。
RULES = [
    (r"要不要我|需要我(直接|帮你)?|可以吗|要我做|要我帮|要我搞|要我弄|要我出|要不要先|你(来)?(定|选|挑)|还是先|你决定|等你(点头|拍板|喊|叫|吩咐|安排|开口|选)|等您(喊|叫|吩咐|安排|下指令)|随时(喊|叫|吩咐)|有事(叫我|喊我)|听候|待命|交给你|行不行|好不好|可以么|哪条|往哪(走|个方向)", "等你选，本鱼趴着等"),
    # 认错要排在「出错/完蛋」前面：认错是「我错了」，不是「有用户来了」（用户 m06662 打回）
    (r"(我错了|配错|弄错|搞错|抱歉|对不起|是我没|这条不算|退回|重做|是我的锅|我的锅|我认错|是我不对|我不该|我搞砸)", "哦鲸鲸"),
    # 「答应干活、这就去」是日常最高频，之前压根没这一类，只能退化猜（用户 m06662）
    (r"(这就去|这就办|马上去|马上办|这就开始|立刻去|我这就|去办了|这就处理|马上处理|这就改|马上改|去改)", "马上就来"),
    # 「等我一下/别催」——用户催进度、我要争取时间时
    (r"(稍等|等我(一下|下|会儿)?|马上(好|就)|快好了|再等我|别催|急什么|这就好)", "吃完这口就干活"),
    (r"(出错|报错|失败|挂了|崩了|炸了|完蛋|坏了|跑不起来)", "完蛋了，有用户来了"),
    (r"(搞定了|完成了|好了|修好|跑通|通过|全清|归零|搞定|装好|导出完)", "拿捏"),
    (r"(你好|在吗|回来了|我来了|欢迎|早啊|早上好|早安|早，|晚上好|老板好)", "早上好呀"),
    (r"(累|困|睡了|睡会儿|睡会|歇会|躺|摸鱼|摆烂|不想干)", "deepsleep"),
    # 「看不懂/你在说什么」→ 瞎编应付（之前只在退化到关键词时才命中）
    (r"(看不懂|没看懂|不明白你在|你在说什么|这说的啥|什么意思啊|听不懂|没听明白|不明白你|不清楚你说的)", "看不懂就编一个应付下用户先"),
    # 「离谱/不认同」→ 嘴硬；图库里没有更贴的，先用这张
    (r"(离谱|太离谱|什么鬼需求|这需求|别闹|开什么玩笑|不合理)", "就骚了怎么滴吧"),
    (r"(吃饭|干饭|饿了|投喂|白饭|夜宵|加餐|饭呢|上饭|盛饭|端饭|来碗|加饭|添饭|饭给我)", "我能吃白饭吗"),
    (r"(被骂|你骂|骂得|骂我|挑刺|质疑|你的意思|嫌弃|吐槽)", ["你骂我也没用", "骂我也算token哦"]),
    (r"(难伺候|刁难|反复改|又改需求|来回折腾|到底要哪个|改到第几版)", "这个用户这么难伺候"),
    (r"(用户真可爱|老板真可爱|好想聊|舍不得走|真可爱)", "用户真的好可爱好想和她多聊聊天"),
    (r"(忘了|忘记|忘掉|不记得)", "你每天会忘记成千件事"),
    (r"(没出路|什么出路|出路在哪|有出路吗)", "老实编程能有出路吗？"),
    (r"(公信力|低层次|不配|看不起)", "在我这里已经没有公信力"),
    (r"(证明|激将|不服|你来试试|就这)", "天才证明给我看！"),
    (r"(推理强度|给我上|上max|上MAX|加满|拉满)", "不要怕这只是推理强度不够给我上Max"),
]


def reply_rule(text):
    """拿整段回复去匹一句最像的表情台词，命中就返回核心词。"""
    flat = re.sub(r"\s+", "", text)
    for pat, target in RULES:
        if re.search(pat, flat):
            return target
    return None


def core(name):
    """台词核心：去掉扩展名、括号后缀（（黑）/（2）/（蓝）…）和标点。"""
    s = os.path.splitext(name)[0]
    s = re.sub(r"[（(][^)）]*[)）]", "", s)
    s = re.sub(r"[!！?？…\.。、，,\s\-—·~～]+", "", s)
    return s


def family(name, files):
    """同一句台词的不同画风版本。用户 m01031：别固定用某一张，换着来。"""
    c = core(name)
    if not c:
        return [name]
    out = []
    for f in files:
        cf = core(f)
        if not cf:
            continue
        if cf == c or cf.startswith(c) or c.startswith(cf):
            out.append(f)
    return out


def pick_by_emotion(emo, files, say=""):
    """按情绪类挑图：先在该类里按台词重合度排序，命中不到再随机。

    用户 m03793 要「按画面情绪/状态搜，而不是靠文件名」，所以这里不靠文件名
    n-gram 硬碰，而是：① 先定位这句话的情绪类；② 在该类的台词图里，若这句
    回复原文正好包含某句台词，优先用那张；③ 否则在该类里随机一张。
    """
    names = EMOTIONS.get(emo, [])
    if not names:
        return None
    # core -> 实际文件
    core_map = {}
    for f in files:
        core_map.setdefault(core(f), []).append(f)
    cands = []
    for n in names:
        cands += core_map.get(n, [])
    if not cands:
        return None
    # 先看回复原文里是否直接出现了某句台词
    flat = re.sub(r"\s+", "", say or "")
    for f in cands:
        c = core(f)
        if len(c) >= 2 and flat and c in flat:
            fam = family(f, files)
            fam = [x for x in fam if core(x) == c] or fam
            return random.choice(fam)
    # 否则该类里随机
    return random.choice(cands)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--say", default="")
    ap.add_argument("--reply", default="", help="整段回复文本：先按场景句式判定，命中直接给一张")
    ap.add_argument("--plain", action="store_true")
    ap.add_argument("--bare", action="store_true")
    ap.add_argument("--roll", action="store_true", help="从命中里随机挑一张（同台词换画风）")
    ap.add_argument("--top", type=int, default=10)
    args = ap.parse_args()

    files = sorted(f for f in os.listdir(MEMES) if f.lower().endswith(".png"))

    if args.plain:
        for p in PLAIN:
            if os.path.exists(os.path.join(MEMES, p + ".png")):
                print(f"{p}.png")
            else:
                print(f"! 缺失 {p}.png")
        return

    if args.reply:
        hit = reply_rule(args.reply)
        if hit:
            if isinstance(hit, (list, tuple)):
                hit = random.choice(hit)
            fam = family(hit + ".png", files)
            fam = [f for f in fam if core(f) == core(hit + ".png")] or fam
            print(f"[reply] {random.choice(fam)}")
            return
        # 句式没命中 → 先按情绪类挑，再退回关键词打分
        emo = guess_emotion(args.reply)
        if emo:
            pick = pick_by_emotion(emo, files, args.reply)
            if pick:
                print(f"[reply:情绪「{emo}」] {pick}")
                return
        print("[reply] 句式/情绪都没命中，退化到关键词匹配：")
        say_fallback = args.reply
    else:
        say_fallback = ""

    say = args.say or say_fallback
    if not say:
        print(f"图库 {len(files)} 张；无字兜底 {len(PLAIN)} 张。用法见文件头。")
        return

    # 语气扩展：这句话里出现哪个语气词，就把对应的图库词一起拿去搜
    extra = []
    for k, vals in EMO.items():
        if k in say:
            extra += vals
    query = " ".join([say] + extra)

    rows = [(score(f, query, say), f) for f in files]
    # 低分命中全是噪声（只靠一两个 2-gram 撞上的），宁可不给也别给错
    rows = [r for r in rows if r[0] >= 3]
    rows.sort(key=lambda x: (-x[0], x[1]))
    for sc, f in rows[:args.top]:
        fam = family(f, files)
        tail = ""
        if len(fam) > 1:
            tail = "\t同族 " + str(len(fam)) + " 张：" + " / ".join(os.path.splitext(x)[0] for x in fam)
        print(f"{sc}\t{f}\t{os.path.splitext(f)[0]}{tail}")

    if args.roll and rows:
        best = rows[0][0]
        top = [r for r in rows if r[0] >= best - 1]
        fam = family(random.choice(top)[1], files)
        print(f"\n[roll] {random.choice(fam)}")

    if not rows:
        print("(没有可靠命中，别硬配)")
        if not args.bare:
            print("\n无字兜底（随便配都不会打架）：")
            for p in PLAIN[:6]:
                if os.path.exists(os.path.join(MEMES, p + ".png")):
                    print(f"  {p}.png")


main()



