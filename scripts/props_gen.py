"""Generate kid-friendly props with the free FLUX.1-schnell Space on a blue background and cut them out.
usage: python3 props_gen.py OUTDIR name1 "prompt1" name2 "prompt2" ...   (token: scratchpad/.hf_token)"""
import sys, os, shutil, numpy as np
from collections import deque
from PIL import Image, ImageFilter
from gradio_client import Client
TOK = "/tmp/claude-0/-home-user/96502a5f-267a-5e70-abdd-8e11d247afa6/scratchpad/.hf_token"
ST = ", full body, Pixar 3D style, cute, for kids, soft studio lighting, centered, plain solid flat medium sky-blue background, no shadow, no text"
def components(m):
    h, w = m.shape; lab = np.zeros((h, w), int); n = 0; sizes = []
    for y0 in range(h):
        for x0 in np.nonzero(m[y0] & (lab[y0] == 0))[0]:
            if lab[y0, x0]: continue
            n += 1; q = deque([(y0, x0)]); lab[y0, x0] = n; c = 0
            while q:
                y, x = q.popleft(); c += 1
                for yy, xx in ((y-1, x), (y+1, x), (y, x-1), (y, x+1)):
                    if 0 <= yy < h and 0 <= xx < w and m[yy, xx] and not lab[yy, xx]: lab[yy, xx] = n; q.append((yy, xx))
            sizes.append(c)
    return lab, sizes
def cut(src, dst, fill_holes=True):
    im = np.asarray(Image.open(src).convert("RGB")).astype(float)
    corners = np.concatenate([im[:20, :20].reshape(-1, 3), im[:20, -20:].reshape(-1, 3), im[-20:, :20].reshape(-1, 3), im[-20:, -20:].reshape(-1, 3)])
    bgc = np.median(corners, 0); dist = np.sqrt(((im - bgc) ** 2).sum(2)); a = np.clip((dist - 45) / 35, 0, 1)
    lab, sizes = components(a > 0.5); mx = max(sizes)
    keep = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s >= 0.08 * mx])
    a = a * (np.asarray(Image.fromarray((keep * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))) > 0)
    if fill_holes:
        h, w = a.shape; bgm = np.zeros((h, w), bool); q = deque([(0, x) for x in range(w)] + [(h-1, x) for x in range(w)] + [(y, 0) for y in range(h)] + [(y, w-1) for y in range(h)])
        low = a < 0.5
        while q:
            y, x = q.popleft()
            if bgm[y, x] or not low[y, x]: continue
            bgm[y, x] = True
            for yy, xx in ((y-1, x), (y+1, x), (y, x-1), (y, x+1)):
                if 0 <= yy < h and 0 <= xx < w and not bgm[yy, xx]: q.append((yy, xx))
        a = np.maximum(a, (~bgm).astype(float) * (np.asarray(Image.fromarray(((~bgm) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(5))) > 0))
    bl = im[..., 2] - np.maximum(im[..., 0], im[..., 1]); a = a * np.clip((28 - bl) / 18, 0, 1)
    A = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.0))
    rgb = im.copy(); edge = (a > 0) & (a < 1); rgb[..., 2] = np.where(edge, np.minimum(rgb[..., 2], np.maximum(rgb[..., 0], rgb[..., 1]) + 10), rgb[..., 2])
    o = Image.fromarray(rgb.astype(np.uint8)).convert("RGBA"); o.putalpha(A); o = o.crop(o.getbbox()); o.save(dst); return o.size
if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); pairs = list(zip(sys.argv[2::2], sys.argv[3::2]))
    cl = Client("black-forest-labs/FLUX.1-schnell", token=open(TOK).read().strip(), verbose=False)
    for name, prompt in pairs:
        try:
            r = cl.predict(prompt=prompt + ST, seed=7, randomize_seed=False, width=768, height=768, num_inference_steps=4, api_name="/infer")
            v = r[0] if isinstance(r, (list, tuple)) else r
            if isinstance(v, dict): v = v.get("path")
            shutil.copy(v, f"{out}/{name}.webp"); print(name, "gen OK", cut(f"{out}/{name}.webp", f"{out}/{name}.png"), flush=True)
        except Exception as e: print(name, "ERR", str(e)[:150], flush=True)
    c = Image.new("RGBA", (400 * len(pairs), 420), (60, 140, 60, 255))
    for k, (name, _) in enumerate(pairs):
        if os.path.exists(f"{out}/{name}.png"): i = Image.open(f"{out}/{name}.png"); i.thumbnail((380, 390)); c.alpha_composite(i, (k * 400 + 10, 15))
    c.convert("RGB").save(f"{out}/cut_sheet.jpg")
