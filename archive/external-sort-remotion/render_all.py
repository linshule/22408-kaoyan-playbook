"""
22408 考研数据结构 - 外部排序全知识点精讲动画 (Remotion 自动化极速渲染流水线)
环境：Python 3.11 + Remotion + Chrome + FFmpeg
"""

import os
import sys
import shutil
import subprocess
import argparse
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parent
FFMPEG_PATH = os.environ.get("FFMPEG_PATH") or shutil.which("ffmpeg") or "ffmpeg"
OUT_DIR = WORKSPACE / "out"

SCENES = [
    {"id": "Scene1-Intro", "name": "01_外部排序基本概念与IO绝境", "frames": 720},
    {"id": "Scene2-TwoPassModel", "name": "02_两阶段模型与IO精确核算法则", "frames": 900},
    {"id": "Scene3-LoserTree", "name": "03_败者树内部比较大提速", "frames": 1080},
    {"id": "Scene4-ReplacementSelection", "name": "04_置换选择排序突破内存天花板", "frames": 1080},
    {"id": "Scene5-OptimalMergeTree", "name": "05_最佳归并树与虚段绝杀", "frames": 1080},
    {"id": "Scene6-Outro", "name": "06_外部排序全章知识矩阵与避坑军规", "frames": 720},
]

FULL_COMPOSITION = "ExternalSortFullVideo"

def render_composition(comp_id: str, output_mp4: Path, total_frames: int = None, fps: int = 60):
    seq_dir = OUT_DIR / f"seq_{comp_id}"
    if seq_dir.exists():
        shutil.rmtree(seq_dir)
    seq_dir.mkdir(parents=True, exist_ok=True)
    output_mp4.parent.mkdir(parents=True, exist_ok=True)

    print(f"\n=======================================================")
    print(f"🎬 正在渲染：{comp_id} -> {output_mp4.name}")
    print(f"=======================================================")

    # 1. 运行 Remotion 导出序列帧
    cmd_remotion = [
        "cmd.exe", "/c",
        f"npx remotion render src/index.ts {comp_id} {seq_dir} --sequence --image-format=jpeg --jpeg-quality=95"
    ]
    print(f"🚀 第一步：启动 Chrome 并发渲染序列帧...")
    ret = subprocess.run(cmd_remotion, cwd=WORKSPACE)
    if ret.returncode != 0:
        print(f"❌ 渲染序列帧失败！代码: {ret.returncode}")
        return False

    # 2. 检查输出的文件模式
    files = sorted(seq_dir.glob("element-*.jpeg"))
    if not files:
        print(f"❌ 未在 {seq_dir} 找到导出的帧图片！")
        return False

    first_file = files[0].name
    # 自动识别 element-%02d 或 element-%03d 等
    num_part = first_file.replace("element-", "").replace(".jpeg", "")
    padding = len(num_part)
    pattern = f"element-%0{padding}d.jpeg"

    print(f"✅ 成功生成 {len(files)} 帧图片！准备封装为 60fps MP4...")

    # 3. 使用 FFmpeg 压制 MP4
    cmd_ffmpeg = [
        FFMPEG_PATH,
        "-y",
        "-framerate", str(fps),
        "-i", str(seq_dir / pattern),
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-crf", "18",
        "-preset", "medium",
        str(output_mp4)
    ]
    ret_ffmpeg = subprocess.run(cmd_ffmpeg)
    if ret_ffmpeg.returncode != 0:
        print(f"❌ FFmpeg 压制 MP4 失败！")
        return False

    # 4. 清理临时序列帧
    shutil.rmtree(seq_dir, ignore_errors=True)
    size_mb = output_mp4.stat().st_size / (1024 * 1024)
    print(f"🎉 视频合成成功！输出文件：{output_mp4} (大小: {size_mb:.2f} MB)")
    return True

def main():
    parser = argparse.ArgumentParser(description="外部排序 Remotion 视频快速渲染工具")
    parser.add_argument("--scene", type=str, help="指定渲染单幕 (如 Scene1-Intro 或 1~6)")
    parser.add_argument("--all-scenes", action="store_true", help="分别渲染 6 幕单幕独立视频")
    parser.add_argument("--full", action="store_true", help="渲染完整 93 秒连贯大片")
    args = parser.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    if args.scene:
        target = args.scene
        # 兼容数字 1~6
        if target.isdigit():
            idx = int(target) - 1
            if 0 <= idx < len(SCENES):
                target = SCENES[idx]["id"]
        
        matched = next((s for s in SCENES if s["id"] == target), None)
        if not matched:
            print(f"❌ 未找到对应场景：{target}，可选：{[s['id'] for s in SCENES]}")
            return
        
        out_file = OUT_DIR / f"{matched['name']}.mp4"
        render_composition(matched["id"], out_file, total_frames=matched["frames"])

    elif args.all_scenes:
        for s in SCENES:
            out_file = OUT_DIR / f"{s['name']}.mp4"
            render_composition(s["id"], out_file, total_frames=s["frames"])

    else:
        # 默认或 --full 渲染完整全片
        out_file = OUT_DIR / "22408_数据结构_外部排序全知识点精讲动画.mp4"
        render_composition(FULL_COMPOSITION, out_file, total_frames=5580)

if __name__ == "__main__":
    main()
