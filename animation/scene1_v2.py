#!/usr/bin/env python3
"""Scene 1 v2 — close framing, big characters, clear props/mouth (ساهر approval cut)."""
import os, json, math, subprocess
from PIL import Image, ImageDraw, ImageFont
ROOT=os.path.expanduser("~/workspace/shillat-alghaba"); W,H,FPS=1280,720,24
timing=json.load(open(f"{ROOT}/animation/scene01_timing.json")); L=timing["lines"]; T=timing["total"]
bg=Image.open(f"{ROOT}/background.jpg").convert("RGBA").crop((120,60,1284,723)).resize((W,H),Image.LANCZOS)
CH={"مشمش":("mishmish",470,(230,126,34),1010),"فلفل":("filfil",345,(39,174,96),800),
"بندق":("bunduq",480,(155,89,182),470),"سمسم":("simsim",365,(160,100,50),215),
"ليمون":("limon",285,(212,172,13),640)}
SPR={}
for name,(slug,_,_,_) in CH.items():
    SPR[name]=[Image.open(f"{ROOT}/animation/sprites/{slug}_{i}.png") for i in range(8)]
    fp=f"{ROOT}/animation/sprites/{slug}_front.png"
    SPR[name].append(Image.open(fp) if os.path.exists(fp) else SPR[name][0 if slug=="filfil" else 6])
WALK=[0,1,2,5,6,7]
font_name=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf",34)
font_sub=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf",42)
font_title=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf",54)
def smooth(x): x=max(0.,min(1.,x)); return x*x*(3-2*x)
def basket(d,x,y,s=1.7):
    for dx,dy,c,r in [(-38,-34,(230,60,50),24),(0,-46,(245,150,40),26),(38,-34,(240,200,60),23),(-18,-58,(200,50,90),21),(20,-60,(120,200,80),20)]:
        d.ellipse([x+(dx-r)*s,y+(dy-r)*s,x+(dx+r)*s,y+(dy+r)*s],fill=c+(255,))
    d.polygon([(x-62*s,y-22*s),(x+62*s,y-22*s),(x+46*s,y+34*s),(x-46*s,y+34*s)],fill=(176,124,66,255))
    for i in range(-2,3): d.line([x+i*24*s,y-22*s,x+i*18*s,y+34*s],fill=(140,95,45,255),width=int(5*s))
    for yy in (-2,16): d.line([x-56*s,y+yy*s,x+56*s,y+yy*s],fill=(140,95,45,255),width=int(5*s))
    d.rounded_rectangle([x-68*s,y-34*s,x+68*s,y-16*s],int(9*s),fill=(198,146,82,255))
    d.arc([x-52*s,y-96*s,x+52*s,y-6*s],180,360,fill=(150,105,55,255),width=int(7*s))
def lantern(img,x,y,s=1.7):
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    for r,a in [(150,30),(105,45),(65,65)]:
        od.ellipse([x-r*s/1.7,y-r*s/1.7,x+r*s/1.7,y+r*s/1.7],fill=(255,205,90,a))
    img.alpha_composite(ov); d=ImageDraw.Draw(img,"RGBA")
    d.arc([x-18*s,y-52*s,x+18*s,y-18*s],180,360,fill=(70,50,30,255),width=int(6*s))
    d.rounded_rectangle([x-24*s,y-30*s,x+24*s,y+34*s],int(10*s),fill=(95,62,32,255))
    d.ellipse([x-15*s,y-20*s,x+15*s,y+24*s],fill=(255,224,130,255))
    d.rectangle([x-28*s,y+30*s,x+28*s,y+40*s],fill=(70,50,30,255))
ORDER=["مشمش","فلفل","بندق","سمسم","ليمون"]
def state(name,t):
    i=ORDER.index(name); line=L[i]; slug,h,_,tx=CH[name]
    enter_start=line["start"]-1.7; arrive=line["start"]-.15
    from_right=name in ("مشمش","فلفل")
    sx=1390 if from_right else -170
    if t<enter_start: return None
    if t<arrive:
        u=(t-enter_start)/(arrive-enter_start)
        p=u*u*(3-2*u)*.35+u*.65  # mostly constant walking speed, gentle start/stop
        x=sx+(tx-sx)*p
        traveled=abs(x-sx)
        pose=WALK[int(traveled/72)%6]  # stride-matched: new leg pose every 72px
        return x,665,pose,dx_sign(sx,tx),1.0,False
    speaking=line["start"]<=t<line["start"]+line["audio_dur"]
    # speaker steps forward: bigger + lower, smooth in/out
    f=0.0
    if speaking: f=smooth((t-line["start"])/.45)*smooth((line["start"]+line["audio_dur"]-t)/.45+.3)
    return tx,665+20*f,8,False,1+.13*f,speaking
def dx_sign(sx,tx): return tx<sx  # sprites face left; flip when walking right
out=f"{ROOT}/scenes-animated/scene01-v2.mp4"
proc=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"{ROOT}/animation/scene01_mix.wav","-c:v","libx264","-pix_fmt","yuv420p","-preset","veryfast","-crf","19","-c:a","aac","-b:a","160k","-ar","48000","-ac","2","-t",f"{T:.3f}","-movflags","+faststart",out],stdin=subprocess.PIPE)
MOUTH={"مشمش":(.435,.305),"بندق":(.50,.46),"سمسم":(.545,.425),"فلفل":(.50,.565),"ليمون":(.17,.37)}
for fi in range(int(T*FPS)):
    t=fi/FPS; img=bg.copy(); d=ImageDraw.Draw(img,"RGBA")
    # basket: carried by فلفل, put down, stays large on ground
    fst=state("فلفل",t)
    if fst and t<L[1]["start"]-.45: basket(d,fst[0]-140,505)
    elif fst and t<L[1]["start"]:
        p=smooth((t-(L[1]["start"]-.45))/.45); basket(d,fst[0]-140+(655-(fst[0]-140))*p,505+80*p)
    elif t>=L[1]["start"]: basket(d,655,585)
    sst=state("سمسم",t)
    # draw back-to-front by ground
    states=[(n,state(n,t)) for n in ORDER]; states=[x for x in states if x[1]]
    for name,st in sorted(states,key=lambda z:z[1][1]):
        x,ground,pose,flip,scale,speaking=st; h=CH[name][1]*scale
        walking = pose in WALK and not speaking
        y=ground-h+(math.sin(t*2.6)*3 if speaking else (-abs(math.sin(t*9))*9 if walking else 0))
        if speaking: x+=math.sin(t*1.8)*5
        ov=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(ov).ellipse([x-h*.28,ground-14,x+h*.28,ground+12],fill=(0,60,0,80)); img.alpha_composite(ov)
        sp=SPR[name][pose]; sp=sp.resize((max(1,int(sp.width*h/sp.height)),int(h)),Image.LANCZOS)
        if flip: sp=sp.transpose(Image.FLIP_LEFT_RIGHT)
        if walking: sp=sp.rotate(math.sin(t*9)*2.5,resample=Image.BICUBIC,expand=True)  # body sway
        img.alpha_composite(sp,(int(x-sp.width/2),int(y)))
        if name=="سمسم": lantern(img,x+140,515)
        if speaking:
            fx,fy=MOUTH[name]
            if flip: fx=1-fx
            mx=x-sp.width/2+fx*sp.width; my=y+fy*h
            amt=max(0.,math.sin(t*30))
            if amt>.2:
                mw,mh=h*.075,h*.058*amt
                ImageDraw.Draw(img,"RGBA").ellipse([mx-mw/2,my-mh/2,mx+mw/2,my+mh/2],fill=(130,35,45,240))
    d=ImageDraw.Draw(img,"RGBA")
    if t<1.3:
        a=int(255*(1-smooth((t-.5)/.8))) if t>.5 else 255
        d.rounded_rectangle([W/2-260,42,W/2+260,132],36,fill=(20,70,35,int(a*.55)))
        d.text((W/2,87),"مشهد ١",font=font_title,fill=(255,248,220,a),anchor="mm",direction="rtl",language="ar",stroke_width=2,stroke_fill=(20,70,35,a))
    cur=None
    for l in L:
        if l["start"]<=t<l["start"]+l["audio_dur"]+.45: cur=l
    if cur:
        bar=92; d.rounded_rectangle([60,H-bar-26,W-60,H-26],28,fill=(10,30,18,190))
        tw=d.textlength(cur["speaker"],font=font_name); pw=tw+44
        d.rounded_rectangle([W-84-pw,H-bar-12,W-84,H-bar+40],26,fill=CH[cur["speaker"]][2]+(255,))
        d.text((W-84-pw/2,H-bar+14),cur["speaker"],font=font_name,fill=(255,255,255,255),anchor="mm",direction="rtl",language="ar")
        d.multiline_text(((60+(W-100-pw))/2+20,H-26-bar/2),cur["text"],font=font_sub,fill=(255,255,255,255),anchor="mm",align="center",direction="rtl",language="ar",spacing=6,stroke_width=1,stroke_fill=(0,0,0,160))
    proc.stdin.write(img.convert("RGB").tobytes())
proc.stdin.close(); proc.wait(); print("rc",proc.returncode,out,os.path.getsize(out))
