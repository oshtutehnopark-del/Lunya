"""«Угадай Roblox-игру по эмодзи» — vertical 9:16 Short, drawn in code.
usage: python3 rbx_emoji.py VO_DIR OUT.mp4 ROUNDS.json
VO_DIR: l1 intro, then per round 2 lines (question, answer): l2/l3, l4/l5, ..., last line = outro; dur.json from silero_tts.make.
ROUNDS.json: [{"emoji": ["🥚", "🏃", "💨"], "answer": "STEAL AN EGG"}, ...]  (emoji without ZWJ sequences)."""
import sys, json, math, wave, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

VO, OUT, CFG = sys.argv[1], sys.argv[2], sys.argv[3]
W, H, FPS, SR = 1080, 1920, 30, 44100
BL = "/usr/share/fonts/opentype/inter/Inter-Black.otf"; EMO = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
F = lambda s: ImageFont.truetype(BL, s)
DUR = {int(k): v for k, v in json.load(open(f"{VO}/dur.json")).items()}
ROUNDS = json.load(open(CFG)); N = len(ROUNDS); OUTRO_I = 2 * N + 2

def emoji_img(ch, size=260):
    f = ImageFont.truetype(EMO, 109); im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((8, 8), ch, font=f, embedded_color=True); im = im.crop(im.getbbox()) if im.getbbox() else im
    return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)
def text(txt, size, fill=(255, 255, 255), stroke=10, sfill=(30, 10, 60)):
    d = ImageDraw.Draw(Image.new("L", (1, 1))); b = d.textbbox((0, 0), txt, font=F(size), stroke_width=stroke)
    im = Image.new("RGBA", (b[2] - b[0] + 20, b[3] - b[1] + 20), (0, 0, 0, 0)); ImageDraw.Draw(im).text((10 - b[0], 10 - b[1]), txt, font=F(size), fill=fill, stroke_width=stroke, stroke_fill=sfill); return im
def fit(txt, maxw, size=110, **kw):
    while True:
        im = text(txt, size, **kw)
        if im.width <= maxw or size < 40: return im
        size -= 6
def plaque(txt, col):
    t = fit(txt, 900, 100); w, h = t.width + 80, t.height + 50
    im = Image.new("RGBA", (w, h + 14), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 14, w, h + 14), 40, fill=tuple(int(c * .6) for c in col)); d.rounded_rectangle((0, 0, w, h), 40, fill=col, outline=(255, 255, 255), width=8)
    im.alpha_composite(t, (40, 25)); return im

# ---------------- timeline ----------------
TIMER = 2.4
segs = []; t = DUR[1] + 0.5; INTRO = t
for k in range(N):
    q, a = 2 + 2 * k, 3 + 2 * k
    L = 0.15 + DUR[q] + 0.1 + TIMER + 0.1 + DUR[a] + 0.45; segs.append((k, t, L, q, a)); t += L
OUTRO_T = t; TOTAL = t + DUR[OUTRO_I] + 0.6; NF = int(TOTAL * FPS); print("total", round(TOTAL, 1))

# ---------------- audio ----------------
def load(i):
    with wave.open(f"{VO}/l{i}.wav") as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
    return x / max(1e-6, np.abs(x).max()) * .9
def tone(f, dur, decay=4.0, harm=(1, .5, .25)):
    tt = np.arange(int(dur * SR)) / SR; return sum(a * np.sin(2 * np.pi * f * (i + 1) * tt) * np.exp(-tt * decay * (1 + i * .8)) for i, a in enumerate(harm))
def mid(m): return 440 * 2 ** ((m - 69) / 12)
def add(buf, x, t0, g=1.0):
    i = int(t0 * SR); e = min(len(buf), i + len(x))
    if e > i: buf[i:e] += x[:e - i] * g
n = int((TOTAL + .5) * SR); vo = np.zeros(n); mus = np.zeros(n); fx = np.zeros(n)
add(vo, load(1), .25)
for k, t0, L, q, a in segs:
    add(vo, load(q), t0 + .15); ts = t0 + .15 + DUR[q] + .1
    for j in range(3): add(fx, tone(mid(88), .09, 35, (1,)), ts + j * .8, .3)
    tr = ts + TIMER; add(vo, load(a), tr + .1)
    for qq, m in enumerate([76, 81, 88]): add(fx, tone(mid(m), .5, 6), tr + qq * .05, .2)
add(vo, load(OUTRO_I), OUTRO_T + .2)
beat = 60 / 150; prog = [[57, 60, 64], [53, 57, 60], [55, 59, 62], [52, 55, 59]]; tt0, kk = 0., 0
while tt0 < TOTAL:
    ch = prog[(kk // 8) % 4]; add(mus, tone(mid(ch[kk % 3] + 12), .3, 9), tt0, .2)
    if kk % 2 == 0: add(mus, tone(mid(ch[0] - 24), .5, 6, (1, .3)), tt0, .45)
    tt0 += beat / 2; kk += 1
ti = np.arange(n) / SR; mus *= np.clip(ti / .5, 0, 1) * np.clip((TOTAL - ti) / 1.2, 0, 1)
c_ = np.concatenate([[0], np.cumsum(np.abs(vo))]); ii = np.arange(n); venv = (c_[np.minimum(ii + 2205, n)] - c_[np.maximum(ii - 2205, 0)]) / 4410
mus = mus / np.abs(mus).max() * .28 * (1 - .5 * np.clip(venv / .05, 0, 1)); mix = np.tanh((vo + mus + fx) * 1.05) * .9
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
a_ = np.linspace(0, 1, H)[:, None, None]; BG = Image.fromarray(np.repeat((np.array((120, 60, 220)) * (1 - a_) + np.array((40, 20, 120)) * a_).astype(np.uint8), W, 1), "RGB").convert("RGBA")
TITLE = [fit("УГАДАЙ ИГРУ", 1000, 120, fill=(255, 214, 0)), fit("ПО ЭМОДЗИ", 1000, 110)]
COLS = [(229, 57, 53), (245, 124, 0), (67, 160, 71), (30, 136, 229), (233, 30, 99)]
EMOS = [[emoji_img(e) for e in r["emoji"]] for r in ROUNDS]; ANS = [plaque(r["answer"], COLS[k % 5]) for k, r in enumerate(ROUNDS)]
NUM = [text(f"{k + 1}/{N}", 70) for k in range(N)]; Q = fit("?", 300, 200, fill=(255, 214, 0))
CIR = {}
for dgt in (1, 2, 3):
    im = Image.new("RGBA", (230, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse((6, 6, 224, 224), fill=(255, 214, 0), outline=(255, 255, 255), width=10)
    tx = text(str(dgt), 130, (60, 30, 0), 0); im.alpha_composite(tx, ((230 - tx.width) // 2, (230 - tx.height) // 2 - 6)); CIR[dgt] = im
OUT_T = [fit("СКОЛЬКО УГАДАЛ?", 1000, 110, fill=(255, 214, 0)), fit("ПОДПИШИСЬ!", 1000, 120)]
random.seed(3); CONF = [(random.uniform(0, W), random.uniform(-900, 0), random.choice([(255, 214, 0), (255, 255, 255), (80, 220, 200), (255, 120, 170)]), random.uniform(500, 900), random.uniform(0, 6.28)) for _ in range(160)]
STARS = [(random.uniform(0, W), random.uniform(0, H), random.uniform(2, 5), random.uniform(0, 6.3)) for _ in range(70)]

def frame(t):
    fr = BG.copy(); d = ImageDraw.Draw(fr)
    for x, y, r, ph in STARS: a = int(90 + 80 * math.sin(t * 2 + ph)); d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, a))
    st = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    for k in range(6): x = (k * 300 + t * 110) % (W + 600) - 300; sd.polygon([(x, 0), (x + 80, 0), (x - 500, H), (x - 580, H)], fill=(255, 255, 255, 16))
    fr.alpha_composite(st)
    if t < INTRO:
        paste(fr, TITLE[0], W / 2, 760, back(t / .5) * (1 + .03 * math.sin(t * 8)), 1, -3); paste(fr, TITLE[1], W / 2, 920, back((t - .3) / .5), 1, 2)
        for j, e in enumerate(EMOS[0]): paste(fr, e, 250 + j * 290, 1300, back((t - .7 - j * .15) / .4) * .8, 1, 8 * math.sin(t * 3 + j))
    elif t < OUTRO_T:
        k, t0, L, q, a = [s for s in segs if s[1] <= t < s[1] + s[2]][0]; lt = t - t0
        ts = .15 + DUR[q] + .1; tr = ts + TIMER
        paste(fr, NUM[k], W / 2, 170, back(lt / .3)); paste(fr, TITLE[0], W / 2, 330, .6)
        es = EMOS[k]; gap = 300
        for j, e in enumerate(es):
            x = W / 2 + (j - (len(es) - 1) / 2) * gap; paste(fr, e, x, 820 + 14 * math.sin(t * 4 + j), back((lt - .1 - j * .18) / .4), 1, 6 * math.sin(t * 3 + j))
        if lt < ts: paste(fr, Q, W / 2, 1300, back((lt - .5) / .4) * (1 + .06 * math.sin(t * 9)))
        elif lt < tr:
            qq = (lt - ts) / TIMER; dgt = max(1, 3 - int(qq * 3)); ph = (qq * 3) % 1
            paste(fr, CIR[dgt], W / 2, 1300, 1 + .25 * (1 - ease(ph / .3)))
            d = ImageDraw.Draw(fr); d.rounded_rectangle((90, 1490, 90 + (W - 180) * (1 - qq), 1520), 15, fill=(255, 255, 255, 230))
        else:
            al = lt - tr; paste(fr, ANS[k], W / 2, 1300, back(al / .4) * (1 + .03 * math.sin(t * 7)), 1, -2)
            if al < .3: fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(170 * (1 - al / .3)))))
        if lt < .12: fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(200 * (1 - lt / .12)))))
    else:
        lt = t - OUTRO_T; d = ImageDraw.Draw(fr)
        for x, y, c, sp, ph in CONF:
            yy = y + sp * lt
            if -20 < yy < H + 20: xx = x + 40 * math.sin(lt * 3 + ph); d.rectangle((xx - 12, yy - 8, xx + 12, yy + 8), fill=c)
        paste(fr, OUT_T[0], W / 2, 820, back(lt / .5), 1, -3); paste(fr, OUT_T[1], W / 2, 1000, back((lt - .3) / .5) * (1 + .04 * math.sin(t * 7)), 1, 2)
    fa = ease((t - (TOTAL - .5)) / .5)
    if fa > 0: fr.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * fa))))
    return fr

enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", AUD,
                        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for f in range(NF): enc.stdin.write(frame(f / FPS).convert("RGB").tobytes())
enc.stdin.close(); enc.wait(); print("done", OUT)
