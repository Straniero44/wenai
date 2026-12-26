#!/usr/bin/env python3
"""ComfyUI 图片生成（等价 OpenClaw image_generate → comfy/workflow）。

用法:
    python3 scripts/comfy_image.py -p "prompt 文本"
    python3 scripts/comfy_image.py -p "prompt 文本" --out outputs/images/name.png
    python3 scripts/comfy_image.py -f prompt.txt
    python3 scripts/comfy_image.py -p "prompt 文本" --input-image ref.png   # 图生图（可选）

产物默认保存到 <skill>/outputs/images/。

环境变量（优先从 skill 根目录 .env 读取，已存在的进程环境变量优先）:
    COMFY_BASE_URL                      默认 http://127.0.0.1:8188
    COMFY_IMAGE_WORKFLOW                默认 workflows/nsfw-auto-v2.0.json
    COMFY_IMAGE_PROMPT_NODE_ID          默认 29
    COMFY_IMAGE_PROMPT_INPUT_NAME       默认 value
    COMFY_IMAGE_OUTPUT_NODE_ID          默认 243
    COMFY_IMAGE_INPUT_IMAGE_NODE_ID     默认 28（图生图用）
    COMFY_IMAGE_INPUT_IMAGE_INPUT_NAME  默认 image
    COMFY_TIMEOUT_MS                    默认 300000
    COMFY_POLL_INTERVAL_MS              默认 1500
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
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


def upload_image(base_url, image_path, timeout):
    fn = Path(image_path).name
    data = Path(image_path).read_bytes()
    boundary = "----comfypy" + uuid.uuid4().hex

    def field(name, value):
        return (
            f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'
        ).encode("utf-8")

    body = bytearray()
    body += (
        f'--{boundary}\r\nContent-Disposition: form-data; name="image"; filename="{fn}"\r\n'
        f"Content-Type: application/octet-stream\r\n\r\n"
    ).encode("utf-8")
    body += data + b"\r\n"
    body += field("type", "input")
    body += field("overwrite", "true")
    body += f"--{boundary}--\r\n".encode("utf-8")

    req = urllib.request.Request(
        base_url + "/upload/image",
        data=bytes(body),
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            payload = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")
        raise SystemExit(f"Comfy image upload failed HTTP {e.code}: {detail[:500]}")
    return payload.get("filename") or payload.get("name")


def collect_files(outputs, node_id=None):
    node_keys = [str(node_id)] if node_id else list(outputs.keys())
    files = []
    for nid in node_keys:
        entry = outputs.get(str(nid))
        if not isinstance(entry, dict):
            continue
        for kind in ("images", "gifs", "videos", "audio"):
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
    ap = argparse.ArgumentParser(description="ComfyUI image generation (comfy/workflow)")
    ap.add_argument("-p", "--prompt", help="prompt 文本（也可以用位置参数）")
    ap.add_argument("prompt_pos", nargs="?", help="prompt 文本")
    ap.add_argument("-f", "--prompt-file", help="从文件读取 prompt")
    ap.add_argument("-o", "--out", help="输出文件或目录（默认 outputs/images/）")
    ap.add_argument("-i", "--image", "--input-image", dest="input_image", help="参考图路径（图生图/编辑，可选）")
    args = ap.parse_args()

    prompt = args.prompt or args.prompt_pos
    if args.prompt_file:
        prompt = Path(args.prompt_file).read_text(encoding="utf-8")
    if not prompt:
        raise SystemExit("缺少 prompt：用 -p/位置参数/-f 提供")

    base_url = env("COMFY_BASE_URL", "http://127.0.0.1:8188").rstrip("/")
    wf_path = Path(env("COMFY_IMAGE_WORKFLOW", "workflows/nsfw-auto-v2.0.json")).expanduser()
    if not wf_path.is_absolute():
        wf_path = ROOT / wf_path
    prompt_node = str(env("COMFY_IMAGE_PROMPT_NODE_ID", "29"))
    prompt_input = env("COMFY_IMAGE_PROMPT_INPUT_NAME", "value")
    output_node = env("COMFY_IMAGE_OUTPUT_NODE_ID")
    input_node = env("COMFY_IMAGE_INPUT_IMAGE_NODE_ID", "28")
    input_name = env("COMFY_IMAGE_INPUT_IMAGE_INPUT_NAME", "image")

    timeout_ms = int(env("COMFY_TIMEOUT_MS", "300000"))
    poll_ms = int(env("COMFY_POLL_INTERVAL_MS", "1500"))
    timeout_s = timeout_ms / 1000.0

    workflow = json.loads(wf_path.read_text(encoding="utf-8"))
    node = workflow.get(prompt_node)
    if not isinstance(node, dict):
        raise SystemExit(f"workflow 缺少节点 {prompt_node}: {wf_path}")
    node.setdefault("inputs", {})[prompt_input] = prompt

    if args.input_image:
        up = upload_image(base_url, args.input_image, timeout_s)
        if not up:
            raise SystemExit("参考图上传失败：响应缺少 filename")
        in_node = workflow.get(input_node)
        if isinstance(in_node, dict):
            in_node.setdefault("inputs", {})[input_name] = up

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
        raise SystemExit("workflow 完成但没有找到输出文件")

    if args.out:
        out = Path(args.out)
        if out.is_dir() or args.out.endswith("/"):
            out_dir = out
            out_file = None
        else:
            out_dir = None
            out_file = out
    else:
        out_dir = ROOT / "outputs" / "images"
        out_file = None

    saved = []
    for i, f in enumerate(files):
        data = download_file(base_url, f, timeout_s)
        if out_file and len(files) == 1:
            dest = out_file
        else:
            fname = Path(f.get("filename") or f.get("name")).name
            dest = (out_dir or (ROOT / "outputs" / "images")) / fname
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest = unique_path(dest)
        dest.write_bytes(data)
        saved.append(str(dest))
        print(dest)

    print(json.dumps({"prompt_id": pid, "saved": saved}, ensure_ascii=False))


if __name__ == "__main__":
    main()
