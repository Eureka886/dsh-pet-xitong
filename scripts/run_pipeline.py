"""沙盒兼容驱动：顺序(单进程)执行 step01~step04 素材链,替代各脚本的 ProcessPoolExecutor。

用法: python run_pipeline.py <step01|step02|step03|step04>
在 scripts/ 目录下运行。Windows 沙盒里 ProcessPoolExecutor 的命名管道被拒,
故本驱动直接循环调用各模块的 _process_one,逻辑与原脚本完全一致。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

STEP = sys.argv[1] if len(sys.argv) > 1 else ""


def loop(module_name: str, pattern: str = "*.mp4") -> None:
    mod = __import__(module_name)
    mod.OUT.mkdir(exist_ok=True)
    videos = sorted(mod.SRC.glob(pattern))
    assert videos, f"No files ({pattern}) found in {mod.SRC}"
    total = len(videos)
    for i, v in enumerate(videos, 1):
        result = mod._process_one(v)
        if isinstance(result, tuple) and len(result) == 4:
            # encode_thumbs: (name, src_size, out_size, skipped)
            name, src_size, out_size, skipped = result
            status = "SKIP" if skipped else f"{src_size/1e6:.1f}MB -> {out_size/1e6:.1f}MB"
            print(f"[{i}/{total}] {name} {status}", flush=True)
        else:
            name, status = result
            print(f"[{i}/{total}] {name} {status}", flush=True)


if __name__ == "__main__":
    if STEP == "step01":
        loop("watermark_step01")
    elif STEP == "step02":
        loop("chroma_step02")
    elif STEP == "step03":
        loop("normalize_step03", "*.webm")
    elif STEP == "step04":
        loop("encode_thumbs", "*.webm")
    else:
        raise SystemExit("usage: python run_pipeline.py <step01|step02|step03|step04>")
