"""Assemble the Windows release from a clean build without model weights."""
from pathlib import Path
import zipfile

root = Path(__file__).resolve().parent
files = [root / name for name in (
    "Nava.exe", "app.py", "download.py", "voice.py", "languages.json", "index.html",
    "Install-AI.bat", "README.md", "README.fa.md", "LICENSE", "LICENSE-Qwen", "LICENSE-llama"
)]
for folder in ("runtime", "vendor"):
    files.extend(p for p in (root/folder).rglob("*") if p.is_file() and "__pycache__" not in p.parts)
for name in ("runtime/python310.dll", "vendor/espeakng_loader/espeak-ng.dll"):
    if not (root/name).is_file():
        raise FileNotFoundError(name)
dest = root/"dist"/"Nava-Windows-x64.zip"
dest.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as archive:
    for file in sorted(files):
        archive.write(file, "Nava/"+file.relative_to(root).as_posix())
print(dest)
