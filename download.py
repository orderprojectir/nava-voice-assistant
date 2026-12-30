"""Install optional local model and CPU runtime using verified upstream releases."""
from pathlib import Path
import hashlib
import shutil
import urllib.request
import zipfile
import time

ROOT = Path(__file__).resolve().parent
ENGINE = "https://github.com/ggml-org/llama.cpp/releases/download/b6500/llama-b6500-bin-win-cpu-x64.zip"
MODEL = "https://huggingface.co/Qwen/Qwen3-4B-GGUF/resolve/main/Qwen3-4B-Q4_K_M.gguf"
ENGINE_HASH = "73e00267e852e666a6fce2c3fb7a2603dd1934a37259f3f45c2c1b6983fa605a"
MODEL_HASH = "7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5"


def valid(path, digest):
    if not path.exists():
        return False
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024*1024), b""):
            h.update(chunk)
    return h.hexdigest() == digest


def fetch(url, dest, digest, size):
    if valid(dest, digest):
        return
    part = dest.with_suffix(".part")
    for attempt in range(5):
        try:
            offset = part.stat().st_size if part.exists() else 0
            if offset >= size and valid(part, digest):
                part.replace(dest)
                return
            if offset >= size:
                offset = 0
            req = urllib.request.Request(url, headers={"Range": f"bytes={offset}-"} if offset else {})
            with urllib.request.urlopen(req, timeout=60) as response:
                if response.status == 200:
                    offset = 0
                elif not response.headers.get("Content-Range", "").startswith(f"bytes {offset}-"):
                    raise ValueError("Unexpected range")
                with part.open("ab" if offset else "wb") as target:
                    while block := response.read(256*1024):
                        target.write(block)
                        print(f"\r{dest.name}  {target.tell()/size:.1%}", end="", flush=True)
            print()
            if valid(part, digest):
                part.replace(dest)
                return
        except OSError as exc:
            print(type(exc).__name__, "Retrying...")
            time.sleep(2)
    raise RuntimeError("Download incomplete. Run this installer again to resume.")


if __name__ == "__main__":
    archive = ROOT / "llama.zip"
    fetch(ENGINE, archive, ENGINE_HASH, 13992302)
    engine = ROOT / "engine"
    engine.mkdir(exist_ok=True)
    with zipfile.ZipFile(archive) as z:
        for entry in z.infolist():
            name = Path(entry.filename).name
            if name.endswith(".dll") or name == "llama-server.exe" or name.lower().startswith("license"):
                with z.open(entry) as src, (engine/name).open("wb") as dest:
                    shutil.copyfileobj(src, dest)
    if not (engine/"llama-server.exe").exists():
        raise RuntimeError("Missing server")
    fetch(MODEL, ROOT/"model.gguf", MODEL_HASH, 2497280256)
    print("Ready. Open Nava.exe or run app.py.")
