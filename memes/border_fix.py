"""裁掉图片四周的异色细边框（截图残留的黑线、彩色线）。

判据：某条边最外 1px 是纯色（>85% 同色），且往里 `max(8, 短边/12)` 处的主色与它差得很远，
并且这圈异色只占很窄一条（<=30px）——那就裁掉。

用法：
  python memes/border_fix.py --dry          # 只报告
  python memes/border_fix.py                # 直接裁并覆盖
  python memes/border_fix.py --files a.png b.png
"""
import argparse
import os
import sys
from collections import Counter

from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")

MEMES = os.path.dirname(os.path.abspath(__file__))


def dist(a, b):
    return sum(abs(x - y) for x, y in zip(a, b))


def mode_of(lst):
    return Counter(lst).most_common(1)[0][0]


def detect(im):
    w, h = im.size
    px = im.load()
    depth = max(8, min(w, h) // 12)
    res = {}
    lines = {
        "上": ([px[x, 0] for x in range(w)], [px[x, depth] for x in range(w)], "v", 0),
        "下": ([px[x, h - 1] for x in range(w)], [px[x, h - 1 - depth] for x in range(w)], "v", h - 1),
        "左": ([px[0, y] for y in range(h)], [px[depth, y] for y in range(h)], "h", 0),
        "右": ([px[w - 1, y] for y in range(h)], [px[w - 1 - depth, y] for y in range(h)], "h", w - 1),
    }
    for name, (outer, inner, axis, coord) in lines.items():
        c_out, c_in = mode_of(outer), mode_of(inner)
        share = outer.count(c_out) / len(outer)
        if share < 0.85 or dist(c_out, c_in) <= 45:
            continue
        # 白边不裁：那是白底图的正常留白，裁了反而切到描边
        if sum(c_out) / 3 > 235 and max(c_out) - min(c_out) < 20:
            continue
        # 量带宽：沿中线往里走，第一处颜色变掉的位置
        band = 0
        limit = min(40, (h if axis == "h" else w) // 3)
        for i in range(limit):
            p = (coord - i, h // 2) if axis == "h" else (w // 2, coord - i)
            if name in ("右",):
                p = (coord - i, h // 2)
            elif name in ("下",):
                p = (w // 2, coord - i)
            elif name == "左":
                p = (i, h // 2)
            else:
                p = (w // 2, i)
            if dist(px[p], c_out) <= 45:
                band += 1
            else:
                break
        if 1 <= band <= 30:
            res[name] = {"color": c_out, "band": band, "share": round(share, 2)}
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--files", nargs="*")
    args = ap.parse_args()

    files = args.files or [f for f in sorted(os.listdir(MEMES)) if f.lower().endswith(".png")]
    hit = []
    for f in files:
        p = f if os.path.isabs(f) else os.path.join(MEMES, f)
        if not os.path.exists(p):
            continue
        im = Image.open(p).convert("RGB")
        b = detect(im)
        if not b:
            continue
        hit.append((os.path.basename(p), b, im.size))
        if args.dry:
            continue
        w, h = im.size
        box = (
            b.get("左", {}).get("band", 0),
            b.get("上", {}).get("band", 0),
            w - b.get("右", {}).get("band", 0),
            h - b.get("下", {}).get("band", 0),
        )
        if box[2] - box[0] < 32 or box[3] - box[1] < 32:
            print(f"跳过（裁完太小）{os.path.basename(p)}")
            continue
        im.crop(box).save(p, "PNG")

    print(f"{'疑似异色边' if args.dry else '已裁'} {len(hit)} 张")
    for name, b, size in hit:
        desc = "  ".join(f"{k}:{v['color']}x{v['band']}" for k, v in b.items())
        print(f"  {size}  {desc}  <- {name}")


main()
