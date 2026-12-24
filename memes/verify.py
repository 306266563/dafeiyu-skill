"""校验仓库内 Markdown 引用的表情包文件是否存在（死链检测）。

扫描范围：仓库根目录及所有子目录里的 .md（跳过 .git、local、__pycache__）。
用法：python memes/verify.py
退出码：0 = 无死链，1 = 有死链
"""
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
IMG_EXT = (".png", ".jpg", ".jpeg", ".webp", ".gif")
SKIP_DIRS = {".git", "local", "__pycache__", ".githooks", "node_modules"}

# 匹配 memes/xxx.png 或 memes\xxx.png
PAT = re.compile(r"memes[/\\]([^`|\s\)]+?\.(?:png|jpg|jpeg|webp|gif))")
PLACEHOLDERS = {"名字.png", "原图名-黑色版.png", "xxx.png", "<名字>.png", "<台词>.png"}


def docs():
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(files):
            if name.lower().endswith(".md"):
                yield os.path.join(base, name)


def main():
    have = {f for f in os.listdir(HERE) if f.lower().endswith(IMG_EXT)}
    dead, refs = {}, 0
    for doc in docs():
        text = open(doc, encoding="utf-8").read()
        text = re.sub(r"（原名\s*`memes/[^`]+?\.png`）", "", text)
        for name in PAT.findall(text):
            refs += 1
            if name in have or name in PLACEHOLDERS:
                continue
            dead.setdefault(os.path.relpath(doc, ROOT), []).append(name)

    print(f"引用总数 {refs}，图库 {len(have)} 张，扫描文档 {sum(1 for _ in docs())} 个")
    if not dead:
        print("死链：0 ✅")
        return 0
    for doc, names in dead.items():
        uniq = sorted(set(names))
        print(f"\n死链 {len(uniq)} 个 @ {doc}")
        for n in uniq:
            print(f"  ✗ memes/{n}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
