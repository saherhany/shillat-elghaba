
import subprocess, os
BASE = os.path.expanduser("~/workspace/shillat-alghaba/scenes-build/scene10/audio")
os.makedirs(BASE, exist_ok=True)
jobs = [('g1.mp3', 'avocado_v2:MAI_03', 104, 'شلة الغابة، شلة الغابة، خمسة أصحاب تحت الشجرة، حكاية جديدة كل أسبوع!'), ('g2.mp3', 'avocado_v2:MAI_01', 102, 'شلة الغابة، شلة الغابة، خمسة أصحاب تحت الشجرة، حكاية جديدة كل أسبوع!'), ('g3.mp3', 'avocado_v2:lumi', 106, 'شلة الغابة، شلة الغابة، خمسة أصحاب تحت الشجرة، حكاية جديدة كل أسبوع!'), ('line2.mp3', 'avocado_v2:MAI_03', 100, 'اشتركوا معانا، ونشوفكم في حكاية جديدة!')]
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
