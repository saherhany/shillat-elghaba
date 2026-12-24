import subprocess, os
BASE = os.path.expanduser("~/workspace/shillat-alghaba/scenes-build/scene06/audio")
os.makedirs(BASE, exist_ok=True)
jobs = [('line1.mp3', 'avocado_v2:TruthTeller', 82, 'الخرم.'), ('line2.mp3', 'avocado_v2:NoSugar', 92, 'الخرم ده صغير أوي.'), ('line3.mp3', 'avocado_v2:vdc_11859', 118, 'إحنا كلنا أكبر منه!'), ('line4.mp3', 'avocado_v2:TruthTeller', 84, 'مش كلنا.'), ('line5.mp3', 'avocado_v2:MAI_03', 94, 'انت... انت بس اللي تدخل منه.'), ('line6.mp3', 'avocado_v2:vdc_16748', 96, 'جوه ضلمة.'), ('line7.mp3', 'avocado_v2:NoSugar', 90, 'إحنا معاك. إحنا هنا.'), ('line8.mp3', 'avocado_v2:vdc_16748', 100, 'أنا عارف المكان ده. أنا دايماً ببص من هنا.')]
for name, voice, speed, text in jobs:
    out = os.path.join(BASE, name)
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        print("skip", name); continue
    r = subprocess.run(["/opt/hatch/bin/tts", "speak", "--language", "ar", "--voice", voice,
                        "--speed", str(speed), "--output", out, "--text-stdin"],
                       input=text.encode(), capture_output=True)
    print(name, r.returncode, r.stdout.decode().strip()[:120], r.stderr.decode().strip()[:200])
    assert r.returncode == 0, name
print("done")
