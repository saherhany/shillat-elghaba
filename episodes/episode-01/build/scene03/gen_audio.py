import subprocess, os
BASE = os.path.expanduser("~/workspace/shillat-alghaba/scenes-build/scene03/audio")
os.makedirs(BASE, exist_ok=True)
jobs = [
    ("line1.mp3", "avocado_v2:vdc_16748", 94, 'أنا أصغر واحد. أصغر واحد خالص.'),
    ("line2.mp3", "avocado_v2:vdc_16748", 98, 'بس أنا بشوف من هنا كل حاجة.'),
    ("line3.mp3", "avocado_v2:NoSugar", 90, 'انت زعلان؟'),
    ("line4.mp3", "avocado_v2:vdc_16748", 92, 'أنا مبعرفش أعمل حاجة.'),
    ("line5.mp3", "avocado_v2:NoSugar", 94, 'لا، انت بتعمل حاجات كتير.'),
    ("line6.mp3", "avocado_v2:vdc_16748", 102, 'زي إيه؟'),
    ("line7.mp3", "avocado_v2:NoSugar", 92, 'زي إنك بتسأل. أنا مش بعرف أسأل زيك.'),
    ("line8.mp3", "avocado_v2:vdc_16748", 96, 'بس السؤال مش شغل.'),
    ("line9.mp3", "avocado_v2:NoSugar", 90, 'مش عارف. بس أنا بحب أسئلتك.'),
]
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
