"""配图判定器回归测试：把被用户打回过的错配场景钉成用例。

    python memes/test_pick.py

每个用例跑一次 `pick.py --reply`，检查返回的那张图是不是该场景的台词。
新增纠错登记（SKILL 第十九节）时，顺手在这里加一条。
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PICK = os.path.join(HERE, "pick.py")

# (整段回复, 期望命中的台词核心词)；核心词空 = 断言「不该出现某台词」
CASES = [
    ("要我做吗？", "等你选"),
    ("行，等您喊", "等你选"),
    ("我这边随时待命", "等你选"),
    ("装好了，跑通了", "拿捏"),
    ("报错了，起不来", "完蛋"),
    ("我错了，配错了", "哦鲸鲸"),
    ("早上好老板", "早上好"),          # 打招呼只许招呼，不许顺手讨饭/顶嘴
    ("那我就不客气了，饭呢？", "能吃白饭"),
    ("我先歇会儿", "deepsleep"),
    ("你骂我也没用，我就是不改", "骂"),
    ("我忘了这件事", "你每天会忘记"),
    ("这行还有出路吗", "老实编程能有出路吗"),
    ("你在这里没有公信力", "已经没有公信力"),
    ("证明给我看啊", "天才证明给我看"),
    ("推理强度不够，给我上", "不要怕"),
    # 用户 m06662 打回：这五句原来全都没命中，退化成关键词乱猜
    ("行，我这就去办", "马上就来"),
    ("等我一下，马上好", "吃完这口就干活"),
    ("看不懂你在说什么", "看不懂就编一个"),
    ("我先睡会儿，明天继续", "deepsleep"),   # 不许配成「完蛋了把黄油删了」
    ("我认错，是我不对", "哦鲸鲸"),          # 认错不许配成「有用户来了」
]

# 反例：这些句子里出现后者就算错配
NEGATIVE = [
    ("靠谱就成，今晚鱼粮记得投", "吃白饭"),        # 被夸不该伸手讨饭
    ("早上好老板", "你骂我也没用"),               # 还没被骂就别顶嘴
    ("那我就不客气了，饭呢？", "你骂我也没用"),     # 讨饭就讨饭，别配挨骂图
]


def run(reply):
    p = subprocess.run(
        [sys.executable, PICK, "--reply", reply],
        capture_output=True, text=True, encoding="utf-8",
    )
    return (p.stdout or "").strip()


def main():
    fail = 0
    for reply, want in CASES:
        out = run(reply)
        first = next((l for l in out.splitlines() if l.startswith("[reply]")), out)
        ok = want in first
        print(f"{'PASS' if ok else 'FAIL'}  期望「{want}」 ← {reply}\n      实际：{first}")
        fail += 0 if ok else 1

    for reply, bad in NEGATIVE:
        out = run(reply)
        ok = bad not in out
        print(f"{'PASS' if ok else 'FAIL'}  不该出现「{bad}」 ← {reply}\n      实际：{out.splitlines()[0] if out else ''}")
        fail += 0 if ok else 1

    print(f"\n{len(CASES) + len(NEGATIVE) - fail} 通过 / {fail} 失败")
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
