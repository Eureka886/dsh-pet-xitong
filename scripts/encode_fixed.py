"""step03_fixed -> 640x360 播放变体(与 encode_thumbs.py 同参数)。"""
import subprocess, os, shutil

FF = r"C:\Users\24805\Desktop\switch\dsh-pet\.tools\ffmpeg-9.0.1-essentials_build\bin\ffmpeg.exe"
SRC = r"C:\Users\24805\Desktop\switch\dsh-pet\step03_fixed"
TMP = r"C:\Users\24805\Desktop\switch\dsh-pet\step04_ascii"
OUT = r"C:\Users\24805\Desktop\switch\dsh-pet\step04_fixed"
os.makedirs(TMP, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

ascii_names = {"睡觉-开始": "sleep-start", "睡觉-循环": "sleep-loop", "睡觉-起来": "sleep-end"}
for cn, en in ascii_names.items():
    src = os.path.join(SRC, cn + ".webm")
    tmp = os.path.join(TMP, en + ".webm")
    shutil.copy(src, tmp)
    cmd = [FF, "-y", "-v", "error", "-c:v", "libvpx-vp9", "-i", tmp,
           "-vf", "scale=640:360,format=yuva420p", "-c:v", "libvpx-vp9",
           "-crf", "40", "-b:v", "0", "-row-mt", "1", "-r", "24", "-an",
           os.path.join(OUT, cn + ".webm")]
    subprocess.run(cmd, check=True)
    print("OK", cn, "{:.2f} MB".format(os.path.getsize(os.path.join(OUT, cn + ".webm")) / 1048576))
print("完成 -> step04_fixed/")
