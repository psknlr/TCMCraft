"""Printed matter in the rooms: drawer labels, a scroll, the point chart, forms, screens. Drawn here, in type under
free licences (Noto CJK, OFL; AR PL UKai, Arphic Public License)."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

KAI = "/usr/share/fonts/truetype/arphic/ukai.ttc"
SANS = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
F = lambda p, s: ImageFont.truetype(p, s, index=2 if "Noto" in p else 0)

HERBS = ["独活", "桑寄生", "杜仲", "牛膝", "秦艽", "防风", "桂枝", "茯苓", "当归", "川芎", "白芍", "熟地黄", "党参", "炙甘草", "槲寄生", "苍术", "黄柏", "薏苡仁", "忍冬藤", "黄芪", "白术", "酸枣仁", "龙眼肉", "木香", "远志", "合欢皮", "大枣", "陈皮", "法半夏", "砂仁",
         "麦冬", "天麻", "葛根", "柴胡", "黄芩", "黄连", "栀子", "连翘", "菊花", "薄荷", "桔梗", "杏仁", "川贝母", "枸杞子", "山药", "山茱萸", "泽泻", "牡丹皮", "丹参", "红花", "桃仁", "益母草", "香附", "郁金", "延胡索", "木瓜", "威灵仙", "羌活", "细辛", "干姜", "艾叶", "厚朴", "枳壳", "山楂", "神曲", "麦芽", "鸡内金", "决明子", "何首乌", "玉竹", "百合", "石斛"]


def old_paper(w, h, base=(238, 226, 198), seed=1):
    r = np.random.default_rng(seed)
    n = np.asarray(Image.fromarray((r.random((h // 16 + 2, w // 16 + 2)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), float) / 255 - .5
    f = r.random((h, w)) - .5
    return Image.fromarray(np.clip(np.array(base) * (1 + .05 * n + .025 * f)[..., None], 0, 255).astype(np.uint8))


def centred(d, xy, s, font, fill):
    b = d.textbbox((0, 0), s, font=font)
    d.text((xy[0] - (b[0] + b[2]) / 2, xy[1] - (b[1] + b[3]) / 2), s, font=font, fill=fill)


def labels(out):
    """8 x 9 drawer labels on one sheet."""
    W, H = 256, 112
    im = Image.new("RGB", (W * 8, H * 9))
    for i, h in enumerate(HERBS):
        t = old_paper(W, H, (240, 229, 203), i + 5)
        d = ImageDraw.Draw(t)
        d.rectangle((5, 5, W - 6, H - 6), outline=(120, 34, 26), width=2)
        centred(d, (W / 2, H / 2 - 2), h, F(KAI, 92 if len(h) == 2 else 74 if len(h) == 3 else 58), (18, 13, 11))
        im.paste(t, (i % 8 * W, i // 8 * H))
    im.save(out + "/labels.png")


def scroll(out):
    w, h = 512, 1600
    im = old_paper(w, h, (243, 236, 217), 9)
    d = ImageDraw.Draw(im)
    for i, c in enumerate("大医精诚"):
        centred(d, (w / 2, 250 + i * 330), c, F(KAI, 300), (26, 22, 20))
    for i, c in enumerate("精研医道"):
        centred(d, (84, 980 + i * 62), c, F(KAI, 48), (50, 44, 40))
    d.rounded_rectangle((52, 1270, 116, 1334), 8, fill=(168, 34, 26))
    centred(d, (84, 1286), "中", F(KAI, 26), (246, 236, 220))
    centred(d, (84, 1316), "医", F(KAI, 26), (246, 236, 220))
    im.filter(ImageFilter.GaussianBlur(.6)).save(out + "/scroll.png")


def form(out):
    w, h = 848, 1200
    im = Image.new("RGB", (w, h), (250, 249, 245))
    d = ImageDraw.Draw(im)
    d.text((60, 54), "TCMCraft 社区中医诊所", font=F(BOLD, 40), fill=(22, 82, 74))
    d.text((60, 108), "Consultation record · 门诊病历", font=F(SANS, 26), fill=(70, 80, 84))
    y = 170
    for a in ("姓名 Name", "主诉 Chief complaint", "望诊 Inspection", "舌象 Tongue", "闻诊 Listening", "问诊 Inquiry", "脉象 Pulse", "辨证 Pattern", "治法 Treatment"):
        d.text((60, y), a, font=F(SANS, 24), fill=(40, 46, 50))
        for k in range(2 if "Name" not in a else 1):
            d.line((330, y + 34 + k * 44, w - 60, y + 34 + k * 44), fill=(170, 180, 184), width=2)
        y += 104 if "Name" not in a else 66
    im.save(out + "/form.png")


def screen(out):
    w, h = 1024, 640
    im = Image.new("RGB", (w, h), (246, 248, 248))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 64), fill=(18, 92, 84))
    d.text((28, 14), "TCMCraft Clinic · 诊疗记录", font=F(BOLD, 28), fill=(255, 255, 255))
    d.rectangle((0, 64, 210, h), fill=(230, 236, 235))
    for i, t in enumerate(("问诊", "望诊", "闻诊", "切诊", "辨证", "处方", "针灸", "随访")):
        if i == 3:
            d.rectangle((0, 84 + i * 62, 210, 84 + i * 62 + 54), fill=(255, 255, 255))
        d.text((40, 94 + i * 62), t, font=F(SANS, 26), fill=(28, 60, 58))
    for i in range(7):
        d.rounded_rectangle((250, 100 + i * 72, 250 + [560, 640, 480, 700, 520, 610, 430][i], 118 + i * 72), 6, fill=(196, 206, 206))
        d.rounded_rectangle((250, 128 + i * 72, 250 + [380, 300, 560, 420, 330, 500, 300][i], 142 + i * 72), 6, fill=(220, 227, 227))
    im.save(out + "/screen.png")


def bookspines(out):
    w, h = 1024, 512
    im = Image.new("RGB", (w, h), (30, 24, 20))
    d = ImageDraw.Draw(im)
    r = np.random.default_rng(4)
    x = 0
    names = ["黄帝内经", "伤寒论", "金匮要略", "针灸甲乙经", "本草纲目", "温病条辨", "脉经", "难经", "针灸大成", "医宗金鉴", "神农本草经", "千金方", "中药学", "方剂学", "针灸学", "推拿学", "中医诊断学", "经络学"]
    cols = [(122, 30, 28), (34, 60, 88), (206, 194, 160), (44, 76, 58), (92, 62, 38), (70, 70, 74), (150, 110, 48), (28, 40, 60)]
    i = 0
    while x < w:
        b = int(r.integers(40, 76))
        c = cols[int(r.integers(len(cols)))]
        d.rectangle((x, 0, x + b - 2, h), fill=c)
        lum = sum(c) > 400
        for k, ch in enumerate(names[i % len(names)]):
            centred(d, (x + b / 2, 90 + k * 46), ch, F(KAI, 34), (40, 30, 24) if lum else (232, 214, 160))
        d.rectangle((x, 30, x + b - 2, 34), fill=(210, 180, 110))
        d.rectangle((x, h - 50, x + b - 2, h - 46), fill=(210, 180, 110))
        x += b
        i += 1
    im.save(out + "/books.png")


def card(out, patches):
    """The colour card of the tongue station: 24 patches in the order and nominal sRGB of the classic chart."""
    w, h = 660, 460
    im = Image.new("RGB", (w, h), (24, 24, 25))
    d = ImageDraw.Draw(im)
    for i, p in enumerate(patches):
        x, y = 20 + i % 6 * 105, 20 + i // 6 * 105
        d.rectangle((x, y, x + 94, y + 94), fill=tuple(p))
    im.save(out + "/card.png")


# nominal sRGB of the 24 patches
PATCH = [(115, 82, 68), (194, 150, 130), (98, 122, 157), (87, 108, 67), (133, 128, 177), (103, 189, 170), (214, 126, 44), (80, 91, 166), (193, 90, 99), (94, 60, 108), (157, 188, 64), (224, 163, 46),
         (56, 61, 150), (70, 148, 73), (175, 54, 60), (231, 199, 31), (187, 86, 149), (8, 133, 161), (243, 243, 242), (200, 200, 200), (160, 160, 160), (122, 122, 121), (85, 85, 85), (52, 52, 52)]


def view(out):
    """Out of the window: a hazy tropical estate, far out of focus."""
    w, h = 1024, 768
    r = np.random.default_rng(3)
    y = np.linspace(0, 1, h)[:, None]
    sky = (1 - y)[..., None] * np.array([150, 190, 226]) + y[..., None] * np.array([226, 234, 238])
    im = Image.fromarray(np.broadcast_to(sky, (h, w, 3)).astype(np.uint8).copy())
    d = ImageDraw.Draw(im)
    for x, bw, t, c in ((40, 230, 180, (226, 220, 206)), (330, 180, 250, (212, 200, 186)), (620, 300, 150, (232, 226, 214))):
        d.rectangle((x, t, x + bw, h), fill=c)
        for fl in range(t + 16, h, 34):
            d.rectangle((x + 8, fl, x + bw - 8, fl + 14), fill=(120, 134, 142))
            d.rectangle((x, fl + 20, x + bw, fl + 24), fill=(188, 120, 92))
    for _ in range(900):
        x, yy, s = r.integers(0, w), r.integers(430, h), r.integers(16, 60)
        g = r.random()
        d.ellipse((x - s, yy - s * .7, x + s, yy + s * .7), fill=(int(48 + 60 * g), int(84 + 70 * g), int(40 + 34 * g)))
    im.filter(ImageFilter.GaussianBlur(24)).save(out + "/view.png")


def lobby_signs(out):
    """The waiting hall's signs, in the words the case pack uses for its rooms."""
    red = (139, 46, 46)
    def sign(name, w, h, zh, en, big, small, bar=False):
        im = Image.new("RGB", (w, h), (246, 243, 236))
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, w, 10), fill=red)
        d.rectangle((0, h - 10, w, h), fill=red)
        if bar:
            centred(d, (w / 2, h * .36), zh, F(BOLD, big), red)
            centred(d, (w / 2, h * .74), en, F(SANS, small), (60, 52, 48))
        else:
            d.text((h * .28, h * .5), zh, font=F(BOLD, big), fill=red, anchor="lm")
            d.text((w - h * .28, h * .5), en, font=F(SANS, small), fill=(60, 52, 48), anchor="rm")
        im.save(f"{out}/{name}.png")
    sign("sign_hall", 1600, 360, "挂号 · 候诊", "Registration · Waiting", 150, 74, True)
    sign("sign_room1", 900, 200, "诊室 1", "Room 1", 96, 66)
    sign("sign_room2", 900, 200, "诊室 2", "Room 2", 96, 66)
    sign("sign_treat", 900, 200, "治疗室", "Treatment", 96, 66)
    sign("sign_herbs", 900, 200, "中药房", "Dispensary", 96, 66)
    w, h = 720, 1200
    im = Image.new("RGB", (w, h), (236, 242, 239))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 150), fill=(22, 82, 74))
    centred(d, (w / 2, 54), "自助问诊", F(BOLD, 54), (245, 248, 246))
    centred(d, (w / 2, 112), "Self-service intake", F(SANS, 32), (205, 225, 219))
    for i, (z, e, on) in enumerate((("填写问卷", "Questionnaire", 1), ("舌象拍照", "Tongue photo", 1), ("到前台挂号", "Register at the desk", 0))):
        y = 220 + i * 128
        d.rounded_rectangle((50, y, w - 50, y + 106), 16, fill=(255, 255, 255), outline=(190, 206, 200), width=3)
        d.ellipse((76, y + 29, 124, y + 77), fill=(22, 120, 96) if on else (170, 182, 178))
        centred(d, (100, y + 53), str(i + 1), F(BOLD, 30), (255, 255, 255))
        d.text((150, y + 18), z, font=F(BOLD, 36), fill=(26, 40, 38))
        d.text((150, y + 64), e, font=F(SANS, 26), fill=(90, 104, 100))
    d.rounded_rectangle((110, 640, w - 110, 1100), 30, fill=(24, 30, 32))
    d.ellipse((220, 690, w - 220, 1050), outline=(235, 205, 130), width=7)
    centred(d, (w / 2, 870), "请对准舌头", F(SANS, 36), (235, 238, 236))
    centred(d, (w / 2, 918), "Line up the tongue", F(SANS, 26), (190, 198, 196))
    im.save(out + "/kiosk.png")


if __name__ == "__main__":
    o = sys.argv[1]
    os.makedirs(o, exist_ok=True)
    labels(o), scroll(o), form(o), screen(o), bookspines(o), card(o, PATCH), view(o), lobby_signs(o)
