import subprocess, os
BASE = os.path.expanduser("~/workspace/shillat-alghaba/scenes-build/scene08/audio")
os.makedirs(BASE, exist_ok=True)
jobs = [
    ('line1.mp3', 'avocado_v2:MAI_03', 104, 'انت عملتها!'),
    ('line2.mp3', 'avocado_v2:vdc_11859', 120, 'انت أسرع مني! أنا مش مصدق!'),
    ('line3.mp3', 'avocado_v2:NoSugar', 90, 'أنا كنت خايف... وانت دخلت لوحدك.'),
    ('line4.mp3', 'avocado_v2:TruthTeller', 84, 'البطل.'),
    ('line5.mp3', 'avocado_v2:vdc_16748', 106, 'أنا لسه صغير!'),
    ('line6.mp3', 'avocado_v2:MAI_03', 100, 'خد، دي أكبر بطيخة.'),
    ('line7.mp3', 'avocado_v2:vdc_16748', 104, 'أنا صغير... بس بطني كبيرة!'),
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
