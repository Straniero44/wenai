#!/usr/bin/env python3
"""ComfyUI TTS 语音生成（等价 OpenClaw tts 工具，走 ComfyUI 的 voice-qwen 工作流）。

用法:
    python3 scripts/comfy_tts.py -t "要念的台词"
    python3 scripts/comfy_tts.py -t "要念的台词" --out outputs/audios/voice.mp3
    python3 scripts/comfy_tts.py -f text.txt
    cat text.txt | python3 scripts/comfy_tts.py

产物默认保存到 <skill>/outputs/audios/。

环境变量（优先从 skill 根目录 .env 读取，已存在的进程环境变量优先）:
    COMFY_BASE_URL                    默认 http://127.0.0.1:8188
    COMFY_TTS_WORKFLOW                默认 workflows/voice-qwen.json
    COMFY_TTS_PROMPT_NODE_ID          默认 2
    COMFY_TTS_PROMPT_INPUT_NAME       默认 text
    COMFY_TTS_OUTPUT_NODE_ID          默认 3
    COMFY_TIMEOUT_MS                  默认 300000
    COMFY_POLL_INTERVAL_MS            默认 1500
"""
import argparse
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


def http_json(url, data=None, timeout=60):
    body = None if data is None else json.dumps(data).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read()
        return json.loads(raw.decode("utf-8")) if raw.strip() else {}
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")
        raise SystemExit(f"HTTP {e.code} from {url}: {detail[:600]}")


def collect_files(outputs, node_id=None):
    node_keys = [str(node_id)] if node_id else list(outputs.keys())
    files = []
    for nid in node_keys:
        entry = outputs.get(str(nid))
        if not isinstance(entry, dict):
            continue
        for kind in ("audio", "images", "gifs", "videos"):
            bucket = entry.get(kind)
            if isinstance(bucket, list):
                for f in bucket:
                    if isinstance(f, dict) and (f.get("filename") or f.get("name")):
                        files.append(f)
    return files


def download_file(base_url, f, timeout):
    query = urllib.parse.urlencode(
        {
            "filename": f.get("filename") or f.get("name"),
            "subfolder": f.get("subfolder") or "",
            "type": f.get("type") or "output",
        }
    )
    url = f"{base_url}/view?{query}"
    name = f.get("filename") or f.get("name")
    last_err = None
    for attempt in range(1, 9):
        try:
            with urllib.request.urlopen(url, timeout=timeout) as r:
                expected = r.headers.get("Content-Length")
                chunks = []
                while True:
                    chunk = r.read(65536)
                    if not chunk:
                        break
                    chunks.append(chunk)
                data = b"".join(chunks)
            if expected is not None and len(data) != int(expected):
                raise IOError(f"incomplete download {len(data)}/{expected} bytes")
            print(f"downloaded {name} ({len(data)} bytes, attempt {attempt})", file=sys.stderr)
            return data
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")
            raise SystemExit(f"Comfy download failed HTTP {e.code}: {detail[:500]}")
        except Exception as e:
            last_err = e
            print(f"download {name} attempt {attempt} failed: {e}; retrying same file", file=sys.stderr)
            time.sleep(3)
    raise SystemExit(f"Comfy download failed after 8 attempts for {name}: {last_err}")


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


def main():
    load_env()
    ap = argparse.ArgumentParser(description="ComfyUI TTS (voice-qwen workflow)")
    ap.add_argument("-t", "--text", help="台词的文本（也可用位置参数 / 从 stdin 读）")
    ap.add_argument("text_pos", nargs="?")
    ap.add_argument("-f", "--text-file", help="从文件读取台词")
    ap.add_argument("-o", "--out", help="输出文件或目录（默认 outputs/audios/）")
    args = ap.parse_args()

    text = args.text or args.text_pos
    if args.text_file:
        text = Path(args.text_file).read_text(encoding="utf-8")
    if not text and not sys.stdin.isatty():
        text = sys.stdin.read().strip()
    if not text:
        raise SystemExit("缺少台词：用 -t/位置参数/-f/stdin 提供")

    base_url = env("COMFY_BASE_URL", "http://127.0.0.1:8188").rstrip("/")
    wf_path = Path(env("COMFY_TTS_WORKFLOW", "workflows/voice-qwen.json")).expanduser()
    if not wf_path.is_absolute():
        wf_path = ROOT / wf_path
    prompt_node = str(env("COMFY_TTS_PROMPT_NODE_ID", "2"))
    prompt_input = env("COMFY_TTS_PROMPT_INPUT_NAME", "text")
    output_node = env("COMFY_TTS_OUTPUT_NODE_ID", "3")

    timeout_ms = int(env("COMFY_TIMEOUT_MS", "300000"))
    poll_ms = int(env("COMFY_POLL_INTERVAL_MS", "1500"))
    timeout_s = timeout_ms / 1000.0

    workflow = json.loads(wf_path.read_text(encoding="utf-8"))
    node = workflow.get(prompt_node)
    if not isinstance(node, dict):
        raise SystemExit(f"workflow 缺少节点 {prompt_node}: {wf_path}")
    node.setdefault("inputs", {})[prompt_input] = text

    resp = http_json(base_url + "/prompt", {"prompt": workflow}, timeout=timeout_s)
    pid = resp.get("prompt_id")
    if not pid:
        raise SystemExit(f"Comfy 提交失败，没有 prompt_id: {resp}")

    deadline = time.time() + timeout_s
    outputs = None
    while time.time() < deadline:
        hist = http_json(f"{base_url}/history/{pid}", timeout=min(60, timeout_s))
        entry = hist.get(pid) if isinstance(hist, dict) and pid in hist else hist
        if isinstance(entry, dict) and entry.get("outputs"):
            outputs = entry["outputs"]
            break
        time.sleep(poll_ms / 1000.0)
    if not outputs:
        raise SystemExit("Comfy 等待超时：没有拿到 outputs")

    files = collect_files(outputs, output_node)
    if not files:
        raise SystemExit("workflow 完成但没有找到音频输出")

    if args.out:
        out = Path(args.out)
        if out.is_dir() or args.out.endswith("/"):
            out_dir, out_file = out, None
        else:
            out_dir, out_file = None, out
    else:
        out_dir, out_file = ROOT / "outputs" / "audios", None

    saved = []
    for f in files:
        data = download_file(base_url, f, timeout_s)
        if out_file and len(files) == 1:
            dest = out_file
        else:
            fname = Path(f.get("filename") or f.get("name")).name
            if not Path(fname).suffix:
                fname += ".mp3"
            dest = (out_dir or (ROOT / "outputs" / "audios")) / fname
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest = unique_path(dest)
        dest.write_bytes(data)
        saved.append(str(dest))
        print(dest)

    print(json.dumps({"prompt_id": pid, "saved": saved}, ensure_ascii=False))


if __name__ == "__main__":
    main()
