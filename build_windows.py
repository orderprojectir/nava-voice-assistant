"""Rebuild Nava.exe with a private copy of the CPython 3.10 standard library."""
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

if sys.version_info[:2] != (3, 10) or sys.maxsize < 2**32:
    raise SystemExit("Use 64-bit CPython 3.10 on Windows")
root = Path(__file__).resolve().parent
runtime = root / "runtime"
runtime.mkdir(exist_ok=True)
base = Path(sys.base_prefix)
for name in ("python310.dll", "python3.dll", "vcruntime140.dll", "vcruntime140_1.dll", "LICENSE.txt"):
    shutil.copy2(base/name, runtime/name)
for file in (base/"DLLs").iterdir():
    if file.suffix in (".dll", ".pyd") and not file.name.startswith(("_test", "tcl", "tk", "_tkinter")):
        shutil.copy2(file, runtime/file.name)
lib = base/"Lib"
with zipfile.ZipFile(runtime/"python310.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for file in lib.rglob("*.py"):
        rel = file.relative_to(lib)
        if not set(rel.parts).intersection({"test", "tests", "site-packages", "idlelib", "tkinter", "ensurepip"}):
            z.write(file, rel.as_posix())
(runtime/"python310._pth").write_text("python310.zip\n.\n..\n", encoding="ascii")
compiler = Path(os.environ["WINDIR"])/"Microsoft.NET/Framework64/v4.0.30319/csc.exe"
subprocess.run([str(compiler), "/nologo", "/platform:x64", "/target:exe", "/out:Nava.exe",
                "Launcher.cs"], cwd=root, check=True)
