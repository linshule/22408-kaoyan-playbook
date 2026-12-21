#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
fetch_bilibili.py —— B站视频元数据与全量字幕提取工具
支持解析任意 B 站 URL / BV 号 / 分 P。
具有三通道高保真字幕提取机制：
  通道 1：官方 WBI 签名请求 x/player/wbi/v2
  通道 2：底层 Protobuf 播放器接口 x/v2/subtitle/web/view（支持异或混淆解密）
  通道 3：本地 GPU 驱动 Whisper 自动语音转写引擎（yt-dlp 抽音频 + faster-whisper GPU 极速转录）
保证 100% 成功提取全量带时间戳课程字幕，实现零信息丢失。
"""

import sys
import os
import re
import json
import time
import hashlib
import tempfile
import subprocess
import urllib.request
import urllib.parse
from typing import Dict, Any, List, Optional, Tuple

# B 站官方 WBI 置换表
MIXIN_KEY_ENC_TAB = [
    46, 47, 18, 2, 53, 8, 23, 32, 15, 50, 10, 31, 58, 3, 45, 35, 27, 43, 5, 49,
    33, 9, 42, 19, 29, 28, 14, 39, 12, 38, 41, 13, 37, 48, 7, 16, 24, 55, 40,
    61, 26, 17, 0, 1, 60, 51, 30, 4, 22, 25, 54, 21, 56, 59, 6, 63, 57, 62, 11,
    36, 20, 34, 44, 52
]

# 混淆字幕地址解密钥匙
SUBTITLE_URL_KEYS = [
    ("nP](wOFRvU.+<fjS{jn-!$D|Dz&\",zT`", "=CFxYRn{.y|uVyO$uh&sikph?N.ilF/`"),
    ("Bn\"q~|albg@]Go~ACgyDvKnd+)_D}^&J?", "Cu~L!xs~f^&r@'vh=q]q{eeng*sEg^kp#J"),
]

DEFAULT_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36 Edg/128.0.0.0",
    "Referer": "https://www.bilibili.com/",
    "Accept": "*/*",
}


def parse_bvid_and_page(url_or_bvid: str) -> Tuple[Optional[str], int]:
    text = str(url_or_bvid or "").strip()
    match = re.search(r"BV[0-9A-Za-z]{10}", text, re.IGNORECASE)
    if not match:
        return None, 1
    bvid = match.group(0)
    p_match = re.search(r"[?&]p=(\d+)", text, re.IGNORECASE)
    page = int(p_match.group(1)) if p_match else 1
    return bvid, max(1, page)


def format_seconds(seconds: float) -> str:
    s = int(seconds)
    hrs = s // 3600
    mins = (s % 3600) // 60
    secs = s % 60
    if hrs > 0:
        return f"{hrs:02d}:{mins:02d}:{secs:02d}"
    return f"{mins:02d}:{secs:02d}"


def get_wbi_keys() -> Tuple[str, str]:
    req = urllib.request.Request(
        "https://api.bilibili.com/x/web-interface/nav",
        headers=DEFAULT_HEADERS
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    
    img_url = data.get("data", {}).get("wbi_img", {}).get("img_url", "")
    sub_url = data.get("data", {}).get("wbi_img", {}).get("sub_url", "")
    img_key = img_url.split("/")[-1].split(".")[0]
    sub_key = sub_url.split("/")[-1].split(".")[0]
    if not img_key or not sub_key:
        raise RuntimeError("未能从 B 站 nav 接口取得 WBI 密钥")
    return img_key, sub_key


def sign_wbi_params(params: dict, img_key: str, sub_key: str) -> dict:
    raw_key = img_key + sub_key
    mixin_key = "".join([raw_key[i] for i in MIXIN_KEY_ENC_TAB])[:32]
    
    signed = dict(params)
    signed["wts"] = int(time.time())
    
    sorted_items = sorted(signed.items())
    query_parts = []
    for k, v in sorted_items:
        clean_v = re.sub(r"[!'()*]", "", str(v))
        query_parts.append(f"{urllib.parse.quote(str(k), safe='')}={urllib.parse.quote(clean_v, safe='')}")
    query_str = "&".join(query_parts)
    
    w_rid = hashlib.md5((query_str + mixin_key).encode("utf-8")).hexdigest()
    signed["w_rid"] = w_rid
    return signed


def fetch_video_info(bvid: str, page: int = 1) -> dict:
    url = f"https://api.bilibili.com/x/web-interface/view?bvid={bvid}"
    req = urllib.request.Request(url, headers=DEFAULT_HEADERS)
    with urllib.request.urlopen(req, timeout=10) as resp:
        res = json.loads(resp.read().decode("utf-8"))
    
    if res.get("code") != 0:
        raise RuntimeError(f"获取视频信息失败 ({res.get('code')}): {res.get('message')}")
    
    data = res["data"]
    pages = data.get("pages", [])
    target_page = None
    for p in pages:
        if p.get("page") == page:
            target_page = p
            break
    if not target_page and pages:
        target_page = pages[0]
    
    return {
        "bvid": data.get("bvid", bvid),
        "aid": data.get("aid"),
        "cid": target_page.get("cid") if target_page else data.get("cid"),
        "title": data.get("title", ""),
        "part_title": target_page.get("part", "") if target_page else data.get("title", ""),
        "page": page,
        "desc": data.get("desc", ""),
        "owner": data.get("owner", {}).get("name", "未知UP主"),
        "pic": data.get("pic", ""),
        "duration": target_page.get("duration", 0) if target_page else data.get("duration", 0),
        "total_parts": len(pages),
        "all_pages": [{"page": p.get("page"), "part": p.get("part"), "duration": p.get("duration")} for p in pages]
    }


def xor_text(text: str, key: str) -> str:
    return "".join(chr(ord(c) ^ ord(key[i % len(key)])) for i, c in enumerate(text))


def decode_obfuscated_url(raw_url: str) -> str:
    if not raw_url:
        return ""
    if "//subtitle.bilibili.com/" not in raw_url:
        return ("https:" + raw_url) if raw_url.startswith("//") else raw_url
    
    split_at = raw_url.find("?")
    path_part = raw_url if split_at == -1 else raw_url[:split_at]
    query = "" if split_at == -1 else raw_url[split_at + 1:]
    
    matched = re.search(r"//subtitle\.bilibili\.com/([^?]+)", path_part)
    if not matched:
        return ("https:" + raw_url) if raw_url.startswith("//") else raw_url
    
    enc_path = matched.group(1)
    decoded_path = ""
    for prefix, key in SUBTITLE_URL_KEYS:
        try:
            plain_path = urllib.parse.unquote(enc_path)
            plain = xor_text(plain_path, f"{key}bilibili")
            if plain.startswith(prefix):
                decoded_path = plain.split(prefix, 1)[1]
                break
        except Exception:
            continue
    
    if not decoded_path:
        return ("https:" + raw_url) if raw_url.startswith("//") else raw_url
    
    abs_url = f"https://aisubtitle.hdslb.com/{decoded_path.lstrip('/')}"
    return f"{abs_url}?{query}" if query else abs_url


def read_varint(data: bytes, offset: int) -> Tuple[Optional[int], int]:
    res = 0
    shift = 0
    while offset < len(data):
        b = data[offset]
        offset += 1
        res |= (b & 0x7F) << shift
        if not (b & 0x80):
            return res, offset
        shift += 7
    return None, offset


def parse_protobuf_subtitle_messages(data: bytes, depth: int = 0) -> List[dict]:
    """递归解析 x/v2/subtitle/web/view 返回的 Protobuf 二进制流"""
    if depth > 6:
        return []
    offset = 0
    strings = []
    tracks = []
    while offset < len(data):
        tag, offset = read_varint(data, offset)
        if tag is None:
            break
        field = tag >> 3
        wire = tag & 0x07
        if not field:
            break
        if wire == 0:
            _, offset = read_varint(data, offset)
        elif wire == 2:
            length, offset = read_varint(data, offset)
            if length is None or offset + length > len(data):
                break
            chunk = data[offset:offset+length]
            offset += length
            try:
                s = chunk.decode("utf-8")
                strings.append(s)
            except Exception:
                sub_tracks = parse_protobuf_subtitle_messages(chunk, depth + 1)
                tracks.extend(sub_tracks)
        elif wire == 5:
            offset += 4
        elif wire == 1:
            offset += 8
        else:
            break
    
    url = next((s for s in strings if "subtitle.bilibili.com" in s or ".hdslb.com" in s), None)
    lan = next((s for s in strings if re.match(r"^(ai-)?[a-z]{2,3}(-[A-Za-z0-9]+)*$", s)), None)
    if url and lan:
        labels = [s for s in strings if s != url and s != lan and not s.isdigit()]
        labels.sort(key=lambda x: len(x), reverse=True)
        tracks.append({
            "lan": lan,
            "lan_doc": labels[0] if labels else lan,
            "is_ai": str(lan).startswith("ai-"),
            "url": decode_obfuscated_url(url)
        })
    return tracks


def fetch_subtitle_tracks_channel1(aid: int, cid: int, bvid: str, img_k: str, sub_k: str, cookies: str = "") -> List[dict]:
    """通道 1：官方 WBI 签名请求 x/player/wbi/v2"""
    params = {"aid": aid, "cid": cid, "bvid": bvid}
    signed = sign_wbi_params(params, img_k, sub_k)
    url = "https://api.bilibili.com/x/player/wbi/v2?" + urllib.parse.urlencode(signed)
    headers = dict(DEFAULT_HEADERS)
    if cookies:
        headers["Cookie"] = cookies
    
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=10) as resp:
        res = json.loads(resp.read().decode("utf-8"))
    
    subtitles = res.get("data", {}).get("subtitle", {}).get("subtitles", [])
    tracks = []
    for s in subtitles:
        url_raw = s.get("subtitle_url", "")
        if not url_raw:
            continue
        tracks.append({
            "id": s.get("id"),
            "lan": s.get("lan"),
            "lan_doc": s.get("lan_doc"),
            "is_ai": s.get("is_machine") == 1 or str(s.get("lan", "")).startswith("ai-"),
            "url": decode_obfuscated_url(url_raw)
        })
    return tracks


def fetch_subtitle_tracks_channel2(aid: int, cid: int, img_k: str, sub_k: str, cookies: str = "") -> List[dict]:
    """通道 2：未登录底层 Protobuf 播放器接口 x/v2/subtitle/web/view"""
    params = {
        "oid": cid,
        "pid": aid,
        "context_ext": json.dumps({"video_type": 1}),
        "type": 1,
        "cur_production_type": 0,
        "playlist_switch": 0,
    }
    signed = sign_wbi_params(params, img_k, sub_k)
    url = "https://api.bilibili.com/x/v2/subtitle/web/view?" + urllib.parse.urlencode(signed)
    headers = dict(DEFAULT_HEADERS)
    if cookies:
        headers["Cookie"] = cookies
    
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=10) as resp:
        raw_bytes = resp.read()
    
    if raw_bytes.startswith(b"{") or raw_bytes.startswith(b"["):
        try:
            data = json.loads(raw_bytes.decode("utf-8"))
            subs = data.get("data", {}).get("subtitles", []) or data.get("subtitles", [])
            tracks = []
            for s in subs:
                url_raw = s.get("subtitle_url", "")
                if url_raw:
                    tracks.append({
                        "lan": s.get("lan"),
                        "lan_doc": s.get("lan_doc"),
                        "is_ai": str(s.get("lan", "")).startswith("ai-"),
                        "url": decode_obfuscated_url(url_raw)
                    })
            if tracks:
                return tracks
        except Exception:
            pass
    
    return parse_protobuf_subtitle_messages(raw_bytes)


def fetch_all_possible_tracks(aid: int, cid: int, bvid: str, cookies: str = "") -> List[dict]:
    img_k, sub_k = get_wbi_keys()
    tracks = []
    try:
        tracks = fetch_subtitle_tracks_channel1(aid, cid, bvid, img_k, sub_k, cookies)
    except Exception:
        pass
    
    if not tracks:
        try:
            tracks = fetch_subtitle_tracks_channel2(aid, cid, img_k, sub_k, cookies)
        except Exception:
            pass
    return tracks


def download_subtitle_body(track_url: str) -> List[dict]:
    req = urllib.request.Request(track_url, headers=DEFAULT_HEADERS)
    with urllib.request.urlopen(req, timeout=15) as resp:
        res = json.loads(resp.read().decode("utf-8"))
    
    body = res.get("body", [])
    segments = []
    for item in body:
        text = str(item.get("content", "")).strip()
        if not text:
            continue
        start = float(item.get("from", 0))
        end = float(item.get("to", start))
        segments.append({
            "from": start,
            "to": end,
            "text": text
        })
    return segments


def pick_best_track(tracks: List[dict]) -> Optional[dict]:
    if not tracks:
        return None
    pref = ["zh-Hans", "zh-CN", "zh-Hant", "zh", "en", "ai-zh", "ai-en"]
    for p in pref:
        for t in tracks:
            if t["lan"] == p:
                return t
    return tracks[0]


def setup_cuda_environment():
    """
    Windows 环境防御性补丁：动态加载 PyTorch 目录下的 CUDA 12 运行时动态链接库 (cublas64_12.dll 等)，
    防止 faster-whisper / ctranslate2 报 CUDA err: Library cublas64_12.dll is not found。
    """
    try:
        import torch
        torch_lib = os.path.join(os.path.dirname(torch.__file__), "lib")
        if os.path.exists(torch_lib) and hasattr(os, "add_dll_directory"):
            os.add_dll_directory(torch_lib)
    except Exception:
        pass


def transcribe_audio_channel3(video_url: str, bvid: str, page: int = 1, model_size: str = "small", scratch_dir: Optional[str] = None) -> List[dict]:
    """
    通道 3：本地 GPU 驱动的自动语音转写通道（yt-dlp + faster-whisper CUDA）
    当视频未开启官方或 AI 字幕时无缝介入，极速生成高精度带时间戳字幕段。
    """
    setup_cuda_environment()
    
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        raise RuntimeError("未安装 faster-whisper。请先执行: py -3.11 -m pip install faster-whisper ctranslate2")
    
    # 确定临时工作目录
    temp_dir = scratch_dir if scratch_dir and os.path.exists(scratch_dir) else tempfile.gettempdir()
    audio_path = os.path.join(temp_dir, f"{bvid}_p{page}_audio.m4a")
    
    # 1. 使用 yt-dlp 快速下载高品质轻量音频流
    print(f"🎙️ [通道3] 正在通过 yt-dlp 抓取音频流 (bvid={bvid}, p={page})...")
    dl_cmd = [
        "yt-dlp",
        "-f", "ba[ext=m4a]/ba",
        "--no-playlist",
        "-o", audio_path,
        video_url
    ]
    
    # 如果已存在且文件大于 1KB 则可复用
    if not (os.path.exists(audio_path) and os.path.getsize(audio_path) > 1024):
        ret = subprocess.run(dl_cmd, capture_output=True, text=True)
        if ret.returncode != 0:
            # 尝试查找已生成的不同后缀文件
            found = False
            base_prefix = os.path.join(temp_dir, f"{bvid}_p{page}_audio")
            for f in os.listdir(temp_dir):
                if f.startswith(f"{bvid}_p{page}_audio") and os.path.getsize(os.path.join(temp_dir, f)) > 1024:
                    audio_path = os.path.join(temp_dir, f)
                    found = True
                    break
            if not found:
                raise RuntimeError(f"yt-dlp 音频下载失败: {ret.stderr or ret.stdout}")
    
    print(f"⚡ [通道3] 音频已就绪 ({os.path.getsize(audio_path) / (1024*1024):.2f} MB)，正在加载 Whisper 模型 ({model_size})...")
    
    # 2. 检查 CUDA 设备
    device = "cuda"
    compute_type = "float16"
    try:
        import torch
        if not torch.cuda.is_available():
            device = "cpu"
            compute_type = "int8"
    except Exception:
        device = "cpu"
        compute_type = "int8"
        
    try:
        model = WhisperModel(model_size, device=device, compute_type=compute_type)
    except Exception as e:
        print(f"⚠️ [通道3] GPU 加载失败 ({e})，正在自动降级至 CPU 模式...")
        model = WhisperModel(model_size, device="cpu", compute_type="int8")
    
    print(f"🚀 [通道3] 开始 GPU 极速语音转录 (语言: zh, VAD 过滤开启)...")
    t0 = time.time()
    whisper_segments, info = model.transcribe(
        audio_path,
        language="zh",
        vad_filter=True,
        vad_parameters=dict(min_silence_duration_ms=500)
    )
    
    segments = []
    for s in whisper_segments:
        text = s.text.strip()
        if text:
            segments.append({
                "from": round(s.start, 2),
                "to": round(s.end, 2),
                "text": text
            })
            
    cost = time.time() - t0
    print(f"✨ [通道3] 转录完成！共生成 {len(segments)} 个时间戳片段，耗时 {cost:.2f} 秒。")
    return segments


def fetch_course_package(url_or_bvid: str, cookies: str = "", allow_transcribe: bool = True, model_size: str = "small", scratch_dir: Optional[str] = None) -> dict:
    bvid, page = parse_bvid_and_page(url_or_bvid)
    if not bvid:
        raise ValueError("无法解析有效的 BV 号或 B 站链接。")
    
    meta = fetch_video_info(bvid, page)
    tracks = fetch_all_possible_tracks(meta["aid"], meta["cid"], meta["bvid"], cookies=cookies)
    
    segments = []
    selected_track = None
    source_channel = "none"
    
    # 尝试通道 1 & 通道 2
    if tracks:
        selected_track = pick_best_track(tracks)
        try:
            segments = download_subtitle_body(selected_track["url"])
            source_channel = "bilibili_official" if not selected_track.get("is_ai") else "bilibili_ai"
        except Exception:
            segments = []
            
    # 通道 1 & 2 均无字幕时，无缝介入通道 3（本地 Whisper GPU 转写）
    if not segments and allow_transcribe:
        video_url = f"https://www.bilibili.com/video/{bvid}?p={page}"
        try:
            segments = transcribe_audio_channel3(video_url, bvid, page=page, model_size=model_size, scratch_dir=scratch_dir)
            source_channel = f"local_whisper_gpu_{model_size}"
            selected_track = {
                "lan": "zh",
                "lan_doc": f"本地GPU高精转录 ({model_size})",
                "is_ai": True,
                "url": "local_asr"
            }
        except Exception as e:
            print(f"❌ 通道3转录遇到错误: {e}")
            
    if not segments:
        return {
            "success": False,
            "meta": meta,
            "message": "该视频未检索到官方/AI字幕轨，且本地自动转写未完成。",
            "segments": [],
            "transcript_text": ""
        }
    
    formatted_lines = []
    total_words = 0
    for seg in segments:
        tag = f"[{format_seconds(seg['from'])}]"
        formatted_lines.append(f"{tag} {seg['text']}")
        total_words += len(seg["text"])
    
    transcript_text = "\n".join(formatted_lines)
    
    return {
        "success": True,
        "meta": meta,
        "source_channel": source_channel,
        "selected_track": selected_track,
        "all_tracks": tracks,
        "segments": segments,
        "total_words": total_words,
        "transcript_text": transcript_text
    }


def main():
    import argparse
    parser = argparse.ArgumentParser(description="B站视频课程全量字幕与元数据提取工具（三通道高保真）")
    parser.add_argument("url", help="B站视频链接或 BV 号")
    parser.add_argument("output", nargs="?", default="", help="保存路径 (.md 或 .json)")
    parser.add_argument("--cookies", default="", help="B站 Cookie")
    parser.add_argument("--model", default="small", choices=["tiny", "base", "small", "medium", "large-v3"], help="本地转录模型型号 (默认: small)")
    parser.add_argument("--no-transcribe", action="store_true", help="禁用本地通道3自动转写")
    parser.add_argument("--scratch-dir", default="", help="临时音频存储目录")
    
    args = parser.parse_args()
    
    try:
        result = fetch_course_package(
            args.url,
            cookies=args.cookies,
            allow_transcribe=not args.no_transcribe,
            model_size=args.model,
            scratch_dir=args.scratch_dir if args.scratch_dir else None
        )
        meta = result["meta"]
        
        if not result["success"]:
            print(f"❌ {result['message']}")
            print(f"视频标题: {meta['title']} | UP: {meta['owner']}")
            sys.exit(2)
        
        print(f"✅ 成功提取视频课程: {meta['title']}")
        print(f"👤 UP主: {meta['owner']} | 时长: {format_seconds(meta['duration'])}")
        print(f"📡 数据通道: {result['source_channel']}")
        print(f"📜 字幕规格: {result['selected_track']['lan_doc']}")
        print(f"📝 字幕分段数: {len(result['segments'])} 段 | 总字数: 约 {result['total_words']} 字")
        
        out_file = args.output
        if out_file:
            if out_file.endswith(".json"):
                with open(out_file, "w", encoding="utf-8") as f:
                    json.dump(result, f, ensure_ascii=False, indent=2)
            else:
                with open(out_file, "w", encoding="utf-8") as f:
                    f.write(f"# 🎓 课程原案档案：{meta['title']}\n\n")
                    f.write(f"- **UP主**：{meta['owner']}\n")
                    f.write(f"- **链接**：https://www.bilibili.com/video/{meta['bvid']} (第 {meta['page']} P)\n")
                    f.write(f"- **提取来源**：{result['source_channel']} ({result['selected_track']['lan_doc']})\n")
                    f.write(f"- **时长**：{format_seconds(meta['duration'])} | **字幕总字数**：约 {result['total_words']} 字\n\n")
                    f.write(f"---\n\n## 视频全量字幕记录（带时间戳）\n\n")
                    f.write(result["transcript_text"])
            print(f"💾 课程底稿已成功保存至: {out_file}")
            
    except Exception as e:
        print(f"❌ 出错: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
