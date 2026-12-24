import subprocess, os
BASE = os.path.expanduser("~/workspace/proactivity/shillat-scene2/audio")
os.makedirs(BASE, exist_ok=True)
jobs = [
    ("line1.mp3", "avocado_v2:MAI_03", 100, "يلا، كل حاجة جوه. البطيخة معايا."),
    ("line2.mp3", "avocado_v2:vdc_16748", 104, "أنا هشيل البطيخة! أنا قوي."),
    ("line3.mp3", "avocado_v2:NoSugar", 92, "يا ليمون، دي أكبر منك."),
    ("line4.mp3", "avocado_v2:vdc_16748", 110, "مش مهم!"),
    ("line5.mp3", "avocado_v2:vdc_11859", 118, "هههههه، شوفوا ليمون!"),
    ("line6.mp3", "avocado_v2:MAI_03", 96, "خلاص خلاص، سيبها. انت لسه صغير."),
    ("line7.mp3", "avocado_v2:vdc_16748", 94, "أنا مش لسه صغير... أنا كبرت."),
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
