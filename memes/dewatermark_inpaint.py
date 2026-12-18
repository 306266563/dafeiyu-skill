#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基于 cv2.inpaint 的水印去除脚本。
用法:
  python dewatermark_inpaint.py <原图> <x0> <y0> <x1> <y1> [输出图]
  在原图指定 bbox 区域内检测"比背景略暗的浅灰水印字"，用 NS inpainting 擦除。
  不写输出图时默认覆盖原图（-i 原地模式）。
"""
import sys, numpy as np, cv2
from PIL import Image

def detect_and_inpaint(src, box, dark_lo=-50, dark_hi=-2, blur=25, dilate=3, radius=3):
    im = Image.open(src).convert("RGB")
    img = np.asarray(im)[:, :, ::-1].copy()  # RGB->BGR
    h, w = img.shape[:2]
    x0, y0, x1, y1 = box
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(w, x1), min(h, y1)

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    bg = cv2.GaussianBlur(gray, (0, 0), blur)
    diff = gray - bg

    mask = np.zeros((h, w), np.uint8)
    band = diff[y0:y1, x0:x1]
    # 深字压浅底：diff 负值（比背景暗）
    roi_dark = (band < dark_hi) & (band > dark_lo)
    # 白字压深底：diff 正值（比背景亮）
    roi_light = (band > -dark_hi) & (band < -dark_lo)
    roi = roi_dark | roi_light
    mask[y0:y1, x0:x1][roi] = 255

    n = int(mask.sum() // 255)
    if n == 0:
        return None, n

    mask = cv2.dilate(mask, np.ones((3, 3), np.uint8), iterations=dilate)
    result = cv2.inpaint(img, mask, radius, cv2.INPAINT_NS)
    out = result[:, :, ::-1]
    return Image.fromarray(out), n

if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) < 5:
        print(__doc__)
        sys.exit(1)
    src = args[0]
    x0, y0, x1, y1 = map(int, args[1:5])
    out = args[5] if len(args) > 5 else src
    res, n = detect_and_inpaint(src, (x0, y0, x1, y1))
    if res is None:
        print(f"未检测到水印候选像素: {src}")
        sys.exit(0)
    res.save(out)
    print(f"已处理 {src} -> {out}（候选 {n} px, bbox ({x0},{y0})-({x1},{y1})）")
