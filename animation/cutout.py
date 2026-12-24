from PIL import Image, ImageFilter
import numpy as np, os
from collections import deque
ROOT=os.path.expanduser("~/workspace/shillat-alghaba")
OUT=os.path.join(ROOT,"animation/sprites"); os.makedirs(OUT,exist_ok=True)
def cut(cell):
    a=np.array(cell.convert("RGB")).astype(int)
    h,w,_=a.shape
    # near-white / light neutral background mask
    mx=a.max(2); mn=a.min(2)
    bg=(mn>205)&((mx-mn)<38)
    # flood fill bg from edges only
    seen=np.zeros((h,w),bool); dq=deque()
    for x in range(w):
        for y in (0,h-1):
            if bg[y,x] and not seen[y,x]: seen[y,x]=1; dq.append((y,x))
    for y in range(h):
        for x in (0,w-1):
            if bg[y,x] and not seen[y,x]: seen[y,x]=1; dq.append((y,x))
    while dq:
        y,x=dq.popleft()
        for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
            ny,nx=y+dy,x+dx
            if 0<=ny<h and 0<=nx<w and bg[ny,nx] and not seen[ny,nx]:
                seen[ny,nx]=1; dq.append((ny,nx))
    alpha=np.where(seen,0,255).astype(np.uint8)
    img=Image.fromarray(np.dstack([a.astype(np.uint8),alpha]),"RGBA")
    # erode alpha slightly to kill white halo, then feather
    al=img.split()[3].filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7))
    img.putalpha(al)
    bbox=al.point(lambda v:255 if v>20 else 0).getbbox()
    return img.crop(bbox) if bbox else img
for name in ["mishmish","filfil","bunduq","simsim","limon"]:
    sheet=Image.open(f"{ROOT}/characters/{name}.jpg").convert("RGB")
    W,H=sheet.size; cw=W/8
    for i in range(8):
        cell=sheet.crop((int(i*cw)+2,45,int((i+1)*cw)-2,H))
        sp=cut(cell)
        sp.save(f"{OUT}/{name}_{i}.png")
        print(name,i,sp.size)
