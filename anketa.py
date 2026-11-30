import http.server
import socketserver
import threading
import webbrowser
import urllib.parse
import json
import requests

# ====== НАСТРОЙКИ ======
BOT_TOKEN = "9240582756:AAEGtc-_A-Pg_DHavsz55t-oHFyvCUe_TN4"   # получите у @BotFather
CHAT_ID   = "6625643593"      # узнайте у @userinfobot
PORT      = 8001


HTML = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<title>Анкета</title>
<style>
  body { font-family: Arial, sans-serif; padding: 30px; max-width: 600px; }
  h1 { margin-bottom: 24px; }
  .field { display: flex; align-items: center; gap: 10px; margin-bottom: 16px; }
  label { min-width: 90px; }
  input, textarea { padding: 6px 10px; font-size: 14px; flex: 1; }
  textarea { resize: vertical; min-height: 80px; }
  button { padding: 10px 24px; font-size: 15px; cursor: pointer; }
  #status { margin-top: 16px; font-weight: bold; }
</style>
</head>
<body>
  <h1>Анкета</h1>
  <form id="form">
    <div class="field">
      <label for="fio">ФИ</label>
      <input type="text" id="fio" name="fio" required>
    </div>
    <div class="field">
      <label for="vozvrat">Возврат</label>
      <input type="text" id="vozvrat" name="vozvrat">
    </div>
    <div class="field">
      <label for="about">О себе</label>
      <textarea id="about" name="about"></textarea>
    </div>
    <button type="submit">Отправить</button>
  </form>
  <div id="status"></div>

<script>
document.getElementById('form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const status = document.getElementById('status');
  status.textContent = 'Отправка...';
  
  // Собираем данные вручную, чтобы точно передать их в Python
  const formData = new URLSearchParams();
  formData.append('fio', document.getElementById('fio').value);
  formData.append('vozvrat', document.getElementById('vozvrat').value);
  formData.append('about', document.getElementById('about').value);

  try {
    const res = await fetch('/submit', { 
        method: 'POST', 
        body: formData,
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
    });
    status.textContent = res.ok ? '✅ Отправлено!' : '❌ Ошибка отправки';
    if (res.ok) e.target.reset();
  } catch (err) {
    status.textContent = '❌ Ошибка сети';
  }
});
</script>
</body>
</html>
"""


def send_to_telegram(text: str) -> bool:
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    try:
        r = requests.post(url, data={
            "chat_id": CHAT_ID,
            "text": text,
            "parse_mode": "HTML",
        }, timeout=10)
        return r.ok
    except Exception as e:
        print("Ошибка отправки в Telegram:", e)
        return False


class Handler(http.server.BaseHTTPRequestHandler):
    def _send(self, code, body, content_type="text/html; charset=utf-8"):
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body.encode("utf-8"))))
        self.end_headers()
        self.wfile.write(body.encode("utf-8"))

    def do_GET(self):
        self._send(200, HTML)

    def do_POST(self):
        if self.path != "/submit":
            self._send(404, "Not found", "text/plain; charset=utf-8")
            return
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode("utf-8")
        data = urllib.parse.parse_qs(body)

        fio     = data.get("fio", [""])[0].strip()
        vozvrat = data.get("vozvrat", [""])[0].strip()
        about   = data.get("about", [""])[0].strip()

        text = (
            "📋 <b>Новая анкета</b>\n"
            f"<b>ФИ:</b> {fio or '—'}\n"
            f"<b>Возврат:</b> {vozvrat or '—'}\n"
            f"<b>О себе:</b> {about or '—'}"
        )
        ok = send_to_telegram(text)
        self._send(200 if ok else 500, "OK" if ok else "Fail", "text/plain; charset=utf-8")

    def log_message(self, *args):
        pass  # не засоряем консоль


def main():
    if "ВАШ" in BOT_TOKEN or "ВАШ" in CHAT_ID:
        print("⚠️  Заполните BOT_TOKEN и CHAT_ID в начале файла!")
        return

    server = socketserver.TCPServer(("localhost", PORT), Handler)
    url = f"http://localhost:{PORT}/"
    print(f"Анкета доступна по адресу: {url}")
    print("Остановить: Ctrl+C")

    threading.Timer(1.0, lambda: webbrowser.open_new_tab(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()


if __name__ == "__main__":
    main()
