"""睡觉三段专用归一化:以待机呼吸的站立高度为统一基准(1.46缩放),修正尺寸跳变。

与 normalize_step03.py 同一套画布/对齐逻辑,但缩放系数不按各段首尾帧自动测量,
而是复用与待机呼吸相同的比例(源站立高度617px -> 目标900px = 1.4587)。
脚底对齐与水平居中仍按各段首尾帧实测(睡姿也要落地对齐)。
"""
import subprocess, os, shutil
import numpy as np

FF = r"C:\Users\24805\Desktop\switch\dsh-pet\.tools\ffmpeg-9.0.1-essentials_build\bin\ffmpeg.exe"
FFPROBE = r"C:\Users\24805\Desktop\switch\dsh-pet\.tools\ffmpeg-9.0.1-essentials_build\bin\ffprobe.exe"
SRC = r"C:\Users\24805\Desktop\switch\dsh-pet\step02"
OUT = r"C:\Users\24805\Desktop\switch\dsh-pet\step03_fixed"
CANVAS_W, CANVAS_H = 2160, 1215
FEET_Y = CANVAS_H - 100
SRC_W, SRC_H, FPS = 1280, 720, 24

# 与待机呼吸相同的缩放:源站立617px -> 900px
SCALE = 900.0 / 617.0
print("统一缩放系数: %.6f" % SCALE)

def read_alpha(path, seek=None, n=5):
    cmd = [FF, "-v", "error", "-c:v", "libvpx-vp9"]
    if seek: cmd += ["-sseof", str(seek)]
    cmd += ["-i", path, "-vf", "alphaextract", "-frames:v", str(n),
            "-f", "rawvideo", "-pix_fmt", "gray", "-"]
    r = subprocess.run(cmd, capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.uint8).reshape(-1, 720, 1280)

def measure_ref(video):
    """首尾帧测参考点:水平中位数中心 + 最低点(脚底/身体最低处)"""
    alphas = list(read_alpha(video, n=5)) + list(read_alpha(video, seek=-0.2, n=5))
    med_xs, max_ys = [], []
    for a in alphas:
        ys, xs = np.where(a > 10)
        if len(xs) == 0: continue
        med_xs.append(float(np.median(xs)))
        max_ys.append(int(ys.max()))
    return sum(med_xs)/len(med_xs), sum(max_ys)/len(max_ys)

os.makedirs(OUT, exist_ok=True)
# step02 里还是拼音名(素材链中间产物未改名),直接用拼音源,复制成 ASCII 临时名绕开 ffmpeg 编码问题
TMPDIR = r"C:\Users\24805\Desktop\switch\dsh-pet\step02_ascii"
os.makedirs(TMPDIR, exist_ok=True)
ascii_names = {"睡觉-开始": ("06-shuijiao-kaishi", "sleep-start"),
               "睡觉-循环": ("07-shuijiao-xunhuan", "sleep-loop"),
               "睡觉-起来": ("08-shuijiao-qilai", "sleep-end")}
for cn, (srcname, en) in ascii_names.items():
    shutil.copy(os.path.join(SRC, srcname + ".webm"), os.path.join(TMPDIR, en + ".webm"))
for n in ["睡觉-开始", "睡觉-循环", "睡觉-起来"]:
    src = os.path.join(TMPDIR, ascii_names[n][1] + ".webm")
    dst = os.path.join(OUT, n + ".webm")
    cx, max_y = measure_ref(src)
    scaled_w = int(SRC_W * SCALE) // 2 * 2
    scaled_h = int(SRC_H * SCALE) // 2 * 2
    overlay_x = CANVAS_W / 2 - cx * SCALE
    overlay_y = FEET_Y - max_y * SCALE
    fc = ("color=c=black@0:s=%dx%d:r=%d[bg];"
          "[0:v]scale=%d:%d[sc];"
          "[bg][sc]overlay=%.1f:%.1f:shortest=1,format=yuva420p[v]"
          % (CANVAS_W, CANVAS_H, FPS, scaled_w, scaled_h, overlay_x, overlay_y))
    cmd = [FF, "-y", "-v", "error", "-c:v", "libvpx-vp9", "-i", src,
           "-filter_complex", fc, "-map", "[v]", "-c:v", "libvpx-vp9",
           "-crf", "18", "-b:v", "0", "-row-mt", "1", "-r", str(FPS), "-an", dst]
    subprocess.run(cmd, check=True)
    print("OK %-10s cx=%.0f max_y=%.0f overlay=(%.0f,%.0f)" % (n, cx, max_y, overlay_x, overlay_y))
print("完成 -> step03_fixed/")
