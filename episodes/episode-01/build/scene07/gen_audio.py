import subprocess, os
BASE = os.path.expanduser("~/workspace/shillat-alghaba/scenes-build/scene07/audio")
os.makedirs(BASE, exist_ok=True)
jobs = [
    ('line1.mp3', 'avocado_v2:vdc_16748', 108, 'أنا جوه!'),
    ('line2.mp3', 'avocado_v2:MAI_03', 98, 'تمام؟'),
    ('line3.mp3', 'avocado_v2:vdc_16748', 94, 'أنا... تمام.'),
    ('line4.mp3', 'avocado_v2:vdc_16748', 100, 'الشجرة... الحيطة... الكرسي... الباب!'),
    ('line5.mp3', 'avocado_v2:vdc_16748', 96, 'قريب... بس مش قادر.'),
    ('line6.mp3', 'avocado_v2:vdc_16748', 102, 'واحد... اتنين... تلاتة!'),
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
