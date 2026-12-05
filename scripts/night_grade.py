import subprocess, sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
src, dst = sys.argv[1:3]; W, H = 832, 480
rd = subprocess.Popen(["ffmpeg","-v","error","-i",src,"-f","rawvideo","-pix_fmt","rgb24","-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","16","-i","-","-c:v","libx264","-crf","14","-pix_fmt","yuv420p",dst], stdin=subprocess.PIPE)
random.seed(5)
STARS = [(random.uniform(0,W), random.uniform(0,H*0.45), random.uniform(1.2,2.8), random.uniform(0,6.3)) for _ in range(140)]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
spot = np.exp(-(((xx-W*0.5)/(W*0.33))**2 + ((yy-H*0.6)/(H*0.5))**2))[...,None]
moon = Image.new("RGBA",(W,H),(0,0,0,0)); md = ImageDraw.Draw(moon)
for r,a in [(70,25),(52,45),(40,70)]: md.ellipse((120-r,80-r,120+r,80+r), fill=(255,245,200,a))
md.ellipse((92,52,148,108), fill=(255,248,215,255)); md.ellipse((110,46,164,100), fill=(0,0,0,0))
moon = moon.filter(ImageFilter.GaussianBlur(1.2))
f = 0
while True:
    b = rd.stdout.read(W*H*3)
    if len(b) < W*H*3: break
    rgb = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32)
    sky = ((rgb.mean(-1) > 165) & (rgb[...,2] >= rgb[...,1]-10) & (yy < H*0.4)).astype(np.float32)
    sky = np.asarray(Image.fromarray((sky*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32)[...,None]/255
    k = 0.30 + 0.32*spot
    night = (rgb/255)**1.15*255*k*np.array([0.62,0.78,1.25])
    skycol = np.array([18,26,70]) + (H-yy[...,None])/H*np.array([0,4,30])
    res = night*(1-sky) + skycol*sky
    img = Image.fromarray(np.clip(res,0,255).astype(np.uint8)).convert("RGBA")
    S_ = Image.new("RGBA",(W,H),(0,0,0,0)); d = ImageDraw.Draw(S_); t = f/16
    for x,y,r,ph in STARS:
        if sky[int(y), int(x), 0] > 0.5:
            a = int(160+95*math.sin(t*3+ph)); d.ellipse((x-r,y-r,x+r,y+r), fill=(255,255,230,a))
    img.alpha_composite(S_.filter(ImageFilter.GaussianBlur(0.6)))
    mm = Image.new("RGBA",(W,H),(0,0,0,0)); mm.paste(moon,(0,0),Image.fromarray((np.asarray(moon)[...,3]*np.clip(sky[...,0]*1.5+0.55,0,1)).astype(np.uint8)))
    img.alpha_composite(mm)
    enc.stdin.write(img.convert("RGB").tobytes()); f += 1
enc.stdin.close(); enc.wait(); print(dst, f)
