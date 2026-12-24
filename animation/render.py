#!/usr/bin/env python3
"""شلة الغابة — 2D cutout animation renderer.
Characters are cut from their pose sheets (cutout.py) and animated over the
background plate: walk cycles, فلفل flies, speaker bounce, scene action.
Audio/subtitles reuse the existing scene builds (timing.json + audio/mix.wav).
"""
import os, json, math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

ROOT=os.path.expanduser("~/workspace/shillat-alghaba")
W,H,FPS=1280,720,24
CHARS={"مشمش":("mishmish",300,(230,126,34)),"فلفل":("filfil",215,(39,174,96)),
"بندق":("bunduq",310,(155,89,182)),"سمسم":("simsim",235,(160,100,50)),
"ليمون":("limon",175,(212,172,13)),"الشلة":(None,0,(20,120,60))}
WALK=[0,1,2,5,6,7]; FLY=[1,2,5,7,5,2]
SPR={}
for name,(slug,_,_) in CHARS.items():
    if slug:
        SPR[name]=[Image.open(f"{ROOT}/animation/sprites/{slug}_{i}.png") for i in range(8)]
        fp=f"{ROOT}/animation/sprites/{slug}_front.png"
        SPR[name].append(Image.open(fp) if os.path.exists(fp) else SPR[name][0 if slug=="filfil" else 6])  # pose 8 = front, looking at camera
BG=Image.open(f"{ROOT}/background.jpg").convert("RGBA").resize((W,H),Image.LANCZOS)
font_name=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf",34)
font_sub=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf",40)
font_title=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf",54)
_cache={}
def sprite(name,pose,flip,h):
    h=int(round(h/4)*4); key=(name,pose,flip,h)
    if key not in _cache:
        im=SPR[name][pose]; im=im.resize((max(1,int(im.width*h/im.height)),h),Image.LANCZOS)
        if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
        _cache[key]=im
    return _cache[key]
def smooth(x): x=max(0.,min(1.,x)); return x*x*(3-2*x)
def track(keys,t):
    """keys: [(t,x,ground,mode,scale)] -> interpolated state"""
    if t<=keys[0][0]: return keys[0][1],keys[0][2],keys[0][3],keys[0][4],0
    for a,b in zip(keys,keys[1:]):
        if t<=b[0]:
            p=smooth((t-a[0])/max(.01,b[0]-a[0]))
            return (a[1]+(b[1]-a[1])*p, a[2]+(b[2]-a[2])*p, b[3] if (p>.5 or abs(b[1]-a[1])<70) else a[3],
                    a[4]+(b[4]-a[4])*p, (b[1]-a[1]))
    k=keys[-1]; return k[1],k[2],k[3],k[4],0
def K(*rows): return [(r[0],r[1],r[2] if len(r)>2 else 645,r[3] if len(r)>3 else "idle",r[4] if len(r)>4 else 1.0) for r in rows]

def watermelon(d,x,y,r,rot=0):
    d.ellipse([x-r,y-r*.78,x+r,y+r*.78],fill=(34,139,60,255),outline=(20,90,40,255),width=4)
    for i in range(-2,3):
        w=r*(1-abs(i)*.32)
        d.ellipse([x-w,y-r*.78,x+w,y+r*.78],outline=(120,200,110,255),width=5)
def lantern(d,x,y,s=1.0,glow=True):
    if glow:
        ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
        for r,a in [(110,26),(75,38),(45,55)]:
            od.ellipse([x-r*s,y-r*s,x+r*s,y+r*s],fill=(255,200,80,a))
        d._image.alpha_composite(ov)
    d.rounded_rectangle([x-16*s,y-24*s,x+16*s,y+24*s],8,fill=(90,60,30,255))
    d.ellipse([x-10*s,y-14*s,x+10*s,y+14*s],fill=(255,220,120,255))
def basket(d,x,y):
    # fruit on top
    for dx,dy,c,r in [(-38,-34,(230,60,50),24),(0,-46,(245,150,40),26),(38,-34,(240,200,60),23),(-18,-58,(200,50,90),21),(20,-60,(120,200,80),20)]:
        d.ellipse([x+dx-r,y+dy-r,x+dx+r,y+dy+r],fill=c+(255,))
        d.line([x+dx,y+dy-r,x+dx+4,y+dy-r-9],fill=(90,60,30,255),width=4)
    # woven basket body (trapezoid) + rim + handle
    d.polygon([(x-62,y-22),(x+62,y-22),(x+46,y+34),(x-46,y+34)],fill=(176,124,66,255))
    for i in range(-2,3):
        d.line([x+i*24,y-22,x+i*18,y+34],fill=(140,95,45,255),width=5)
    for yy in (y-2,y+16):
        d.line([x-56,yy,x+56,yy],fill=(140,95,45,255),width=5)
    d.rounded_rectangle([x-68,y-34,x+68,y-16],9,fill=(198,146,82,255))
    d.arc([x-52,y-96,x+52,y-6],180,360,fill=(150,105,55,255),width=7)
def fruit(d,x,y):
    for dx,dy,c,r in [(-45,0,(230,60,50),26),(0,-12,(245,150,40),28),(45,0,(240,200,60),25),(-20,-38,(200,50,90),24),(25,-40,(120,200,80),23)]:
        d.ellipse([x+dx-r,y+dy-r,x+dx+r,y+dy+r],fill=c+(255,))

BUILDS={1:f"{ROOT}/scene1-build",2:os.path.expanduser("~/workspace/proactivity/shillat-scene2")}
for i in range(3,11): BUILDS[i]=f"{ROOT}/scenes-build/scene{i:02d}"
SCRIPT1=["شلة الغابة، شلة الغابة، خمسة أصحاب تحت الشجرة، يلا نلعب، يلا نحكي، حكاية جديدة كل يوم!",
"صباح الخير يا شلة! النهاردة ليلة الحكايات.","وأنا جبت الفاكهة كلها! في ثانية.",
"أنا عدّيتهم. تلاتين حبة. أنا متأكد.","وأنا جهزت الفانوس.","وأنا... أنا هعمل إيه؟"]

def choreo(n,L,T):
    s=lambda i:L[i]["start"]
    if n==1:
        # One by one, walking on the ground in side profile:
        # مشمش وفلفل from the RIGHT, بندق وسمسم وليمون from the LEFT.
        # Each enters alone, stops, faces camera, speaks alone; others idle.
        return {"مشمش":K((0,1420,645,"walk"),(s(0)-.15,950,645,"walk"),(T,950,645)),
        "فلفل":K((0,1420,650,"walk"),(s(1)-1.7,1420,650,"walk"),(s(1)-.15,770,650,"walk"),(T,770,650)),
        "بندق":K((0,-140,645,"walk"),(s(2)-1.7,-140,645,"walk"),(s(2)-.15,545,650,"walk"),(T,500,650)),
        "سمسم":K((0,-140,660,"walk"),(s(3)-1.7,-140,660,"walk"),(s(3)-.15,300,660,"walk"),(T,300,660)),
        "ليمون":K((0,-140,680,"walk"),(s(4)-1.7,-140,680,"walk"),(s(4)-.15,640,680,"walk"),(T,640,680))}
    if n==2:
        return {"مشمش":K((0,300),(s(1),300),(s(5),300),(s(5)+1,560,655),(s(6),700,650),(T,760,640)),
        "ليمون":K((0,620,665,"walk"),(s(1),520,665),(s(2),520,665),(s(4),700,665,"push"),(s(5),700,665),(T,640,670)),
        "بندق":K((0,900),(s(2),900),(s(2)+.5,820,655),(T,820,655)),
        "فلفل":K((0,1050,460,"fly"),(s(4),1050,460,"fly"),(s(4)+1,900,380,"fly"),(s(5),1050,460,"fly"),(T,1000,440,"fly")),
        "سمسم":K((0,150,660),(T,190,660))}
    if n==3:
        return {"ليمون":K((0,420,660,"walk"),(s(2),560,660),(s(5),560,660),(s(7),500,665),(T,560,660)),
        "بندق":K((0,1350,645,"walk"),(s(2),760,645),(T,720,650)),
        "مشمش":K((0,-100),(2,-100),(T,-100)),"فلفل":K((0,1400,400,"fly"),(T,1400,400,"fly")),
        "سمسم":K((0,-100,660),(T,-100,660))}
    if n==4:
        return {"مشمش":K((0,420),(s(0)+.3,820,620,"walk"),(s(4),900,610),(s(4)+1.2,960,600,"push"),(T,940,605)),
        "فلفل":K((0,650,450,"fly"),(s(1),980,380,"fly"),(s(2),820,430,"fly"),(T,950,400,"fly")),
        "بندق":K((0,700),(s(2),760,640),(T,760,640)),
        "سمسم":K((0,250,660),(s(3),560,650,"walk"),(T,600,650)),
        "ليمون":K((0,520,670),(s(1),620,665,"walk"),(T,620,665))}
    if n==5:
        return {"مشمش":K((0,950,605,"push"),(s(0)+1,820,630,"walk"),(s(5),700,640),(s(5)+1.5,780,635),(T,780,635)),
        "فلفل":K((0,700,420,"fly"),(s(1),980,420,"fly"),(s(1)+.8,880,460,"fly"),(T,760,430,"fly")),
        "بندق":K((0,520,645),(s(2),620,645,"walk"),(s(3),480,645,"walk"),(s(4),600,645,"walk"),(T,540,650)),
        "سمسم":K((0,300,660),(T,340,660)),
        "ليمون":K((0,640,670),(s(5),760,665,"walk"),(s(5)+2,560,675,"walk"),(T,540,675))}
    if n==6:
        return {"سمسم":K((0,180,655),(s(0)+.8,680,625,"walk"),(T,660,630)),
        "بندق":K((0,470,645),(s(1),540,640,"walk"),(T,520,645)),
        "فلفل":K((0,820,440,"fly"),(s(2),960,400,"fly"),(T,900,430,"fly")),
        "مشمش":K((0,300,645),(s(4),390,640,"walk"),(T,380,645)),
        "ليمون":K((0,540,675),(s(5),700,655,"walk"),(s(7),800,600,"walk",.85),(T,878,470,"walk",.35))}
    if n==7:
        return {"ليمون":K((0,220,650,"walk"),(s(3),520,650,"walk"),(s(4),760,640,"walk"),(s(5),900,630),(T,960,620)),
        "مشمش":K((0,-100),(T,-100)),"فلفل":K((0,1400,400,"fly"),(T,1400,400,"fly")),
        "بندق":K((0,-100),(T,-100)),"سمسم":K((0,-100,660),(T,-100,660))}
    if n==8:
        return {"ليمون":K((0,980,600,"walk",.6),(1.2,860,650,"walk"),(s(4),700,665),(s(6),700,665),(T,700,660)),
        "مشمش":K((0,620,640),(s(0)+.5,780,640,"walk"),(s(5),800,645),(T,820,645)),
        "فلفل":K((0,900,420,"fly"),(s(1),650,360,"fly"),(s(2),950,400,"fly"),(T,880,380,"fly")),
        "بندق":K((0,480,645),(s(2),580,650,"walk"),(T,560,650)),
        "سمسم":K((0,300,660),(s(3),420,655,"walk"),(T,420,655))}
    if n==9:
        return {"سمسم":K((0,420,650),(T,420,650)),
        "ليمون":K((0,820,670),(s(2)+1,640,665,"walk"),(T,640,665)),
        "مشمش":K((0,760,645),(s(2),860,645,"walk"),(T,860,645)),
        "بندق":K((0,240,650),(T,240,650)),
        "فلفل":K((0,1020,470,"fly"),(T,1020,480,"fly"))}
    # No group song: walk in one by one from the sides, مشمش speaks alone.
    return {"مشمش":K((0,1420,645,"walk"),(1.4,760,650,"walk"),(T,760,650)),
    "فلفل":K((0,1420,650,"walk"),(.7,1420,650,"walk"),(2.0,940,650,"walk"),(T,940,650)),
    "بندق":K((0,-140,645,"walk"),(1.3,-140,645,"walk"),(2.6,430,645,"walk"),(T,430,645)),
    "سمسم":K((0,-140,660,"walk"),(1.9,-140,660,"walk"),(3.1,250,660,"walk"),(T,250,660)),
    "ليمون":K((0,-140,675,"walk"),(2.4,-140,675,"walk"),(3.4,590,675,"walk"),(T,590,675))}

def render(n):
    alt=f"{ROOT}/animation/scene{n:02d}_timing.json"
    timing=json.load(open(alt if os.path.exists(alt) else f"{BUILDS[n]}/timing.json")); L=timing["lines"]; T=timing["total"]
    tracks=choreo(n,L,T)
    out=f"{ROOT}/scenes-animated/scene{n:02d}.mp4"; os.makedirs(os.path.dirname(out),exist_ok=True)
    proc=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}",
      "-r",str(FPS),"-i","-", "-i",(f"{ROOT}/animation/scene{n:02d}_mix.wav" if os.path.exists(f"{ROOT}/animation/scene{n:02d}_mix.wav") else f"{BUILDS[n]}/audio/mix.wav"),"-c:v","libx264","-pix_fmt","yuv420p",
      "-preset","veryfast","-crf","20","-c:a","aac","-b:a","160k","-ar","48000","-ac","2","-t",f"{T:.3f}",
      "-movflags","+faststart",out],stdin=subprocess.PIPE)
    ar="١٢٣٤٥٦٧٨٩١٠"
    for fi in range(int(T*FPS)):
        t=fi/FPS
        img=BG.copy()
        # scene tint
        if n==4: img=ImageEnhance.Brightness(img).enhance(1-.35*smooth(t/T))
        if n==5: img=ImageEnhance.Brightness(img).enhance(.68)
        if n==6: img=ImageEnhance.Brightness(img).enhance(.6)
        if n==9: img=ImageEnhance.Brightness(img).enhance(.72)
        if n==7:
            img=ImageEnhance.Brightness(img).enhance(.22)
        d=ImageDraw.Draw(img,"RGBA")
        if n==7:  # interior props + lantern glow following ليمون
            lx,_,_,_,_=track(tracks["ليمون"],t)
            lantern(d,lx+90,560,1.2)
            d.rectangle([300,520,430,545],fill=(90,60,35,255)); d.rectangle([315,545,335,650],fill=(70,45,25,255)); d.rectangle([395,545,415,650],fill=(70,45,25,255))
            d.rounded_rectangle([560,585,650,640],6,fill=(150,40,50,255))
            if t>L[5]["start"]+2.2:  # door opens: light burst
                p=smooth((t-L[5]["start"]-2.2)/.8)
                d.ellipse([1010-190*p,430-190*p,1010+190*p,430+190*p],fill=(255,230,160,int(150*p)))
        if n==8 and t<3:
            d.ellipse([820,240,1200,620],fill=(255,230,160,int(90*(1-t/3))))
        if n==1:
            fx=track(tracks["فلفل"],t)[0]
            if t<L[1]["start"]-1.7:
                pass  # فلفل hasn't entered yet
            elif t<L[1]["start"]-.45:
                basket(d,fx-85,560)  # carried in his wing
            elif t<L[1]["start"]:
                pp=smooth((t-(L[1]["start"]-.45))/.45)
                basket(d,fx-85+(685-(fx-85))*pp,560+38*pp)  # puts it down
            else:
                basket(d,685,598)  # stays on the ground; بندق counts from it
            sx2=track(tracks["سمسم"],t)[0]
            if t>=L[3]["start"]-1.7:
                lantern(d,sx2+82,568,.9)  # سمسم carries the lantern in
        if n==9: lantern(d,545,600,1.1)
        if n==2:
            lx,_,_,_,_=track(tracks["ليمون"],t); mx,_,_,_,_=track(tracks["مشمش"],t)
            if t<L[5]["start"]: watermelon(d,lx+105,585,78)
            else: watermelon(d,mx+120,575,78)
        if n==8 and t>=L[5]["start"]: watermelon(d,700,600,72)
        cur=None
        for l in L:
            if l["start"]<=t<l["start"]+l["audio_dur"]+.45: cur=l
        order=sorted(tracks.items(),key=lambda kv:track(kv[1],t)[1])
        for name,keys in order:
            x,ground,mode,scale,dx=track(keys,t)
            if x<-140 or x>W+140: continue
            h=CHARS[name][1]*scale; moving=abs(dx)>30
            bob=math.sin(t*2.4+hash(name)%7)*2
            if mode=="fly":
                if abs(dx)<90:  # hovering in place: face the kids
                    pose=8; flip=False; y=ground-h+math.sin(t*2.2)*10
                else:
                    pose=FLY[int(t*6)%len(FLY)]; y=ground-h+math.sin(t*2.2)*12; flip=dx>20
            elif moving or mode in ("walk","push"):
                pose=WALK[int(t*6)%len(WALK)]; y=ground-h-abs(math.sin(t*6))*4; flip=dx>0
                if mode=="push": x+=math.sin(t*16)*3
            elif mode=="dance":
                pose=WALK[int(t*6)%len(WALK)]; y=ground-h-abs(math.sin(t*6+hash(name)%5))*26; flip=x<640
            else:
                pose=8; y=ground-h; flip=False  # stopped: front-facing to the kids/camera, still
            speaking = bool(cur and cur["speaker"]==name and t<cur["start"]+cur["audio_dur"])
            if speaking and mode in ("idle","fly"):
                pose=8; flip=False  # speaker looks at the CAMERA/kids
                x+=math.sin(t*1.8)*4; y+=math.sin(t*2.6)*3  # gentle natural movement
            elif cur and mode=="idle":
                pose=8; flip=False  # listeners still, also facing camera/kids
            if n==7 and name=="ليمون" and t>L[5]["start"]:  # count jumps
                y-=abs(math.sin((t-L[5]["start"])*4.2))*28
            # shadow
            sw=h*.55; ov=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(ov).ellipse([x-sw/2,ground-12,x+sw/2,ground+10],fill=(0,60,0,70)); img.alpha_composite(ov)
            sp=sprite(name,pose,flip,h)
            img.alpha_composite(sp,(int(x-sp.width/2),int(y)))
            if speaking:
                # mouth open/close synced to speech timing (gentle, ~5Hz)
                MOUTH={"مشمش":(.50,.285),"بندق":(.50,.455),"سمسم":(.50,.40),"فلفل":(.50,.52),"ليمون":(.78,.34)}
                fx,fy=MOUTH[name]
                if flip: fx=1-fx
                mx=x-sp.width/2+fx*sp.width; my=y+fy*h
                open_amt=max(0.0,math.sin(t*30))  # opens/closes while talking
                if open_amt>.25:
                    mw=h*.055; mh=h*.045*open_amt
                    md=ImageDraw.Draw(img,"RGBA")
                    md.ellipse([mx-mw/2,my-mh/2,mx+mw/2,my+mh/2],fill=(120,40,45,235))
        d=ImageDraw.Draw(img,"RGBA")
        if t<1.3:
            a=int(255*(1-smooth((t-.5)/.8))) if t>.5 else 255
            d.rounded_rectangle([W/2-260,42,W/2+260,132],36,fill=(20,70,35,int(a*.55)))
            d.text((W/2,87),f"مشهد {ar[n-1] if n<10 else '١٠'}",font=font_title,fill=(255,248,220,a),anchor="mm",direction="rtl",language="ar",stroke_width=2,stroke_fill=(20,70,35,a))
        if cur:
            bar=92; d.rounded_rectangle([60,H-bar-26,W-60,H-26],28,fill=(10,30,18,185))
            name=cur["speaker"]; tw=d.textlength(name,font=font_name); pw=tw+44
            d.rounded_rectangle([W-84-pw,H-bar-12,W-84,H-bar+40],26,fill=CHARS[name][2]+(255,))
            d.text((W-84-pw/2,H-bar+14),name,font=font_name,fill=(255,255,255,255),anchor="mm",direction="rtl",language="ar")
            tx=(60+(W-100-pw))/2+20
            fs=font_sub if len(cur["text"])<46 else ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf",32)
            d.multiline_text((tx,H-26-bar/2),cur["text"],font=fs,fill=(255,255,255,255),anchor="mm",align="center",direction="rtl",language="ar",spacing=6,stroke_width=1,stroke_fill=(0,0,0,160))
        proc.stdin.write(img.convert("RGB").tobytes())
    proc.stdin.close(); proc.wait()
    print(n,"rc",proc.returncode,out,os.path.getsize(out),flush=True)

if __name__=="__main__":
    scenes=[int(a) for a in sys.argv[1:]] or list(range(1,11))
    for n in scenes: render(n)
