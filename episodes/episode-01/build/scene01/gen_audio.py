import subprocess, os
BASE = os.path.expanduser("~/workspace/shillat-alghaba/scene1-build/audio")
os.makedirs(BASE, exist_ok=True)
jobs = [
    # filename, voice, speed, text
    ("g1.mp3", "avocado_v2:MAI_03", 104, "شلة الغابة، شلة الغابة، خمسة أصحاب تحت الشجرة، يلا نلعب، يلا نحكي، حكاية جديدة كل يوم!"),
    ("g2.mp3", "avocado_v2:MAI_01", 102, "شلة الغابة، شلة الغابة، خمسة أصحاب تحت الشجرة، يلا نلعب، يلا نحكي، حكاية جديدة كل يوم!"),
    ("g3.mp3", "avocado_v2:lumi", 106, "شلة الغابة، شلة الغابة، خمسة أصحاب تحت الشجرة، يلا نلعب، يلا نحكي، حكاية جديدة كل يوم!"),
    ("line2.mp3", "avocado_v2:MAI_03", 100, "صباح الخير يا شلة! النهاردة ليلة الحكايات."),
    ("line3.mp3", "avocado_v2:vdc_11859", 118, "وأنا جبت الفاكهة كلها! في ثانية."),
    ("line4.mp3", "avocado_v2:NoSugar", 92, "أنا عدّيتهم. تلاتين حبة. أنا متأكد."),
    ("line5.mp3", "avocado_v2:TruthTeller", 86, "وأنا جهزت الفانوس."),
    ("line6.mp3", "avocado_v2:vdc_16748", 100, "وأنا... أنا هعمل إيه؟"),
]
for name, voice, speed, text in jobs:
    out = os.path.join(BASE, name)
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        print("skip", name); continue
    r = subprocess.run(["/opt/hatch/bin/tts", "speak", "--language", "ar", "--voice", voice,
                        "--speed", str(speed), "--output", out, "--text-stdin"],
                       input=text.encode(), capture_output=True)
    print(name, r.stdout.decode().strip(), r.stderr.decode().strip()[:200])
    assert r.returncode == 0, name
print("done")
