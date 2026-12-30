"""Nava, a local English and Persian chat and speech assistant."""
import json
import html
import random
import re
import secrets
import socket
import sys
import threading
import subprocess
import time
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import Request, build_opener, ProxyHandler
from urllib.error import URLError
from voice import speak

ROOT = Path(__file__).resolve().parent
KEY = secrets.token_hex(24)
client = build_opener(ProxyHandler({}))
model = None
endpoint = ""


def start_model():
    global model, endpoint
    exe = ROOT / "engine" / "llama-server.exe"
    weights = ROOT / "model.gguf"
    if not exe.exists() or not weights.exists():
        return
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    endpoint = f"http://127.0.0.1:{port}"
    model = subprocess.Popen([str(exe), "-m", str(weights), "--host", "127.0.0.1",
                              "--port", str(port), "--api-key", KEY, "-c", "3072",
                              "-t", "4", "-np", "1", "--no-webui"],
                             cwd=exe.parent, stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)


def quick(text, history, lang="fa"):
    if lang == "en":
        t = text.strip(" ?!.\n").casefold()
        if t in ("hi", "hey", "hello", "hi nava", "hello nava"):
            return "Hello! What would you like to talk about?"
        if t in ("who are you", "introduce yourself", "what's your name"):
            return "I'm Nava, a local voice assistant. I can chat in English and Persian and read my replies aloud."
        if t in ("time", "what time is it", "tell me the time"):
            return datetime.now().strftime("It's %H:%M.")
        if t in ("tell me a riddle", "give me a riddle"):
            return "What has teeth but never eats?"
        if history and history[-1]["content"] == "What has teeth but never eats?":
            if t in ("comb", "a comb"):
                return "That's right!"
            if t in ("tell me", "i don't know", "what is it"):
                return "A comb!"
        match = re.fullmatch(r"my name is ([a-zA-Z'-]{1,30})[.!]?", text, re.I)
        if match:
            return f"Nice to meet you, {match[1]}!"
        if t in ("what's my name", "what is my name"):
            for item in reversed(history):
                match = re.fullmatch(r"my name is ([a-zA-Z'-]{1,30})[.!]?", item["content"], re.I)
                if match and item["role"] == "user":
                    return f"Your name is {match[1]}."
            return "What would you like me to call you?"
        return calculate(t, lang)
    t = text.strip(" ؟!،.\n").replace("‌", " ").replace("ي", "ی").replace("ك", "ک")
    intro = r"(?:اسم من |اسمم )(?!چیه)([آ-ی]{2,20})(?: است| هست)?"
    name = re.fullmatch(intro, t)
    if name:
        return f"خوشبختم {name[1]}! دوست داری دربارهٔ چی حرف بزنیم؟"
    if t in ("اسم من چیه", "اسمم چیه", "اسمم رو یادته"):
        for item in reversed(history):
            name = re.fullmatch(intro, item["content"].strip(" .!"))
            if item["role"] == "user" and name:
                return f"گفتی اسمت {name[1]} هست."
        return "توی پیام‌های اخیر اسمت رو پیدا نکردم. دوست داری چی صدات کنم؟"
    if t in ("چه کارهایی می تونی انجام بدی", "چه کارهایی بلدی", "چی بلدی", "کمک"):
        return "می‌تونم باهات گپ بزنم، به سؤال‌هات جواب بدم و جواب رو بخونم. مثلاً بپرس «چطوری پایتون یاد بگیرم؟» یا بنویس «یه معما بگو»."
    if t in ("حوصله ام سر رفته", "حوصلم سر رفته", "حوصله م سر رفته"):
        return "بیا یه بازی کوتاه کنیم. می‌تونی بگی «یه معما بگو» یا با هم یه داستان بسازیم. کدوم رو بیشتر دوست داری؟"
    if t in ("خوبم", "خوبم ممنون", "خوبم مرسی"):
        return "خوشحالم! امروز چه چیزی حالت رو خوب کرده؟"
    if t in ("سلام", "درود", "سلام نوا", "سلام خوبی", "سلام چطوری"):
        return "سلام! خوشحالم که اینجایی. امروز دوست داری دربارهٔ چی حرف بزنیم؟"
    if t in ("خوبی", "چطوری", "حالت چطوره"):
        return "خوبم، ممنون که پرسیدی. تو چطوری؟"
    if t in ("ساعت چنده", "الان ساعت چنده", "ساعت"):
        now = datetime.now()
        return f"الان ساعت {now.hour} و {now.minute} دقیقه است."
    if t in ("تو کی هستی", "اسمت چیه", "خودت رو معرفی کن"):
        return "من نوا هستم، یک دستیار فارسی که روی رایانهٔ خودت اجرا می‌شم. می‌تونم باهات گپ بزنم و پاسخ‌هام رو بخونم."
    if t in ("مرسی", "ممنون", "متشکرم"):
        return "خواهش می‌کنم! خوشحالم که کمک کردم."
    if t in ("خداحافظ", "فعلا"):
        return "به امید دیدار! روز خوبی داشته باشی."
    if t in ("یه معما بگو", "معما بگو", "یک معما بگو"):
        return random.choice(["چی هرچه بیشتر ازش برداری بزرگ‌تر می‌شه؟", "چی دندون داره ولی غذا نمی‌خوره؟"])
    if history and history[-1]["content"].startswith(("چی هرچه", "چی دندون")):
        answer = "چاله" if "بیشتر" in history[-1]["content"] else "شانه"
        if t in (answer, "گودال" if answer == "چاله" else "شونه"):
            return "آفرین، درست گفتی!"
        if t in ("نمی دونم", "نمیدونم", "جوابش چیه", "بگو"):
            return f"جوابش «{answer}» بود!"
    return calculate(t, lang)


def calculate(t, lang):
    m = re.fullmatch(r"(-?\d{1,9})\s*([+\-*/×÷])\s*(-?\d{1,9})", t)
    if m:
        a, op, b = int(m[1]), m[2], int(m[3])
        if op in "/÷" and not b:
            return "Division by zero is undefined." if lang == "en" else "تقسیم بر صفر تعریف نشده."
        result = a+b if op=="+" else a-b if op=="-" else a*b if op in "*×" else round(a/b, 6)
        return f"The answer is {result}." if lang == "en" else f"جواب می‌شه {result}."


def reply(text, history, lang="fa"):
    direct = quick(text, history, lang)
    if direct:
        return direct
    if not model or model.poll() is not None:
        if lang == "en":
            return "The local AI model is unavailable. I can still tell the time, give you a riddle or do basic arithmetic."
        return "مدل گفت‌وگو در دسترس نیست. فعلاً می‌تونم ساعت بگم، معما بپرسم یا یک محاسبهٔ ساده انجام بدم."
    system = "تو نوا هستی. همیشه به زبان فارسی، کوتاه و روشن پاسخ بده. /no_think"
    if lang == "en":
        system = "You are Nava. Respond in clear, concise English. /no_think"
    messages = [{"role":"system","content":system}]
    budget = 1900 - len(text)
    recent = []
    for item in reversed(history):
        budget -= len(item["content"])
        if budget < 0:
            break
        recent.insert(0, item)
    if recent and recent[0]["role"] == "assistant":
        recent.pop(0)
    messages.extend(recent)
    messages.append({"role":"user","content":text + " /no_think"})
    data = json.dumps(dict(messages=messages, temperature=0.35, max_tokens=260,
                           repeat_penalty=1.1)).encode()
    req = Request(endpoint+"/v1/chat/completions", data,
                  {"Content-Type":"application/json","Authorization":"Bearer "+KEY})
    for i in range(30):
        try:
            with client.open(req, timeout=100) as response:
                result = json.load(response)["choices"][0]["message"]["content"]
                result = re.sub(r"<think>.*?</think>", "", result, flags=re.S).strip()
                if not result or result.startswith("<think>"):
                    raise ValueError()
                return result
        except URLError as exc:
            if getattr(exc, "code", 503) != 503 or model.poll() is not None:
                raise
            time.sleep(.5)
    raise TimeoutError()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send_data(self, data, mime, status=200):
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path not in ("/", "/en", "/fa") or self.headers.get("Host") != self.server.address:
            return self.send_error(404)
        lang = self.path[1:] or ("fa" if (ROOT/"default-fa").exists() else "en")
        page = (ROOT / "index.html").read_text(encoding="utf-8")
        strings = json.loads((ROOT / "languages.json").read_text(encoding="utf-8"))[lang]
        strings["status"] = strings["local" if model and model.poll() is None else "basic"]
        page = page.replace("{{strings}}", json.dumps(strings, ensure_ascii=False).replace("<", "\\u003c"))
        page = re.sub(r"{{(\w+)}}", lambda m: html.escape(strings[m[1]]), page)
        self.send_data(page.encode(), "text/html; charset=utf-8")

    def do_POST(self):
        if (self.headers.get("Origin") != "http://" + self.server.address or
                self.headers.get("Content-Type") != "application/json"):
            return self.send_error(403)
        try:
            if self.path == "/quit":
                self.send_data(b"OK", "text/plain")
                threading.Thread(target=self.server.shutdown, daemon=True).start()
                return
            size = int(self.headers["Content-Length"])
            if not 0 < size <= 100000:
                return self.send_error(413)
            data = json.loads(self.rfile.read(size))
            lang = data.get("lang", "fa")
            if lang not in ("fa", "en"):
                return self.send_error(400)
            text = data["text"].strip()
            if not text or len(text) > 4000:
                return self.send_error(400)
            if self.path == "/voice":
                return self.send_data(speak(text, lang), "audio/wav")
            if self.path != "/chat" or len(text) > 800:
                return self.send_error(400)
            history = [{"role":m["role"],"content":m["content"]} for m in data["history"][-10:]
                       if m["role"] in ("user","assistant") and isinstance(m["content"], str)]
            self.send_data(reply(text, history, lang).encode(), "text/plain; charset=utf-8")
        except Exception as exc:
            print(type(exc).__name__)
            self.send_error(500)


if __name__ == "__main__":
    try:
        try:
            start_model()
        except OSError as exc:
            print(exc)
        with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
            server.address = "127.0.0.1:" + str(server.server_port)
            url = "http://" + server.address
            print("Nava:", url, "\nPress Ctrl+C to quit.", flush=True)
            if "--no-browser" not in sys.argv:
                webbrowser.open(url)
            server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        if model and model.poll() is None:
            model.terminate()
            model.wait()
