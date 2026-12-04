import subprocess, sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
src, dst, mode = sys.argv[1:4]
W, H = 832, 480
rd = subprocess.Popen(["ffmpeg","-v","error","-i",src,"-f","rawvideo","-pix_fmt","rgb24","-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","16","-i","-","-c:v","libx264","-crf","14","-pix_fmt","yuv420p",dst], stdin=subprocess.PIPE)
random.seed(3)
if mode == "autumn":
    P = [(random.uniform(0,W), random.uniform(-H,H), random.uniform(40,90), random.uniform(0,6.3), random.choice([(214,96,28),(235,160,40),(190,70,30),(240,190,60)]), random.uniform(7,13)) for _ in range(45)]
else:
    P = [(random.uniform(0,W), random.uniform(-H,H), random.uniform(25,70), random.uniform(0,6.3), None, random.uniform(2,6)) for _ in range(260)]
f = 0
while True:
    b = rd.stdout.read(W*H*3)
    if len(b) < W*H*3: break
    rgb = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32)
    hsv = np.asarray(Image.fromarray(rgb.astype(np.uint8)).convert("HSV")).astype(np.float32)
    h, s, v = hsv[...,0], hsv[...,1], hsv[...,2]
    m = np.clip((h-38)/8,0,1)*np.clip((125-h)/8,0,1)*np.clip((s-35)/30,0,1)
    m = np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)[...,None]/255
    if mode == "autumn":
        nh = 12 + (h-40)*0.22 + 6*np.sin(np.arange(W)[None,:]/37.0)
        out = np.stack([nh, np.clip(s*1.1,0,255), np.clip(v*1.03,0,255)],-1).astype(np.uint8)
        new = np.asarray(Image.fromarray(out,"HSV").convert("RGB")).astype(np.float32)
        res = rgb*(1-m)+new*m
        res = res*np.array([1.04,1.0,0.92])
    else:
        lum = (0.3*rgb[...,0]+0.59*rgb[...,1]+0.11*rgb[...,2])[...,None]
        snow = np.clip(150+lum*0.55,0,255)*np.array([0.96,0.98,1.04])
        res = rgb*(1-m)+snow*m
        res = res*np.array([0.95,0.99,1.08])+np.array([6,8,14])
    img = Image.fromarray(np.clip(res,0,255).astype(np.uint8)).convert("RGBA")
    L = Image.new("RGBA",(W,H),(0,0,0,0)); d = ImageDraw.Draw(L); t = f/16
    for x,y,sp,ph,c,r in P:
        yy = (y+sp*t*2) % (H+40) - 20; xx = x + 25*math.sin(t*1.5+ph)
        if c:
            a = t*2+ph; dy = max(2.0, abs(r*0.55*math.sin(a))+r*0.3)
            d.ellipse((xx-r,yy-dy,xx+r,yy+dy), fill=c+(235,))
        else:
            d.ellipse((xx-r,yy-r,xx+r,yy+r), fill=(255,255,255,int(150+r*15)))
    img.alpha_composite(L.filter(ImageFilter.GaussianBlur(0.7)))
    enc.stdin.write(img.convert("RGB").tobytes()); f += 1
enc.stdin.close(); enc.wait(); print(dst, f)
