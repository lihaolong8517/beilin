# -*- coding: utf-8 -*-
"""生成分享卡（竖版 1080×1720 / 方版 1080×1200 / OG 横版 1200×630）+ 独立二维码图。
二维码按整数倍模块渲染、纯白方形底、留足静区；生成后用 OpenCV 在整图上回读校验
（整图能识别，微信长按识别才靠谱）。"""
import os
import random

import qrcode
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'share')
URL = 'https://lihaolong8517.github.io/beilin/'
SHORT = 'lihaolong8517.github.io/beilin'

PAPER = (246, 241, 230)
PAPER_D = (238, 230, 213)
INK = (42, 36, 29)
SUB = (107, 95, 76)
RED = (156, 34, 27)
GOLD = (184, 137, 47)

SONG = 'C:/Windows/Fonts/simsun.ttc'
SONGB = 'C:/Windows/Fonts/simsunb.ttf'
KAI = 'C:/Windows/Fonts/simkai.ttf'
HEI = 'C:/Windows/Fonts/simhei.ttf'
PHOTOS = ['P06', 'P12', 'P04']
QR_DARK = (26, 22, 18)


def F(path, size):
    return ImageFont.truetype(path, size)


def tracked(d, cx, y, text, font, fill, tracking=0):
    ws = [d.textlength(ch, font=font) for ch in text]
    total = sum(ws) + tracking * (len(text) - 1)
    x = cx - total / 2
    for ch, w in zip(text, ws):
        d.text((x, y), ch, font=font, fill=fill)
        x += w + tracking
    return total


def paper(w, h, seed=7):
    img = Image.new('RGB', (w, h), PAPER)
    d = ImageDraw.Draw(img)
    rnd = random.Random(seed)
    for _ in range(int(w * h / 900)):
        x, y = rnd.randrange(w), rnd.randrange(h)
        d.point((x, y), PAPER_D if rnd.random() < 0.6 else (250, 246, 237))
    return img.filter(ImageFilter.GaussianBlur(0.4))


def frame(img, m=46, w=2, gap=7):
    d = ImageDraw.Draw(img)
    W, H = img.size
    d.rectangle([m, m, W - m - 1, H - m - 1], outline=RED, width=w)
    d.rectangle([m + gap, m + gap, W - m - gap - 1, H - m - gap - 1], outline=(178, 137, 86), width=1)


def seal(size=76):
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([3, 3, size - 3, size - 3], radius=int(size * .18), outline=RED, width=max(2, size // 26))
    d.rounded_rectangle([10, 10, size - 10, size - 10], radius=int(size * .13), outline=RED, width=max(1, size // 48))
    f = F(SONG, int(size * .46))
    b = d.textbbox((0, 0), '碑', font=f)
    d.text(((size - (b[2] - b[0])) / 2 - b[0], (size - (b[3] - b[1])) / 2 - b[1] - size * .02), '碑', font=f, fill=RED)
    return img


def qr_plain(url, target, border=4, pad=22):
    """纯白方形底、四模块静区、整数倍模块。圆角遮罩会切掉静区，识别率会掉，这里不用。"""
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=1, border=border)
    q.add_data(url)
    q.make(fit=True)
    modules = q.modules_count + border * 2
    scale = max(4, round(target / modules))
    q.box_size = scale
    qr = q.make_image(fill_color=QR_DARK, back_color=(255, 255, 255)).convert('RGB')
    side = modules * scale
    card = Image.new('RGB', (side + pad * 2, side + pad * 2), (255, 255, 255))
    card.paste(qr, (pad, pad))
    return card


def photo(name, w, h, focus=0.34):
    p = os.path.join(HERE, 'images', name + '.jpg')
    im = Image.open(p).convert('RGB')
    sw, sh = im.size
    scale = max(w / sw, h / sh)
    im = im.resize((max(1, int(sw * scale)), max(1, int(sh * scale))), Image.LANCZOS)
    sw, sh = im.size
    left = (sw - w) // 2
    top = int((sh - h) * focus)
    im = im.crop((left, top, left + w, top + h))
    im = Image.blend(im, Image.new('RGB', im.size, (247, 240, 226)), 0.10)
    card = Image.new('RGB', (w + 6, h + 6), (255, 253, 247))
    card.paste(im, (3, 3))
    ImageDraw.Draw(card).rectangle([0, 0, card.size[0] - 1, card.size[1] - 1], outline=(198, 186, 162), width=1)
    return card


def drop_shadow(img, blur=8, alpha=46, dy=5):
    pad = blur * 3
    w, h = img.size
    sh = Image.new('RGBA', (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    sh.paste(Image.new('RGBA', (w, h), (60, 48, 30, alpha)), (pad, pad + dy))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    sh.alpha_composite(img.convert('RGBA'), (pad, pad))
    return sh, pad


def paste_shadow(img, card, x, y):
    sh, pad = drop_shadow(card)
    img.paste(sh, (x - pad, y - pad), sh)


def photo_strip(img, cx, y, pw, ph, gap):
    total = (pw + 6) * 3 + gap * 2
    left = cx - total // 2
    for i, nm in enumerate(PHOTOS):
        paste_shadow(img, photo(nm, pw, ph), left + i * (pw + 6 + gap), y)


def stats_row(d, cx, y, items, gap=222, num=46, lbl=20):
    start = cx - (len(items) - 1) * gap / 2
    for i, (n, l) in enumerate(items):
        x = start + i * gap
        fn, fl = F(SONG, num), F(SONG, lbl)
        d.text((x - d.textlength(n, font=fn) / 2, y), n, font=fn, fill=RED)
        d.text((x - d.textlength(l, font=fl) / 2, y + num + 16), l, font=fl, fill=SUB)


def build_vertical():
    W, H = 1080, 1720
    img = paper(W, H)
    d = ImageDraw.Draw(img)
    cx = W // 2
    s = seal(78)
    img.paste(s, (cx - 39, 92), s)

    tracked(d, cx, 196, '中医碑林', F(KAI, 104), INK, 14)
    d.line([(cx - 250, 352), (cx + 250, 352)], fill=(186, 168, 132), width=1)
    tracked(d, cx, 368, '碑文图文对照册', F(SONG, 30), SUB, 10)
    d.line([(cx - 250, 428), (cx + 250, 428)], fill=(186, 168, 132), width=1)

    photo_strip(img, cx, 470, 292, 360, 24)

    tracked(d, cx, 886, '碑石所载　方药所存', F(KAI, 34), (110, 92, 68), 6)
    stats_row(d, cx, 962, [('121', '通碑刻'), ('217', '首方剂'), ('7', '类体裁'), ('10', '科专科')])
    d.line([(cx - 300, 1080), (cx + 300, 1080)], fill=(206, 192, 166), width=1)

    q = qr_plain(URL, 330)
    qx, qy = cx - q.size[0] // 2, 1104
    img.paste(q, (qx, qy))
    y = qy + q.size[1] + 14
    tracked(d, cx, y, '微信扫码或长按识别', F(SONG, 26), INK, 4)
    y += 44
    tracked(d, cx, y, '上千通石碑、众多传承药方，持续免费更新中', F(SONG, 22), SUB, 2)
    y += 42
    tracked(d, cx, y, SHORT, F(HEI, 22), (122, 108, 86), 1)
    y += 40
    tracked(d, cx, y, '整理：现象话家　·　内容免费，随碑续录', F(SONG, 20), SUB, 2)

    frame(img)
    p = os.path.join(OUT, '分享卡_竖版.png')
    img.save(p, optimize=True)
    return p, (qx, qy, q.size[0], q.size[1])


def build_square():
    W, H = 1080, 1200
    img = paper(W, H, seed=11)
    d = ImageDraw.Draw(img)
    cx = W // 2
    s = seal(66)
    img.paste(s, (cx - 33, 58), s)
    tracked(d, cx, 144, '中医碑林', F(KAI, 82), INK, 12)
    tracked(d, cx, 258, '碑文图文对照册 · 一百二十一通', F(SONG, 24), SUB, 4)

    photo_strip(img, cx, 306, 206, 244, 16)
    stats_row(d, cx, 588, [('121', '通碑刻'), ('217', '首方剂'), ('10', '科专科')], gap=228, num=42, lbl=19)
    d.line([(cx - 300, 686), (cx + 300, 686)], fill=(206, 192, 166), width=1)

    q = qr_plain(URL, 280)
    qx, qy = cx - q.size[0] // 2, 704
    img.paste(q, (qx, qy))
    y = qy + q.size[1] + 10
    tracked(d, cx, y, '微信扫码或长按识别', F(SONG, 22), INK, 3)
    tracked(d, cx, y + 34, '上千通石碑 · 持续免费更新', F(SONG, 20), SUB, 2)
    tracked(d, cx, y + 66, SHORT, F(HEI, 18), (122, 108, 86), 0)

    frame(img, m=38, gap=6)
    p = os.path.join(OUT, '分享卡_方版.png')
    img.save(p, optimize=True)
    return p, (qx, qy, q.size[0], q.size[1])


def build_og():
    W, H = 1200, 630
    img = paper(W, H, seed=23)
    d = ImageDraw.Draw(img)
    s = seal(62)
    img.paste(s, (84, 82), s)
    d.text((160, 92), '中医碑林 · 碑文图文对照册', font=F(SONG, 38), fill=INK)
    d.text((86, 196), '一百二十一通碑刻，二百一十七首方剂', font=F(SONG, 29), fill=SUB)
    d.text((86, 244), '原碑影像与释文逐条对照，附临床专科索引', font=F(SONG, 29), fill=SUB)
    d.text((86, 308), '上千通石碑 · 众多传承药方 · 持续免费更新', font=F(SONG, 27), fill=RED)
    d.line([(86, 380), (700, 380)], fill=(200, 186, 160), width=1)
    d.text((86, 400), SHORT, font=F(HEI, 25), fill=(110, 96, 74))
    d.text((86, 446), '整理：现象话家　·　内容免费，随碑续录', font=F(SONG, 21), fill=SUB)

    pcard = photo('P12', 190, 250, 0.3)
    paste_shadow(img, pcard, W - 190 - 6 - 92, 84)

    q = qr_plain(URL, 170)
    qx, qy = W - q.size[0] - 84, 368
    img.paste(q, (qx, qy))

    frame(img, m=28, gap=5)
    p = os.path.join(OUT, 'og-1200x630.png')
    img.save(p, optimize=True)
    return p, (qx, qy, q.size[0], q.size[1])


def build_qr_standalone():
    card = qr_plain(URL, 480, pad=32)
    p = os.path.join(OUT, '二维码.png')
    card.save(p, optimize=True)
    return p, (0, 0, card.size[0], card.size[1])


def verify(path, expect):
    """整图识别：不裁切、不缩放，模拟真实长按识别的条件"""
    import cv2
    import numpy as np
    img = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)  # cv2.imread 不认中文路径
    if img is None:
        print(os.path.basename(path), '读图失败')
        return False
    det = cv2.QRCodeDetector()
    for scale in (1, 0.6, 0.4):
        im = img if scale == 1 else cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
        txt, _, _ = det.detectAndDecode(im)
        if txt:
            ok = txt.strip() == expect
            print(f'{os.path.basename(path):22s} 整图识别 → {txt.strip()} | 一致: {ok}')
            return ok
    print(f'{os.path.basename(path):22s} 整图识别失败')
    return False


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    built = [build_vertical(), build_square(), build_og(), build_qr_standalone()]
    for p, _ in built:
        print(p, os.path.getsize(p), 'B')
    allok = all(verify(p, URL) for p, _ in built)
    print('二维码校验：', '全部通过' if allok else '有问题')
