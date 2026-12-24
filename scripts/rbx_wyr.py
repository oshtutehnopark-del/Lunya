"""«Что выберешь? Roblox-версия» — vertical 9:16 Short, all graphics drawn in code (blocky toy style).
usage: python3 rbx_wyr.py VO_DIR OUT.mp4 [ROUNDS.json]   (VO_DIR: l1 intro, l2..l6 questions, l7 outro + dur.json from silero_tts.make)
ROUNDS.json: [{"a": ["LABEL", "kind", {params}], "b": [...]}, ...] x5; kinds in KINDS (add new drawing functions there)."""
import sys, json, math, wave, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

VO, OUT = sys.argv[1], sys.argv[2]
W, H, FPS, SR = 1080, 1920, 30, 44100
BL = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
F = lambda s: ImageFont.truetype(BL, s)
DUR = {int(k): v for k, v in json.load(open(f"{VO}/dur.json")).items()}

# ---------------- blocky drawing kit ----------------
def shade(c, k): return tuple(max(0, min(255, int(v * k))) for v in c[:3]) + ((c[3],) if len(c) > 3 else ())
def cube(d, x, y, w, h, col, depth=18):
    d.polygon([(x, y), (x + depth, y - depth), (x + w + depth, y - depth), (x + w, y)], fill=shade(col, 1.18))
    d.polygon([(x + w, y), (x + w + depth, y - depth), (x + w + depth, y + h - depth), (x + w, y + h)], fill=shade(col, 0.72))
    d.rectangle((x, y, x + w, y + h), fill=col)
def canvas(): im = Image.new("RGBA", (520, 520), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def character(skin=(255, 205, 150), shirt=(229, 57, 53), pants=(40, 60, 120), extra=None):
    im, d = canvas(); cx = 230
    if extra == "wings":
        for s in (-1, 1):
            pts = [(cx + 40 + s * 60, 200), (cx + 40 + s * 230, 120), (cx + 40 + s * 250, 210), (cx + 40 + s * 200, 300), (cx + 40 + s * 70, 300)]
            d.polygon(pts, fill=(255, 255, 255, 255), outline=(200, 210, 230), width=6)
    cube(d, cx - 40, 340, 50, 120, pants); cube(d, cx + 10, 340, 50, 120, shade(pants, 0.9))           # legs
    cube(d, cx - 95, 190, 50, 140, skin if extra != "ghost" else shirt); cube(d, cx + 65, 190, 50, 140, skin if extra != "ghost" else shirt)
    cube(d, cx - 45, 180, 110, 160, shirt)                                                           # torso
    cube(d, cx - 30, 70, 90, 95, skin, 16)                                                           # head
    d.rectangle((cx - 8, 102, cx + 6, 124), fill=(30, 30, 40)); d.rectangle((cx + 26, 102, cx + 40, 124), fill=(30, 30, 40))
    d.arc((cx - 6, 118, cx + 40, 146), 20, 160, fill=(30, 30, 40), width=6)
    if extra == "ghost":
        a = np.asarray(im).copy(); a[..., 3] = (a[..., 3] * 0.45).astype(np.uint8); im = Image.fromarray(a); d = ImageDraw.Draw(im)
        for sx, sy in [(90, 120), (380, 200), (120, 380), (360, 420), (300, 60)]: star(d, sx, sy, 22, (255, 255, 255, 230))
    if extra == "speed":
        for i, yy in enumerate((150, 220, 290, 360, 430)): d.rounded_rectangle((10 + i * 8, yy, 120 + i * 8, yy + 14), 7, fill=(255, 255, 255, 220))
    if extra == "jump":
        for k in range(5): d.line([(cx - 30 + (k % 2) * 80, 465 + k * 10), (cx + 50 - (k % 2) * 80, 475 + k * 10)], fill=(120, 120, 130), width=10)
        d.polygon([(420, 60), (470, 140), (440, 140), (440, 250), (400, 250), (400, 140), (370, 140)], fill=(255, 214, 0))
    return im
def star(d, cx, cy, r, col):
    pts = [(cx + (r if i % 2 == 0 else r * 0.45) * math.cos(-math.pi / 2 + i * math.pi / 5), cy + (r if i % 2 == 0 else r * 0.45) * math.sin(-math.pi / 2 + i * math.pi / 5)) for i in range(10)]
    d.polygon(pts, fill=col)
def coins():
    im, d = canvas(); random.seed(2)
    rows = [(9, 430), (8, 385), (7, 340), (6, 295), (5, 250), (4, 205), (3, 160), (2, 115)]
    for n, y in rows:
        x0 = 260 - n * 28
        for i in range(n):
            x = x0 + i * 56 + random.randint(-6, 6)
            d.ellipse((x - 30, y - 18 + 8, x + 30, y + 18 + 8), fill=(170, 110, 0)); d.ellipse((x - 30, y - 18, x + 30, y + 18), fill=(255, 196, 0))
            d.ellipse((x - 18, y - 9, x + 18, y + 9), outline=(220, 150, 0), width=4)
    for sx, sy in [(120, 140), (400, 120), (440, 300), (80, 330)]: star(d, sx, sy, 26, (255, 255, 230, 255))
    return im
def egg():
    im = Image.new("RGBA", (520, 520), (0, 0, 0, 0)); g = Image.new("RGBA", (520, 520), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    gd.ellipse((70, 40, 450, 500), fill=(190, 120, 255, 150)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(40)))
    d = ImageDraw.Draw(im); d.ellipse((130, 80, 390, 470), fill=(155, 90, 230)); d.ellipse((150, 100, 370, 455), fill=(185, 125, 255))
    for (x, y, c) in [(200, 200, (255, 214, 0)), (310, 160, (80, 220, 200)), (260, 320, (255, 120, 170)), (330, 300, (255, 214, 0)), (195, 380, (80, 220, 200))]:
        d.ellipse((x - 26, y - 22, x + 26, y + 22), fill=c)
    d.ellipse((175, 130, 225, 190), fill=(255, 255, 255, 120))
    for sx, sy in [(90, 120), (440, 160), (430, 420), (80, 400)]: star(d, sx, sy, 24, (255, 255, 255, 240))
    return im
def castle():
    im, d = canvas(); stone = (176, 180, 196)
    cube(d, 110, 230, 290, 230, stone, 22)
    for x in (70, 360): cube(d, x, 150, 90, 310, shade(stone, 1.05), 20)
    for x in (70, 360):
        for k in range(3): d.rectangle((x + k * 34, 128, x + k * 34 + 20, 150), fill=stone)
        d.line([(x + 45, 128), (x + 45, 50)], fill=(90, 70, 50), width=8); d.polygon([(x + 49, 52), (x + 120, 72), (x + 49, 92)], fill=(229, 57, 53))
    for k in range(6): d.rectangle((110 + k * 50, 206, 110 + k * 50 + 30, 230), fill=stone)
    d.rounded_rectangle((215, 330, 295, 460), 38, fill=(110, 75, 45)); d.rectangle((160, 280, 200, 320), fill=(60, 80, 140)); d.rectangle((310, 280, 350, 320), fill=(60, 80, 140))
    return im
def car():
    im, d = canvas(); red = (229, 57, 53)
    cube(d, 40, 250, 420, 110, red, 24); cube(d, 150, 170, 210, 85, shade(red, 0.95), 20)
    d.rectangle((170, 185, 250, 245), fill=(150, 210, 255)); d.rectangle((265, 185, 345, 245), fill=(150, 210, 255))
    for x in (130, 380):
        d.ellipse((x - 62, 300, x + 62, 424), fill=(35, 35, 40)); d.ellipse((x - 30, 332, x + 30, 392), fill=(200, 200, 210))
    d.rectangle((40, 280, 70, 300), fill=(255, 230, 120)); d.rectangle((40, 330, 460, 345), fill=(255, 255, 255))
    return im
def summer():
    im, d = canvas()
    d.ellipse((60, 330, 470, 520), fill=(80, 190, 250)); d.ellipse((140, 360, 400, 470), fill=(250, 220, 140))
    for k in range(12):
        a = k * math.pi / 6; d.line([(260 + 120 * math.cos(a), 170 + 120 * math.sin(a)), (260 + 175 * math.cos(a), 170 + 175 * math.sin(a))], fill=(255, 200, 0), width=18)
    d.ellipse((165, 75, 355, 265), fill=(255, 214, 0)); d.arc((215, 150, 305, 215), 20, 160, fill=(200, 120, 0), width=8)
    d.ellipse((215, 135, 235, 155), fill=(200, 120, 0)); d.ellipse((285, 135, 305, 155), fill=(200, 120, 0))
    return im
def winter():
    im, d = canvas(); wht = (245, 250, 255)
    d.ellipse((100, 380, 460, 520), fill=wht)
    for r, y in ((95, 380), (72, 260), (52, 165)): d.ellipse((260 - r, y - r, 260 + r, y + r), fill=wht, outline=(190, 210, 235), width=5)
    d.polygon([(260, 160), (310, 172), (260, 182)], fill=(255, 140, 0)); d.ellipse((235, 140, 247, 152), fill=(30, 30, 40)); d.ellipse((273, 140, 285, 152), fill=(30, 30, 40))
    d.rectangle((205, 90, 315, 112), fill=(229, 57, 53)); d.rectangle((225, 40, 295, 95), fill=(229, 57, 53))
    for sx, sy in [(70, 90), (450, 80), (420, 250), (90, 260)]:
        for k in range(3): a = k * math.pi / 3; d.line([(sx - 26 * math.cos(a), sy - 26 * math.sin(a)), (sx + 26 * math.cos(a), sy + 26 * math.sin(a))], fill=(200, 230, 255), width=7)
    return im

def house():
    im, d = canvas(); cube(d, 90, 230, 330, 230, (255, 205, 120), 24)
    d.polygon([(70, 235), (255, 70), (440, 235)], fill=(229, 57, 53)); d.polygon([(440, 235), (255, 70), (290, 50), (465, 212)], fill=(180, 40, 40))
    d.rectangle((215, 340, 295, 460), fill=(120, 80, 50)); d.rectangle((120, 280, 190, 340), fill=(150, 210, 255)); d.rectangle((320, 280, 390, 340), fill=(150, 210, 255))
    d.rectangle((340, 110, 380, 180), fill=(150, 150, 160)); return im
def rocket():
    im, d = canvas()
    d.polygon([(260, 30), (330, 130), (330, 380), (190, 380), (190, 130)], fill=(235, 235, 245)); d.polygon([(260, 30), (330, 130), (190, 130)], fill=(229, 57, 53))
    d.ellipse((222, 170, 298, 246), fill=(80, 160, 255), outline=(60, 60, 80), width=8)
    d.polygon([(190, 300), (120, 400), (190, 380)], fill=(229, 57, 53)); d.polygon([(330, 300), (400, 400), (330, 380)], fill=(229, 57, 53))
    d.polygon([(200, 380), (320, 380), (290, 470), (260, 510), (230, 470)], fill=(255, 160, 0)); d.polygon([(225, 380), (295, 380), (275, 440), (260, 470), (245, 440)], fill=(255, 230, 80))
    return im
def dog():
    im, d = canvas(); fur = (210, 150, 90)
    cube(d, 120, 260, 260, 120, fur, 22)
    for x in (130, 190, 290, 345): cube(d, x, 370, 40, 90, shade(fur, 0.9), 12)
    cube(d, 300, 140, 150, 130, fur, 20); cube(d, 300, 110, 40, 50, shade(fur, 0.7), 10); cube(d, 410, 110, 40, 50, shade(fur, 0.7), 10)
    d.rectangle((330, 180, 350, 200), fill=(30, 30, 40)); d.rectangle((400, 180, 420, 200), fill=(30, 30, 40)); d.rectangle((360, 215, 395, 235), fill=(40, 30, 30))
    d.rectangle((80, 230, 125, 255), fill=fur); return im
def cake():
    im, d = canvas()
    cube(d, 80, 320, 360, 130, (255, 190, 210), 24); cube(d, 130, 210, 260, 110, (255, 220, 235), 22); cube(d, 180, 120, 160, 90, (255, 240, 245), 18)
    for x in (100, 170, 240, 310, 380): d.ellipse((x, 300, x + 40, 340), fill=(255, 255, 255))
    for x in (215, 255, 295): d.rectangle((x, 60, x + 14, 120), fill=(100, 180, 255)); d.ellipse((x - 4, 40, x + 18, 66), fill=(255, 200, 0))
    for (x, y) in [(150, 380), (250, 400), (350, 370), (200, 260), (320, 250)]: d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(229, 57, 53))
    return im
def forest_night():
    im, d = canvas(); d.rounded_rectangle((20, 20, 500, 500), 40, fill=(25, 30, 70))
    for sx, sy in [(80, 80), (170, 60), (420, 90), (320, 50), (460, 200)]: star(d, sx, sy, 12, (255, 255, 230, 255))
    d.ellipse((330, 70, 430, 170), fill=(255, 245, 200)); d.ellipse((360, 60, 450, 150), fill=(25, 30, 70))
    for x, h in [(60, 260), (170, 300), (300, 240), (400, 280)]: d.polygon([(x, 480), (x + 50, 480 - h), (x + 100, 480)], fill=(30, 110, 60)); d.rectangle((x + 42, 470, x + 58, 500), fill=(90, 60, 40))
    d.ellipse((215, 400, 305, 470), fill=(255, 140, 0)); d.ellipse((235, 415, 285, 465), fill=(255, 220, 80)); return im
def icecream():
    im, d = canvas(); d.polygon([(170, 250), (350, 250), (260, 500)], fill=(230, 170, 90))
    for k in range(5): d.line([(180 + k * 35, 250), (260, 500)], fill=(200, 140, 70), width=5)
    for (x, y, c) in [(210, 210, (255, 190, 210)), (310, 210, (160, 110, 70)), (260, 130, (240, 240, 250))]: d.ellipse((x - 85, y - 75, x + 85, y + 75), fill=c)
    d.ellipse((240, 40, 280, 80), fill=(229, 57, 53)); return im
def chocolate():
    im, d = canvas(); cube(d, 110, 90, 280, 380, (110, 65, 35), 26)
    for r in range(4):
        for c in range(2): d.rounded_rectangle((130 + c * 130, 110 + r * 90, 240 + c * 130, 185 + r * 90), 10, fill=(135, 85, 50))
    d.polygon([(110, 300), (390, 250), (390, 470), (110, 470)], fill=(229, 57, 53)); d.polygon([(110, 300), (390, 250), (390, 275), (110, 325)], fill=(255, 214, 0)); return im

def cat():
    im, d = canvas(); fur = (150, 150, 160)
    cube(d, 110, 280, 250, 110, fur, 22)
    for x in (120, 180, 270, 320): cube(d, x, 380, 36, 80, shade(fur, 0.9), 12)
    cube(d, 290, 150, 160, 140, fur, 20)
    d.polygon([(295, 150), (320, 90), (350, 150)], fill=shade(fur, 0.8)); d.polygon([(390, 150), (420, 90), (445, 150)], fill=shade(fur, 0.8))
    d.rectangle((320, 195, 345, 225), fill=(90, 200, 90)); d.rectangle((395, 195, 420, 225), fill=(90, 200, 90))
    d.polygon([(360, 240), (382, 240), (371, 252)], fill=(255, 140, 170))
    d.rectangle((60, 200, 85, 300), fill=fur); d.rectangle((60, 200, 120, 222), fill=fur); return im
def dragon():
    im, d = canvas(); g = (60, 190, 90)
    d.polygon([(200, 230), (90, 90), (150, 240)], fill=(120, 220, 140)); d.polygon([(280, 230), (390, 90), (330, 240)], fill=(120, 220, 140))
    cube(d, 150, 240, 200, 150, g, 22)
    for x in (160, 300): cube(d, x, 380, 44, 80, shade(g, 0.85), 12)
    d.polygon([(150, 360), (40, 430), (60, 460), (160, 400)], fill=g)
    cube(d, 300, 110, 150, 120, g, 20)
    for x in (310, 350, 390): d.polygon([(x, 110), (x + 18, 75), (x + 36, 110)], fill=(255, 214, 0))
    d.rectangle((330, 140, 352, 165), fill=(30, 30, 40)); d.rectangle((400, 140, 422, 165), fill=(30, 30, 40))
    d.polygon([(470, 190), (515, 170), (505, 200), (515, 230)], fill=(255, 140, 0)); return im
def pizza():
    im, d = canvas()
    d.pieslice((40, 40, 480, 480), 0, 360, fill=(230, 170, 80)); d.ellipse((70, 70, 450, 450), fill=(255, 210, 90))
    for (x, y) in [(170, 160), (320, 150), (250, 260), (150, 330), (340, 330), (250, 380)]: d.ellipse((x - 34, y - 34, x + 34, y + 34), fill=(210, 50, 50))
    for k in range(4):
        a = k * math.pi / 4; d.line([(260 - 210 * math.cos(a), 260 - 210 * math.sin(a)), (260 + 210 * math.cos(a), 260 + 210 * math.sin(a))], fill=(200, 140, 60), width=6)
    return im
def island():
    im, d = canvas(); d.rounded_rectangle((20, 20, 500, 500), 40, fill=(120, 200, 255))
    d.rectangle((20, 330, 500, 500), fill=(30, 130, 220)); d.ellipse((90, 290, 430, 400), fill=(245, 215, 140))
    d.rectangle((245, 140, 270, 330), fill=(140, 90, 50))
    for dx, dy in [(-110, 30), (110, 30), (-80, -20), (80, -20)]: d.polygon([(258, 140), (258 + dx, 140 + dy), (258 + dx * 0.6, 140 + dy + 30)], fill=(40, 160, 70))
    d.ellipse((400, 50, 470, 120), fill=(255, 220, 0)); return im
def robot():
    im, d = canvas(); m = (170, 180, 200)
    cube(d, 180, 360, 50, 100, shade(m, 0.8)); cube(d, 270, 360, 50, 100, shade(m, 0.8))
    cube(d, 150, 200, 200, 160, m, 22); cube(d, 100, 210, 45, 130, shade(m, 0.9), 12); cube(d, 355, 210, 45, 130, shade(m, 0.9), 12)
    cube(d, 180, 80, 140, 110, m, 18); d.line([(250, 80), (250, 40)], fill=(90, 90, 100), width=8); d.ellipse((238, 26, 262, 50), fill=(229, 57, 53))
    d.rectangle((205, 115, 235, 145), fill=(80, 220, 255)); d.rectangle((265, 115, 295, 145), fill=(80, 220, 255))
    d.rectangle((200, 240, 300, 300), fill=(60, 70, 90))
    for i, c in enumerate([(229, 57, 53), (255, 214, 0), (60, 190, 90)]): d.ellipse((212 + i * 30, 258, 236 + i * 30, 282), fill=c)
    return im
def wand():
    im, d = canvas(); d.line([(110, 430), (330, 190)], fill=(80, 50, 40), width=30); d.line([(110, 430), (160, 375)], fill=(255, 214, 0), width=32)
    star(d, 360, 160, 80, (255, 214, 0, 255))
    for sx, sy, r in [(450, 80, 22), (440, 270, 18), (260, 90, 16), (470, 180, 12)]: star(d, sx, sy, r, (255, 255, 255, 240))
    return im
def balloon():
    im, d = canvas(); cols = [(229, 57, 53), (255, 214, 0), (60, 140, 255)]
    d.ellipse((110, 30, 410, 330), fill=cols[0])
    d.chord((110, 30, 410, 330), 250, 290, fill=cols[1]); d.pieslice((170, 30, 350, 330), 0, 360, fill=cols[1]); d.pieslice((215, 30, 305, 330), 0, 360, fill=cols[2])
    for x in (190, 330): d.line([(x, 300), (x + (230 - x) * 0.6 + 20, 400)], fill=(90, 70, 50), width=6)
    cube(d, 200, 400, 120, 80, (160, 110, 60), 16); return im
def submarine():
    im, d = canvas(); d.rounded_rectangle((20, 20, 500, 500), 40, fill=(20, 90, 170))
    y = (255, 200, 0); d.rounded_rectangle((60, 220, 440, 360), 70, fill=y); cube(d, 220, 150, 110, 75, shade(y, 0.9), 14)
    d.rectangle((300, 90, 314, 150), fill=(120, 120, 130)); d.rectangle((300, 90, 350, 104), fill=(120, 120, 130))
    for x in (140, 240, 340): d.ellipse((x, 260, x + 56, 316), fill=(150, 220, 255), outline=(90, 90, 100), width=8)
    d.polygon([(440, 260), (490, 220), (490, 360), (440, 320)], fill=shade(y, 0.8))
    for bx, by in [(90, 170), (120, 120), (70, 90)]: d.ellipse((bx, by, bx + 26, by + 26), outline=(200, 230, 255), width=5)
    return im
def snowman():
    im, d = canvas(); w = (245, 248, 255)
    cube(d, 140, 300, 230, 170, w, 22); cube(d, 170, 170, 170, 130, w, 20); cube(d, 195, 60, 120, 110, w, 18)
    d.rectangle((225, 95, 243, 113), fill=(30, 30, 40)); d.rectangle((272, 95, 290, 113), fill=(30, 30, 40))
    d.polygon([(255, 120), (330, 135), (255, 145)], fill=(255, 140, 0))
    d.rectangle((170, 165, 340, 190), fill=(229, 57, 53)); d.rectangle((300, 165, 330, 260), fill=(229, 57, 53))
    for y in (200, 240, 330, 380): d.rectangle((245, y, 265, y + 20), fill=(30, 30, 40))
    cube(d, 200, 30, 110, 35, (40, 40, 50), 10); return im
def sled():
    im, d = canvas(); d.rounded_rectangle((20, 20, 500, 500), 40, fill=(200, 230, 255))
    d.polygon([(20, 380), (500, 260), (500, 500), (20, 500)], fill=(255, 255, 255))
    cube(d, 140, 290, 260, 50, (200, 60, 50), 18)
    for x in (170, 350): d.rectangle((x, 340, x + 16, 380), fill=(120, 120, 130))
    d.line([(120, 385), (420, 385)], fill=(120, 120, 130), width=12); d.arc((90, 340, 150, 400), 90, 270, fill=(120, 120, 130), width=12)
    for sx, sy in [(80, 80), (200, 140), (380, 70), (450, 170), (300, 200)]: d.ellipse((sx, sy, sx + 16, sy + 16), fill=(255, 255, 255))
    return im
def gift():
    im, d = canvas(); cube(d, 110, 200, 300, 260, (229, 57, 53), 26)
    d.rectangle((240, 200, 280, 460), fill=(255, 214, 0)); d.rectangle((110, 310, 410, 350), fill=(255, 214, 0))
    d.ellipse((180, 120, 260, 200), outline=(255, 214, 0), width=22); d.ellipse((260, 120, 340, 200), outline=(255, 214, 0), width=22); return im
def gifts():
    im, d = canvas()
    for x, y, w, h, c in [(40, 330, 150, 130, (60, 140, 255)), (200, 290, 140, 170, (60, 190, 90)), (350, 340, 130, 120, (255, 140, 0)), (110, 190, 120, 110, (170, 80, 220)), (280, 170, 120, 110, (229, 57, 53))]:
        cube(d, x, y, w, h, c, 14); d.rectangle((x + w // 2 - 10, y, x + w // 2 + 10, y + h), fill=(255, 230, 120)); d.rectangle((x, y + h // 2 - 10, x + w, y + h // 2 + 10), fill=(255, 230, 120))
    return im
def xmas_tree():
    im, d = canvas(); g = (30, 150, 70)
    for i, (w, y) in enumerate([(420, 330), (330, 230), (230, 140)]): d.polygon([(260 - w // 2, y + 110), (260, y - 20), (260 + w // 2, y + 110)], fill=shade(g, 1 - i * 0.08))
    d.rectangle((230, 440, 290, 500), fill=(120, 80, 50)); star(d, 260, 110, 50, (255, 214, 0, 255))
    for (x, y, c) in [(180, 400, (229, 57, 53)), (320, 390, (60, 140, 255)), (250, 330, (255, 214, 0)), (200, 290, (60, 140, 255)), (310, 270, (229, 57, 53)), (260, 210, (255, 140, 0))]: d.ellipse((x - 18, y - 18, x + 18, y + 18), fill=c)
    return im
def fireworks():
    im, d = canvas(); d.rounded_rectangle((20, 20, 500, 500), 40, fill=(20, 25, 70))
    for cx, cy, r, c in [(170, 170, 110, (255, 80, 120)), (360, 240, 100, (255, 214, 0)), (220, 370, 80, (80, 220, 255))]:
        for k in range(12):
            a = k * math.pi / 6; d.line([(cx + 20 * math.cos(a), cy + 20 * math.sin(a)), (cx + r * math.cos(a), cy + r * math.sin(a))], fill=c, width=8)
            d.ellipse((cx + r * math.cos(a) - 8, cy + r * math.sin(a) - 8, cx + r * math.cos(a) + 8, cy + r * math.sin(a) + 8), fill=(255, 255, 255))
    return im
def cocoa():
    im, d = canvas(); cube(d, 130, 200, 230, 260, (60, 140, 255), 22)
    d.arc((330, 250, 450, 390), 270, 90, fill=(60, 140, 255), width=30); d.ellipse((140, 185, 360, 230), fill=(110, 60, 30))
    for x, y in [(180, 180), (240, 170), (300, 182)]: cube(d, x, y, 40, 32, (255, 255, 255), 8)
    for x in (190, 250, 310): d.arc((x - 30, 40, x + 30, 160), 200, 340, fill=(230, 230, 240), width=10)
    return im
def tangerines():
    im, d = canvas(); o = (255, 150, 20)
    for x, y, r in [(150, 310, 110), (330, 320, 100), (240, 190, 95)]:
        d.ellipse((x - r, y - r, x + r, y + r), fill=o); d.ellipse((x - r * 0.5, y - r * 0.7, x - r * 0.1, y - r * 0.3), fill=(255, 200, 110))
        d.polygon([(x, y - r + 5), (x + 50, y - r - 25), (x + 15, y - r + 15)], fill=(60, 170, 70))
    return im
def penguin():
    im, d = canvas(); k = (40, 45, 60)
    cube(d, 150, 160, 220, 280, k, 22); d.rectangle((185, 220, 335, 430), fill=(250, 250, 255))
    d.rectangle((205, 230, 225, 252), fill=(30, 30, 40)); d.rectangle((295, 230, 315, 252), fill=(30, 30, 40))
    d.polygon([(240, 265), (280, 265), (260, 295)], fill=(255, 160, 0))
    cube(d, 100, 250, 45, 140, k, 10); cube(d, 375, 250, 45, 140, k, 10)
    for x in (180, 280): cube(d, x, 440, 70, 25, (255, 160, 0), 8)
    d.rectangle((150, 320, 370, 345), fill=(229, 57, 53)); return im
def skates():
    im, d = canvas()
    for ox, c in ((60, (60, 140, 255)), (270, (170, 80, 220))):
        cube(d, ox, 140, 90, 200, c, 16); cube(d, ox, 270, 170, 80, c, 16)
        for y in (170, 205, 240): d.line([(ox + 10, y), (ox + 80, y)], fill=(255, 255, 255), width=6)
        d.rectangle((ox + 10, 360, ox + 175, 375), fill=(180, 190, 200)); d.rectangle((ox + 30, 350, ox + 45, 365), fill=(150, 150, 160)); d.rectangle((ox + 135, 350, ox + 150, 365), fill=(150, 150, 160))
    return im
KINDS = {"coins": coins, "egg": egg, "castle": castle, "car": car, "summer": summer, "winter": winter, "character": character, "house": house, "rocket": rocket, "dog": dog, "cake": cake, "forest_night": forest_night, "icecream": icecream, "chocolate": chocolate, "cat": cat, "dragon": dragon, "pizza": pizza, "island": island, "robot": robot, "wand": wand, "balloon": balloon, "submarine": submarine, "snowman": snowman, "sled": sled, "gift": gift, "gifts": gifts, "xmas_tree": xmas_tree, "fireworks": fireworks, "cocoa": cocoa, "tangerines": tangerines, "penguin": penguin, "skates": skates}
def build(spec):  # spec: [LABEL, kind, {params}]  (shirt/skin/pants as [r,g,b])
    lab, kind, prm = spec[0], spec[1], (spec[2] if len(spec) > 2 else {})
    prm = {k: tuple(v) if isinstance(v, list) else v for k, v in prm.items()}
    return (lab, KINDS[kind](**prm))
if len(sys.argv) > 3:   # rounds config: [{"a": spec, "b": spec}, ...] x5; voice l2..l6 are the questions
    ROUNDS = [(i + 2, build(r["a"]), build(r["b"])) for i, r in enumerate(json.load(open(sys.argv[3])))]
else:
    ROUNDS = [  # (voice idx, (label A, img A), (label B, img B))
        (2, ("МИЛЛИОН РОБУКСОВ", coins()), ("РЕДКОЕ ЯЙЦО", egg())),
        (3, ("ЛЕТАТЬ", character(shirt=(30, 136, 229), extra="wings")), ("НЕВИДИМКА", character(shirt=(142, 36, 170), extra="ghost"))),
        (4, ("СВОЙ ЗАМОК", castle()), ("ГОНОЧНАЯ МАШИНА", car())),
        (5, ("ВЕЧНОЕ ЛЕТО", summer()), ("ВЕЧНАЯ ЗИМА", winter())),
        (6, ("СУПЕРСКОРОСТЬ", character(shirt=(245, 124, 0), extra="speed")), ("СУПЕРПРЫЖОК", character(shirt=(67, 160, 71), extra="jump"))),
    ]
# ---------------- timeline ----------------
INTRO = DUR[1] + 0.5; TIMER = 2.4; REVEAL = 0.35
segs = [("intro", 0, INTRO)]; t = INTRO
for k, r in enumerate(ROUNDS):
    L = DUR[r[0]] + 0.25 + TIMER + REVEAL; segs.append(("round", k, t, L)); t += L
OUTRO_T = t; TOTAL = t + DUR[7] + 0.6; NF = int(TOTAL * FPS)
print("total", round(TOTAL, 1))

# ---------------- audio ----------------
def load(i):
    with wave.open(f"{VO}/l{i}.wav") as w: return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
def tone(f, dur, decay=4.0, harm=(1, .5, .25)):
    tt = np.arange(int(dur * SR)) / SR; return sum(a * np.sin(2 * np.pi * f * (i + 1) * tt) * np.exp(-tt * decay * (1 + i * .8)) for i, a in enumerate(harm))
def mid(m): return 440 * 2 ** ((m - 69) / 12)
def add(buf, x, t0, g=1.0):
    i = int(t0 * SR); e = min(len(buf), i + len(x))
    if e > i: buf[i:e] += x[:e - i] * g
n = int((TOTAL + .5) * SR); vo = np.zeros(n); mus = np.zeros(n); fx = np.zeros(n)
add(vo, load(1) / np.abs(load(1)).max() * .9, 0.25)
for s in segs[1:]:
    _, k, t0, L = s; x = load(ROUNDS[k][0]); add(vo, x / np.abs(x).max() * .9, t0 + 0.15)
    ts = t0 + 0.15 + DUR[ROUNDS[k][0]] + 0.1
    for j in range(3): add(fx, tone(mid(88), .09, 35, (1,)), ts + j * 0.8, .3)
    for q, m in enumerate([76, 81, 88]): add(fx, tone(mid(m), .5, 6), ts + TIMER + q * .05, .2)
    add(fx, np.random.default_rng(k).standard_normal(int(.25 * SR)) * np.exp(-np.arange(int(.25 * SR)) / SR * 18), t0, .06)
x = load(7); add(vo, x / np.abs(x).max() * .9, OUTRO_T + 0.2)
beat = 60 / 150; prog = [[57, 60, 64], [53, 57, 60], [55, 59, 62], [52, 55, 59]]; tt0, k = 0.0, 0
while tt0 < TOTAL:
    ch = prog[(k // 8) % 4]; add(mus, tone(mid(ch[k % 3] + 12), .3, 9), tt0, .2)
    if k % 2 == 0: add(mus, tone(mid(ch[0] - 24), .5, 6, (1, .3)), tt0, .45)
    if k % 4 == 2: add(mus, np.random.default_rng(k).standard_normal(int(.06 * SR)) * np.exp(-np.arange(int(.06 * SR)) / SR * 60), tt0, .12)
    tt0 += beat / 2; k += 1
ti = np.arange(n) / SR; mus *= np.clip(ti / .5, 0, 1) * np.clip((TOTAL - ti) / 1.2, 0, 1)
c_ = np.concatenate([[0], np.cumsum(np.abs(vo))]); ii = np.arange(n)
venv = (c_[np.minimum(ii + 2205, n)] - c_[np.maximum(ii - 2205, 0)]) / 4410
mus = mus / np.abs(mus).max() * .28 * (1 - .5 * np.clip(venv / .05, 0, 1))
mix = np.tanh((vo + mus + fx) * 1.05) * .9
AUD = OUT.replace(".mp4", ".wav")
with wave.open(AUD, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.stack([mix, mix], 1) * 32767).astype(np.int16).tobytes())

# ---------------- graphics ----------------
def clamp(x): return max(0., min(1., x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x): x = clamp(x); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def paste(fr, img, cx, cy, sc=1., a=1., rot=0.):
    if sc <= .02 or a <= .01: return
    if abs(sc - 1) > .005: img = img.resize((max(1, int(img.width * sc)), max(1, int(img.height * sc))), Image.BILINEAR)
    if rot: img = img.rotate(rot, Image.BICUBIC, expand=True)
    if a < 1: al = img.split()[3].point(lambda v: int(v * a)); img = img.copy(); img.putalpha(al)
    fr.alpha_composite(img, (int(cx - img.width / 2), int(cy - img.height / 2)))
def text(txt, size, fill=(255, 255, 255), stroke=10, sfill=(20, 20, 40)):
    d = ImageDraw.Draw(Image.new("L", (1, 1))); b = d.textbbox((0, 0), txt, font=F(size), stroke_width=stroke)
    im = Image.new("RGBA", (b[2] - b[0] + 20, b[3] - b[1] + 20), (0, 0, 0, 0)); ImageDraw.Draw(im).text((10 - b[0], 10 - b[1]), txt, font=F(size), fill=fill, stroke_width=stroke, stroke_fill=sfill); return im
def fit(txt, maxw, size=96, **kw):
    while True:
        im = text(txt, size, **kw)
        if im.width <= maxw or size < 40: return im
        size -= 6
def grad(c1, c2, h):
    a = np.linspace(0, 1, h)[:, None, None]; g = (np.array(c1) * (1 - a) + np.array(c2) * a).astype(np.uint8)
    return Image.fromarray(np.repeat(g, W, 1), "RGB").convert("RGBA")
TOP = grad((255, 92, 80), (200, 30, 60), 960); BOT = grad((40, 120, 255), (20, 60, 190), 960)
TITLE = fit("ЧТО ВЫБЕРЕШЬ?", 1000, 110, sfill=(60, 20, 80)); SUB = fit("ROBLOX-ВЕРСИЯ", 900, 80, fill=(255, 214, 0), sfill=(60, 20, 80))
OR = Image.new("RGBA", (220, 220), (0, 0, 0, 0)); od = ImageDraw.Draw(OR); od.ellipse((6, 6, 214, 214), fill=(255, 214, 0), outline=(255, 255, 255), width=10)
OR.alpha_composite(text("ИЛИ", 64, (60, 30, 0), 0), (32, 72))
LAB = [(fit(a[0], 980, 92), fit(b[0], 980, 92)) for _, a, b in ROUNDS]
NUM = [text(f"{k + 1}/{len(ROUNDS)}", 60, (255, 255, 255), 8) for k in range(5)]
DIG = {d: text(str(d), 120, (60, 30, 0), 0) for d in (1, 2, 3)}
OUTRO = [fit("ПОДПИШИСЬ!", 1000, 140, fill=(255, 214, 0), sfill=(60, 20, 80)), fit("Завтра новые вопросы", 980, 70)]
random.seed(5); CONF = [(random.uniform(0, W), random.uniform(-900, 0), random.choice([(255, 214, 0), (255, 255, 255), (80, 220, 200), (255, 120, 170)]), random.uniform(500, 900), random.uniform(0, 6.28)) for _ in range(160)]

def frame(t):
    fr = Image.new("RGBA", (W, H)); fr.paste(TOP, (0, 0)); fr.paste(BOT, (0, 960)); d = ImageDraw.Draw(fr)
    st = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    for k in range(7):  # moving soft diagonal stripes
        x = (k * 260 + t * 120) % (W + 520) - 260; sd.polygon([(x, 0), (x + 70, 0), (x - 300, 960), (x - 370, 960)], fill=(255, 255, 255, 28))
        sd.polygon([(x, 960), (x + 70, 960), (x - 300, 1920), (x - 370, 1920)], fill=(255, 255, 255, 28))
    fr.alpha_composite(st); d = ImageDraw.Draw(fr)
    if t < INTRO:
        p = t / INTRO; paste(fr, TITLE, W / 2, 760, back(t / .5) * (1 + .03 * math.sin(t * 8)), 1, -3)
        paste(fr, SUB, W / 2, 920, back((t - .3) / .5), 1, 2)
        paste(fr, ROUNDS[0][1][1], 290, 1380, back((t - .6) / .5) * .8, 1, -6); paste(fr, ROUNDS[0][2][1], 790, 1380, back((t - .8) / .5) * .8, 1, 6)
        paste(fr, OR, W / 2, 1380, back((t - 1.0) / .5) * .7)
    elif t < OUTRO_T:
        s = [s for s in segs[1:] if s[2] <= t < s[2] + s[3]][0]; _, k, t0, L = s; lt = t - t0; r = ROUNDS[k]
        ts = 0.15 + DUR[r[0]] + 0.1
        for half, (lab, img), cy in ((0, r[1], 470), (1, r[2], 1450)):
            dly = .1 + half * .25; bob = 12 * math.sin(t * 4 + half * 2)
            paste(fr, img, W / 2, cy + bob, back((lt - dly) / .45) * 1.15, 1, 3 * math.sin(t * 3 + half))
            paste(fr, LAB[k][half], W / 2, cy + (-330 if half == 0 else 330), back((lt - dly - .15) / .4))
        paste(fr, NUM[k], 110, 70, 1)
        if lt < ts: paste(fr, OR, W / 2, 960, back((lt - .3) / .4) * (1 + .05 * math.sin(t * 10)))
        elif lt < ts + TIMER:
            q = (lt - ts) / TIMER; dgt = 3 - int(q * 3); o = OR.copy(); od2 = ImageDraw.Draw(o); od2.ellipse((6, 6, 214, 214), fill=(255, 214, 0), outline=(255, 255, 255), width=10)
            dd = DIG[max(1, dgt)]; o.alpha_composite(dd, ((220 - dd.width) // 2, (220 - dd.height) // 2))
            ph = (q * 3) % 1; paste(fr, o, W / 2, 960, 1 + .25 * (1 - ease(ph / .3)))
            d = ImageDraw.Draw(fr); d.rounded_rectangle((80, 945 - 150, 80 + (W - 160) * (1 - q), 975 - 150), 15, fill=(255, 255, 255, 220))
        else:
            fl = 1 - (lt - ts - TIMER) / REVEAL; fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(160 * clamp(fl)))))
        if lt < .15: fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(200 * (1 - lt / .15)))))
    else:
        lt = t - OUTRO_T; d = ImageDraw.Draw(fr)
        for x, y, c, sp, ph in CONF:
            yy = y + sp * lt
            if -20 < yy < H + 20: xx = x + 40 * math.sin(lt * 3 + ph); d.rectangle((xx - 12, yy - 8, xx + 12, yy + 8), fill=c)
        paste(fr, OUTRO[0], W / 2, 820, back(lt / .5) * (1 + .04 * math.sin(t * 7)), 1, -3); paste(fr, OUTRO[1], W / 2, 1010, back((lt - .3) / .5))
        paste(fr, ROUNDS[1][1][1], 300, 1450, back((lt - .5) / .5) * .8, 1, -5); paste(fr, ROUNDS[4][2][1], 780, 1450, back((lt - .6) / .5) * .8, 1, 5)
    fa = ease((t - (TOTAL - .5)) / .5)
    if fa > 0: fr.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * fa))))
    return fr

enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", AUD,
                        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for f in range(NF): enc.stdin.write(frame(f / FPS).convert("RGB").tobytes())
enc.stdin.close(); enc.wait(); print("done", OUT)
