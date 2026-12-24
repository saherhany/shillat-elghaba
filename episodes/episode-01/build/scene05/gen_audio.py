# NOTE: line4 TTS input is diacritized (same words) because plain text was rejected by TTS language check; subtitle in build.py keeps exact script text.
import subprocess, os
BASE = os.path.expanduser("~/workspace/shillat-alghaba/scenes-build/scene05/audio")
os.makedirs(BASE, exist_ok=True)
jobs = [('line1.mp3', 'avocado_v2:MAI_03', 94, 'أوف. أنا مش فاهم.'), ('line2.mp3', 'avocado_v2:vdc_11859', 118, 'أنا كنت قريب أوي!'), ('line3.mp3', 'avocado_v2:NoSugar', 92, 'لازم نفكر. لو دفعناها لفوق؟'), ('line4.mp3', 'avocado_v2:NoSugar', 94, 'لَوْ شَدِّينَاهَا؟'), ('line5.mp3', 'avocado_v2:NoSugar', 88, 'أنا خايف. أنا مش بحب الحاجات المقفولة.'), ('line6.mp3', 'avocado_v2:MAI_03', 96, 'يا ليمون، ابعد شوية. انت صغير، ممكن نتعبك.')]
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
