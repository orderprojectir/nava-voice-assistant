"""Run with python -B -m unittest -v. Set NAVA_MODEL_TEST=1 for live inference."""
import io
import json
import os
import threading
import unittest
import wave
from urllib.error import HTTPError
from urllib.request import Request

import app


class NavaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        cls.server.address = "127.0.0.1:" + str(cls.server.server_port)
        cls.url = "http://" + cls.server.address
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def post(self, path, text, history=None, origin=None, lang="fa"):
        data = json.dumps(dict(text=text, history=history or [], lang=lang)).encode()
        request = Request(self.url+path, data, {"Content-Type":"application/json",
                                               "Origin":origin or self.url})
        with app.client.open(request, timeout=120) as response:
            return response.read()

    def test_ui(self):
        for lang, label in (("en","Voice assistant"), ("fa","دستیار فارسی")):
            with app.client.open(self.url+"/"+lang) as page:
                html = page.read().decode()
                self.assertIn(label, html)
                self.assertIn(f'lang="{lang}"', html)
                self.assertNotIn("{{", html)

    def test_english(self):
        for question, word in [("Hi!", "Hello"), ("7*8", "56"), ("9/0", "undefined"),
                               ("Introduce yourself", "Nava"), ("Tell me a riddle", "teeth")]:
            self.assertIn(word, self.post("/chat",question,lang="en").decode())
        history = [{"role":"user","content":"My name is Sam"}]
        self.assertIn("Sam", self.post("/chat","What's my name?",history,lang="en").decode())

    def test_voice_switch(self):
        audio = [self.post("/voice","Hello, this is Nava.",lang=lang) for lang in ("en","fa","en")]
        self.assertTrue(all(w.startswith(b"RIFF") and len(w)>8000 for w in audio))
        self.assertNotEqual(audio[0],audio[1])

    def test_basic(self):
        for question, word in [("سلام","سلام"),("۲۳×۴","92"),("۹/۰","صفر"),("ساعت چنده؟","ساعت")]:
            self.assertIn(word, self.post("/chat",question).decode())

    def test_memory(self):
        history = [{"role":"assistant","content":"چی دندون داره ولی غذا نمی‌خوره؟"}]
        self.assertIn("آفرین", self.post("/chat","شانه",history).decode())

    def test_origin(self):
        with self.assertRaises(HTTPError) as error:
            self.post("/chat","سلام",origin="https://example.org")
        self.assertEqual(error.exception.code,403)

    def test_audio(self):
        for text in ("سلام، من نوا هستم.", "امروز حالت چطوره؟"):
            with wave.open(io.BytesIO(self.post("/voice",text))) as audio:
                self.assertGreater(audio.getnframes(), 4000)
                self.assertGreater(len(set(audio.readframes(audio.getnframes()))),50)

    @unittest.skipUnless(os.getenv("NAVA_MODEL_TEST"), "optional local model")
    def test_model(self):
        app.start_model()
        self.assertIsNotNone(app.model)
        try:
            en = self.post("/chat","What is a rainbow?",lang="en").decode()
            print(en)
            self.assertNotIn("unavailable", en)
            self.assertRegex(en, r"[a-zA-Z]{4}")
            self.assertGreater(len(self.post("/voice", en, lang="en")),10000)
            for prompt in ("چرا آسمان آبی است؟", "برای یادگیری پایتون از کجا شروع کنم؟"):
                answer = self.post("/chat",prompt).decode()
                print(answer)
                self.assertNotIn("مدل گفت‌وگو در دسترس نیست",answer)
                self.assertGreater(len(self.post("/voice",answer)),10000)
        finally:
            app.model.terminate()
            app.model.wait()


if __name__ == "__main__":
    unittest.main()
