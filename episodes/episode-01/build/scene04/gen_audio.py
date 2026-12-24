import subprocess, os
BASE = os.path.expanduser("~/workspace/shillat-alghaba/scenes-build/scene04/audio")
os.makedirs(BASE, exist_ok=True)
jobs = [
    ("line1.mp3", "avocado_v2:MAI_03", 108, 'الباب! الباب قفل!'),
    ("line2.mp3", "avocado_v2:vdc_11859", 118, 'كل حاجة جوه! الفاكهة! والكتاب!'),
    ("line3.mp3", "avocado_v2:NoSugar", 90, 'والفانوس... والشمس بتروح.'),
    ("line4.mp3", "avocado_v2:TruthTeller", 86, 'قافل.'),
    ("line5.mp3", "avocado_v2:MAI_03", 100, 'مفيش مشكلة. أنا هفتحه.'),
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
