#!/usr/bin/env python3
"""豆包 Seed TTS 3.0 语音生成（等价 OpenClaw tts 工具，直连火山引擎语音 API）。

用法:
    python3 scripts/doubao_tts.py -t "要念的台词"
    python3 scripts/doubao_tts.py -t "要念的台词" --out outputs/audios/voice.mp3
    python3 scripts/doubao_tts.py -t "要念的台词" --voice ICL_uranus_female_zh_bingruoshaonv_tob_v3
    python3 scripts/doubao_tts.py -f text.txt

产物默认保存到 <skill>/outputs/audios/。

环境变量（优先从 skill 根目录 .env 读取，已存在的进程环境变量优先）:
    VOLCENGINE_TTS_API_KEY      必填，火山引擎语音 API Key
    VOLCENGINE_TTS_BASE_URL     默认 https://voice.cn-beijing.volces.com
    VOLCENGINE_TTS_RESOURCE_ID  默认 doubao-seed-tts-3.0
    VOLCENGINE_TTS_VOICE        默认音色（speakerVoice）
    VOLCENGINE_TTS_TIMEOUT_MS   默认 30000
"""
import argparse
import base64
import http.client
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_env():
    for p in (ROOT / ".env", Path.cwd() / ".env"):
        if not p.exists():
            continue
        for line in p.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("export "):
                line = line[7:].strip()
            if "=" not in line:
                continue
            k, v = line.split("=", 1)
            k, v = k.strip(), v.strip().strip('"').strip("'")
            if k and k not in os.environ:
                os.environ[k] = v


def env(name, default=None):
    v = os.environ.get(name)
    return v if v not in (None, "") else default


def unique_path(path: Path) -> Path:
    if not path.exists():
        return path
    stem, suffix = path.stem, path.suffix
    i = 1
    while True:
        p = path.with_name(f"{stem}_{i}{suffix}")
        if not p.exists():
            return p
        i += 1


def synth(text, api_key, voice, resource_id, base_url, timeout_s):
    url = (
        base_url.rstrip("/")
        + "/api/v3/text-to-speech/"
        + urllib.parse.quote(voice, safe="")
        + "/streaming"
    )
    payload = json.dumps({"text": text, "model_id": resource_id}, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Connection": "keep-alive",
            "X-Api-Key": api_key,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as r:
            ct = (r.headers.get("Content-Type") or "").lower()
            try:
                raw = r.read()
            except http.client.IncompleteRead as e:
                raise IOError(f"incomplete TTS response {len(e.partial or b'')}/{e.expected} bytes")
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")
        raise SystemExit(f"Doubao TTS HTTP {e.code}: {detail[:600]}")

    if ct.startswith("audio/") or "octet-stream" in ct:
        if not raw:
            raise SystemExit("Doubao TTS 返回空音频")
        return raw

    text_body = raw.decode("utf-8", "replace").strip()
    chunks = []
    for line in text_body.splitlines():
        item = line.strip()
        if not item:
            continue
        if item.startswith("data:"):
            item = item[5:].strip()
        if not item or item == "[DONE]":
            continue
        try:
            obj = json.loads(item)
        except Exception:
            continue
        if obj.get("event") == "error" or obj.get("error"):
            err = obj.get("error")
            msg = (err.get("message") if isinstance(err, dict) else None) or obj.get("message") or item
            raise SystemExit(f"Doubao TTS error: {msg}")
        b64 = obj.get("audio") or obj.get("data") or obj.get("audio_base64")
        if isinstance(b64, str) and b64:
            if b64.startswith("data:") and "," in b64:
                b64 = b64.split(",", 1)[1]
            b64 = "".join(b64.split())
            b64 += "=" * (-len(b64) % 4)
            chunks.append(base64.b64decode(b64))
    if not chunks:
        raise SystemExit(f"Doubao TTS 没有返回音频数据: {text_body[:300]}")
    return b"".join(chunks)


def synth_with_retry(text, api_key, voice, resource_id, base_url, timeout_s):
    last_err = None
    for attempt in range(1, 6):
        try:
            audio = synth(text, api_key, voice, resource_id, base_url, timeout_s)
            print(f"synthesized {len(audio)} bytes, attempt {attempt}", file=sys.stderr)
            return audio
        except (IOError, ConnectionError, TimeoutError, urllib.error.URLError, http.client.HTTPException) as e:
            last_err = e
            print(f"TTS attempt {attempt} failed: {e}; retrying", file=sys.stderr)
            time.sleep(3)
    raise SystemExit(f"Doubao TTS failed after 5 attempts: {last_err}")


def main():
    load_env()
    ap = argparse.ArgumentParser(description="Doubao Seed TTS 3.0 (Volcengine)")
    ap.add_argument("-t", "--text", help="台词的文本（也可用位置参数 / 从 stdin 读）")
    ap.add_argument("text_pos", nargs="?")
    ap.add_argument("-f", "--text-file", help="从文件读取台词")
    ap.add_argument("-o", "--out", help="输出文件或目录（默认 outputs/audios/）")
    ap.add_argument("--voice", help="音色 ID（覆盖环境变量 VOLCENGINE_TTS_VOICE）")
    args = ap.parse_args()

    text = args.text or args.text_pos
    if args.text_file:
        text = Path(args.text_file).read_text(encoding="utf-8")
    if not text and not sys.stdin.isatty():
        text = sys.stdin.read().strip()
    if not text:
        raise SystemExit("缺少台词：用 -t/位置参数/-f/stdin 提供")

    api_key = env("VOLCENGINE_TTS_API_KEY")
    if not api_key:
        raise SystemExit("缺少 VOLCENGINE_TTS_API_KEY（写在 skill 根目录 .env 里）")
    base_url = env("VOLCENGINE_TTS_BASE_URL", "https://voice.cn-beijing.volces.com")
    resource_id = env("VOLCENGINE_TTS_RESOURCE_ID", "doubao-seed-tts-3.0")
    voice = args.voice or env("VOLCENGINE_TTS_VOICE")
    if not voice:
        raise SystemExit("缺少音色：设置 VOLCENGINE_TTS_VOICE 或用 --voice")
    timeout_ms = int(env("VOLCENGINE_TTS_TIMEOUT_MS", "30000"))
    timeout_s = timeout_ms / 1000.0

    audio = synth_with_retry(text, api_key, voice, resource_id, base_url, timeout_s)

    if args.out:
        out = Path(args.out)
        if out.is_dir() or args.out.endswith("/"):
            dest = out / f"doubao_{time.strftime('%Y%m%d_%H%M%S')}.mp3"
        else:
            dest = out
    else:
        dest = ROOT / "outputs" / "audios" / f"doubao_{time.strftime('%Y%m%d_%H%M%S')}.mp3"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest = unique_path(dest)
    dest.write_bytes(audio)
    print(dest)
    print(json.dumps({"saved": str(dest), "bytes": len(audio)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
