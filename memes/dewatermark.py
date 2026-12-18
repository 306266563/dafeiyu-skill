"""去右下角水印：把「白底区域里的浅灰像素」（小红书号 / 知乎@ / 公众号 那类）刷成纯白。

用法：
  python memes/dewatermark.py "memes/好耶.png"              # 单张
  python memes/dewatermark.py memes/*.png --dry             # 只看会动多少像素，不写盘
  python memes/dewatermark.py "memes/好耶.png" --frac 0.5,0.65 --thr 120

默认只处理右下角（x>55% 且 y>70%）。**深色背景、复杂构图别用**：
灰阶判断在暗底上会把阴影也当水印，压在图上的水印要靠裁切或换图。
"""
import argparse
import os
import sys

from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")


def clean(path, x_frac, y_frac, thr, sat, dry):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    x0, y0 = int(w * x_frac), int(h * y_frac)
    px = im.load()
    n = 0
    for y in range(y0, h):
        for x in range(x0, w):
            r, g, b = px[x, y]
            if min(r, g, b) > thr and max(r, g, b) - min(r, g, b) < sat:
                if not dry:
                    px[x, y] = (255, 255, 255)
                n += 1
    if not dry and n:
        im.save(path, "PNG")
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--frac", default="0.55,0.70", help="起点比例 x,y")
    ap.add_argument("--thr", type=int, default=110, help="亮度下限，越低清得越狠")
    ap.add_argument("--sat", type=int, default=40, help="饱和度上限（灰才算）")
    ap.add_argument("--dry", action="store_true")
    args = ap.parse_args()

    xf, yf = (float(v) for v in args.frac.split(","))
    hit = 0
    for f in args.files:
        if not os.path.exists(f):
            print(f"! 没有 {f}")
            continue
        n = clean(f, xf, yf, args.thr, args.sat, args.dry)
        if n:
            hit += 1
        print(f"{'[dry] ' if args.dry else ''}{f}\t白化 {n} px")
    print(f"\n{'命中' if args.dry else '改动'} {hit} 张")


main()
