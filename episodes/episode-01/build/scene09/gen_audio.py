
import subprocess, os
BASE = os.path.expanduser("~/workspace/shillat-alghaba/scenes-build/scene09/audio")
os.makedirs(BASE, exist_ok=True)
jobs = [('line1.mp3', 'avocado_v2:TruthTeller', 84, 'النهاردة الحكاية عن... واحد صغير.'), ('line2.mp3', 'avocado_v2:vdc_16748', 104, 'ليه الحكايات كلها عن الصغيرين؟'), ('line3.mp3', 'avocado_v2:MAI_03', 98, 'تعالى هنا. أقعد في النص.'), ('line4.mp3', 'avocado_v2:TruthTeller', 82, 'كان يا ما كان...'), ('line5.mp3', 'avocado_v2:vdc_16748', 106, 'في غابة كبيرة؟'), ('line6.mp3', 'avocado_v2:TruthTeller', 86, 'أيوه. في غابة كبيرة.'), ('line7.mp3', 'avocado_v2:vdc_16748', 106, 'وفيها شجرة كبيرة؟'), ('line8.mp3', 'avocado_v2:TruthTeller', 86, 'وفيها شجرة كبيرة... وفيها شلة.'), ('line9.mp3', 'avocado_v2:vdc_16748', 102, 'وفيها واحد صغير؟'), ('line10.mp3', 'avocado_v2:TruthTeller', 82, 'وفيها واحد صغير... وهو اللي فتح الباب.')]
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
