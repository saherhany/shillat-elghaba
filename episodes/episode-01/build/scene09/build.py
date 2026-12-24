
import os, subprocess, math, wave, struct, json
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.expanduser("~/workspace/shillat-alghaba/scenes-build/scene09")
AUD = os.path.join(ROOT, "audio")
ANCHOR = os.path.join(ROOT, "anchor.jpg")
OUT = os.path.expanduser("~/workspace/shillat-alghaba/scenes/scene09.mp4")
TITLE = "مشهد ٩"
MUSIC_VOL = 0.26
NOTE_LEN = 0.5
CHORUS_FIRST = False
W, H, FPS = 1280, 720, 24
INTRO = 0.5

lines = [{'speaker': 'سمسم', 'color': (160, 110, 60), 'text': 'النهاردة الحكاية عن... واحد صغير.', 'crop': (1280, 1400, 640), 'pause': 0.7, 'pitch': 0.92}, {'speaker': 'ليمون', 'color': (212, 172, 13), 'text': 'ليه الحكايات كلها عن الصغيرين؟', 'crop': (1080, 920, 700), 'pause': 0.6, 'pitch': 1.25}, {'speaker': 'مشمش', 'color': (230, 126, 34), 'text': 'تعالى هنا. أقعد في النص.', 'crop': (1200, 760, 640), 'pause': 0.6, 'pitch': 1.0}, {'speaker': 'سمسم', 'color': (160, 110, 60), 'text': 'كان يا ما كان...', 'crop': (1220, 1420, 650), 'pause': 0.8, 'pitch': 0.92}, {'speaker': 'ليمون', 'color': (212, 172, 13), 'text': 'في غابة كبيرة؟', 'crop': (1040, 900, 710), 'pause': 0.5, 'pitch': 1.25}, {'speaker': 'سمسم', 'color': (160, 110, 60), 'text': 'أيوه. في غابة كبيرة.', 'crop': (1240, 1380, 640), 'pause': 0.5, 'pitch': 0.92}, {'speaker': 'ليمون', 'color': (212, 172, 13), 'text': 'وفيها شجرة كبيرة؟', 'crop': (1060, 940, 700), 'pause': 0.5, 'pitch': 1.25}, {'speaker': 'سمسم', 'color': (160, 110, 60), 'text': 'وفيها شجرة كبيرة... وفيها شلة.', 'crop': (1300, 1360, 630), 'pause': 0.6, 'pitch': 0.92}, {'speaker': 'ليمون', 'color': (212, 172, 13), 'text': 'وفيها واحد صغير؟', 'crop': (1020, 910, 720), 'pause': 0.6, 'pitch': 1.25}, {'speaker': 'سمسم', 'color': (160, 110, 60), 'text': 'وفيها واحد صغير... وهو اللي فتح الباب.', 'crop': (1500, 1200, 620), 'pause': 1.6, 'pitch': 0.92}]

def dur(path):
    r = subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",path],capture_output=True,text=True)
    return float(r.stdout.strip())

def run(cmd):
    r = subprocess.run(cmd,capture_output=True,text=True)
    if r.returncode != 0:
        print(r.stderr[-3000:]); raise SystemExit("ffmpeg failed")
    return r

os.makedirs(os.path.join(ROOT,"frames"), exist_ok=True)
os.makedirs(os.path.dirname(OUT), exist_ok=True)

for i,l in enumerate(lines,1):
    if CHORUS_FIRST and i == 1:
        run(["ffmpeg","-y","-v","error",
             "-i",f"{AUD}/g1.mp3","-i",f"{AUD}/g2.mp3","-i",f"{AUD}/g3.mp3",
             "-filter_complex",
             "[0]rubberband=pitch=1.0,aresample=48000,volume=0.55[a];"
             "[1]rubberband=pitch=1.12,aresample=48000,adelay=90|90,volume=0.5[b];"
             "[2]rubberband=pitch=1.22,aresample=48000,adelay=180|180,volume=0.45[c];"
             "[a][b][c]amix=inputs=3:normalize=0,alimiter=limit=0.95[out]",
             "-map","[out]",f"{AUD}/line1_p.wav"])
    else:
        run(["ffmpeg","-y","-v","error","-i",f"{AUD}/line{i}.mp3","-af",f"rubberband=pitch={l['pitch']},aresample=48000",f"{AUD}/line{i}_p.wav"])

seg_files=[f"{AUD}/line{i}_p.wav" for i in range(1,len(lines)+1)]
t=INTRO
for i,f in enumerate(seg_files):
    d=dur(f); lines[i]["audio_dur"]=d; lines[i]["start"]=t; lines[i]["seg_dur"]=d+lines[i]["pause"]; t+=lines[i]["seg_dur"]
TOTAL=t
print("total",TOTAL,[(l["speaker"],round(l["start"],2),round(l["audio_dur"],2)) for l in lines])

sr=48000
chords=[[261.63,329.63,392.0,523.25],[196.0,246.94,293.66,392.0],[220.0,261.63,329.63,440.0],[174.61,220.0,261.63,349.23]]
music_path=f"{AUD}/music.wav"
with wave.open(music_path,"wb") as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
    frames=bytearray(); note_len=NOTE_LEN; n_notes=int(TOTAL/note_len)+2
    samples=[0.0]*int(TOTAL*sr)
    for n in range(n_notes):
        chord=chords[(n//4)%4]; freq=chord[n%4]*2; start=int(n*note_len*sr)
        for i in range(int(0.55*sr)):
            idx=start+i
            if idx>=len(samples): break
            tt=i/sr; samples[idx]+=0.16*math.exp(-tt*6)*(math.sin(2*math.pi*freq*tt)+0.35*math.sin(4*math.pi*freq*tt))
        if n%4==0:
            bf=chord[0]/2
            for i in range(int(1.4*sr)):
                idx=start+i
                if idx>=len(samples): break
                tt=i/sr; samples[idx]+=0.10*math.exp(-tt*2.2)*math.sin(2*math.pi*bf*tt)
    for i,s in enumerate(samples):
        fade=min(1.0,i/(0.5*sr),(len(samples)-i)/(1.2*sr))
        frames+=struct.pack("<h",int(max(-1.0,min(1.0,s*fade))*32767))
    wf.writeframes(bytes(frames))

inputs,filters=[],[]
for i,f in enumerate(seg_files):
    inputs+=["-i",f]; ms=int(lines[i]["start"]*1000)
    filters.append(f"[{i}]adelay={ms}|{ms},volume=1.0[v{i}]")
inputs+=["-i",music_path]
filters.append(f"[{len(seg_files)}]volume={MUSIC_VOL}[mus]")
mix_in="".join(f"[v{i}]" for i in range(len(seg_files)))+"[mus]"
filters.append(f"{mix_in}amix=inputs={len(seg_files)+1}:normalize=0:duration=longest,alimiter=limit=0.95,atrim=0:{TOTAL:.3f},loudnorm=I=-16:TP=-1.5:LRA=11[aout]")
run(["ffmpeg","-y","-v","error"]+inputs+["-filter_complex",";".join(filters),"-map","[aout]","-ar","48000","-ac","2",f"{AUD}/mix.wav"])

anchor=Image.open(ANCHOR).convert("RGB")
assert anchor.size==(1920,1080), anchor.size
font_name=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf",34)
font_sub=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf",40)
font_title=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf",54)

def smooth(x):
    x=max(0.0,min(1.0,x)); return x*x*(3-2*x)

def crop_at(time):
    if time<INTRO:
        p=smooth(time/INTRO); return 1920-80*p,960,560
    idx=max(i for i,l in enumerate(lines) if time>=l["start"]-0.001)
    cur=lines[idx]["crop"]
    prev=(1840,960,560) if idx==0 else lines[idx-1]["crop"]
    p=smooth((time-lines[idx]["start"])/0.7)
    w=prev[0]+(cur[0]-prev[0])*p; cx=prev[1]+(cur[1]-prev[1])*p; cy=prev[2]+(cur[2]-prev[2])*p
    seg_t=time-lines[idx]["start"]
    w*=1-0.035*min(1.0,seg_t/max(1.0,lines[idx]["seg_dur"]))
    cy+=6*math.sin(time*2.2)
    return w,cx,cy

def frame_at(time):
    w,cx,cy=crop_at(time); h=w*9/16
    x0=max(0,min(1920-w,cx-w/2)); y0=max(0,min(1080-h,cy-h/2))
    img=anchor.crop((int(x0),int(y0),int(x0+w),int(y0+h))).resize((W,H),Image.LANCZOS)
    overlay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(overlay)
    if time<INTRO+0.8:
        a=int(255*(1-smooth((time-INTRO)/0.8))) if time>INTRO else 255
        d.rounded_rectangle([W/2-260,42,W/2+260,132],36,fill=(20,70,35,int(a*0.55)))
        d.text((W/2,87),TITLE,font=font_title,fill=(255,248,220,a),anchor="mm",direction="rtl",language="ar",stroke_width=2,stroke_fill=(20,70,35,a))
    if time>=INTRO:
        idx=max(i for i,l in enumerate(lines) if time>=l["start"]-0.001); l=lines[idx]
        bar_h=118 if "\n" in l["text"] else 92
        d.rounded_rectangle([60,H-bar_h-26,W-60,H-26],28,fill=(10,30,18,185))
        name=l["speaker"]; tw=d.textlength(name,font=font_name); pill_w=tw+44
        d.rounded_rectangle([W-84-pill_w,H-bar_h-26+14,W-84,H-bar_h-26+66],26,fill=tuple(l["color"])+(255,))
        d.text((W-84-pill_w/2,H-bar_h-26+40),name,font=font_name,fill=(255,255,255,255),anchor="mm",direction="rtl",language="ar")
        tx=(60+(W-100-pill_w))/2+20
        d.multiline_text((tx,H-26-bar_h/2),l["text"],font=font_sub,fill=(255,255,255,255),anchor="mm",align="center",direction="rtl",language="ar",spacing=6,stroke_width=1,stroke_fill=(0,0,0,160))
    return Image.alpha_composite(img.convert("RGBA"),overlay).convert("RGB")

proc=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"{AUD}/mix.wav","-c:v","libx264","-pix_fmt","yuv420p","-preset","veryfast","-crf","20","-c:a","aac","-b:a","160k","-ar","48000","-ac","2","-t",f"{TOTAL:.3f}","-movflags","+faststart",OUT],stdin=subprocess.PIPE)
for i in range(int(TOTAL*FPS)):
    proc.stdin.write(frame_at(i/FPS).tobytes())
proc.stdin.close(); proc.wait()
print("rc",proc.returncode,"out",OUT,os.path.getsize(OUT))
with open(os.path.join(ROOT,"timing.json"),"w") as f:
    json.dump({"total":TOTAL,"lines":[{k:l[k] for k in ("speaker","start","audio_dur","text")} for l in lines]},f,ensure_ascii=False,indent=1)
for tt in [1.0, TOTAL*0.45, TOTAL-1.2]:
    frame_at(tt).save(os.path.join(ROOT,"frames",f"f{tt:.1f}.jpg"),quality=90)
