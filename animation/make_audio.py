#!/usr/bin/env python3
"""Rebuild scene 1 & 10 audio WITHOUT the group song (user direction:
no group singing/talking together; each character speaks alone in turn).
Scene 1 leaves 1.7s before each line for that character's solo entrance."""
import subprocess, json, os
ROOT=os.path.expanduser("~/workspace/shillat-alghaba")
def dur(p):
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p],text=True))
def build(build_dir,line_files,speakers,texts,entrance,out_prefix,pause=.55):
    lines=[]; t=.4
    for f,sp,tx in zip(line_files,speakers,texts):
        t+=entrance; d=dur(f)
        lines.append(dict(speaker=sp,start=t,audio_dur=d,text=tx)); t+=d+pause
    total=t+1.0
    inputs=[]; filters=[]
    for i,(f,l) in enumerate(zip(line_files,lines)):
        inputs+=["-i",f]; ms=int(l["start"]*1000)
        filters.append(f"[{i}]adelay={ms}|{ms}[v{i}]")
    inputs+=["-stream_loop","-1","-i",f"{build_dir}/audio/music.wav"]
    filters.append(f"[{len(line_files)}]volume=0.25[mus]")
    mix="".join(f"[v{i}]" for i in range(len(line_files)))+"[mus]"
    filters.append(f"{mix}amix=inputs={len(line_files)+1}:normalize=0:duration=longest,alimiter=limit=0.95,atrim=0:{total:.3f},loudnorm=I=-16:TP=-1.5:LRA=11[aout]")
    subprocess.run(["ffmpeg","-y","-v","error"]+inputs+["-filter_complex",";".join(filters),"-map","[aout]","-ar","48000","-ac","2",f"{ROOT}/animation/{out_prefix}_mix.wav"],check=True)
    json.dump({"total":total,"lines":lines},open(f"{ROOT}/animation/{out_prefix}_timing.json","w"),ensure_ascii=False,indent=1)
    print(out_prefix,round(total,2),[(l["speaker"],round(l["start"],2)) for l in lines])
b1=f"{ROOT}/scene1-build"
build(b1,[f"{b1}/audio/line{i}_p.wav" for i in range(2,7)],
 ["مشمش","فلفل","بندق","سمسم","ليمون"],
 ["صباح الخير يا شلة! النهاردة ليلة الحكايات.","وأنا جبت الفاكهة كلها! في ثانية.",
  "أنا عدّيتهم. تلاتين حبة. أنا متأكد.","وأنا جهزت الفانوس.","وأنا... أنا هعمل إيه؟"],
 1.7,"scene01")
b10=f"{ROOT}/scenes-build/scene10"
build(b10,[f"{b10}/audio/line2_p.wav"],["مشمش"],
 ["اشتركوا معانا، ونشوفكم في حكاية جديدة!"],3.0,"scene10")
