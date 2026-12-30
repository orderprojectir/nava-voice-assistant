# Nava

A bilingual voice assistant for 64-bit Windows. Chat in English or Persian, dictate a message and hear the reply. Nava uses a local Qwen3 model and eSpeak NG. No API key is required.

[راهنمای فارسی](README.fa.md)

## Windows download

1. Extract the entire `Nava-Windows-x64.zip` release into a writable folder.
2. Run `Install-AI.bat` once for open-ended chat. It downloads roughly 2.5 GB from GitHub and Hugging Face and verifies both SHA-256 digests. Run it again to resume interrupted downloads.
3. Double-click `Nava.exe`. Leave the console open. If a browser does not open, use the local address printed there.
4. Type **What is a rainbow?** or use a suggestion. Press Enter to send and Shift+Enter for a line break. The speaker beside a reply plays it again.
5. Choose **فارسی** or **English** to switch languages and start a fresh chat. Choose **Quit** to stop both local processes.

The portable build includes Python and speech synthesis. Without the model, basic mode supports greetings, time, arithmetic and riddles. Keep the executable with the rest of the folder.

## Run from source

Use 64-bit CPython 3.10 on Windows. The source archive excludes runtime binaries and model weights.

```powershell
py -3.10 -m pip install --target vendor -r requirements.txt
py -3.10 download.py
py -3.10 app.py
```

## Test and build

The default tests use the local HTTP server and both speech voices. They require the vendor installation above. Set the environment variable below to also test live inference after downloading the model.

```powershell
py -3.10 -B -m unittest -v
$env:NAVA_MODEL_TEST = "1"
py -3.10 -B -m unittest -v
```

To build the launcher, run the following in a clean checkout after installing the speech dependency. The build uses the Windows .NET Framework 4 C# compiler and copies the private Python runtime. Close any running instance before rebuilding.

```powershell
py -3.10 build_windows.py
py -3.10 package_windows.py
```

## Privacy and limitations

- Chat and text-to-speech run locally after setup. The browser keeps a short in-memory conversation and sends up to five recent exchanges to the local server. Refreshing or switching languages clears it.
- Optional browser dictation can send audio to the browser provider. Nava asks before starting. Browser and language support vary.
- The model can produce inaccurate information. Speech is synthetic and can mispronounce words. CPU inference speed depends on the computer.

## License and dependencies

Nava source is licensed under [GPL-3.0](LICENSE). Third-party software and weights retain their own licenses.

- [Qwen3-4B GGUF](https://huggingface.co/Qwen/Qwen3-4B-GGUF) · [Apache 2.0](LICENSE-Qwen)
- [llama.cpp b6500](https://github.com/ggml-org/llama.cpp/tree/b6500) · [MIT](LICENSE-llama)
- [eSpeak NG source](https://github.com/espeak-ng/espeak-ng) · GPL-3.0, supplied through [espeakng-loader 0.2.4](https://pypi.org/project/espeakng-loader/0.2.4/)
- [CPython](https://github.com/python/cpython/tree/v3.10.9) · see `runtime/LICENSE.txt` in the Windows build.
