import os
import json
import asyncio
import urllib.request
import urllib.error
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse

BASE_DIR = Path(__file__).resolve().parent

env_file = BASE_DIR / ".env"
if env_file.exists():
    for line in env_file.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip("\"'"))

app = FastAPI()

API_URL = os.getenv("DEEPSEEK_API_URL", "https://api.deepseek.com/chat/completions")
MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-v4-flash")

SYSTEM = {"role": "system", "content": "Ты дружелюбный помощник. Отвечай на языке пользователя."}


def ask_ai(messages):
    key = os.getenv("DEEPSEEK_API_KEY")
    if not key:
        raise RuntimeError("Не задан DEEPSEEK_API_KEY")

    body = json.dumps({"model": MODEL, "messages": messages}).encode("utf-8")
    req = urllib.request.Request(
        API_URL,
        data=body,
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
    )

    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"]
    except urllib.error.HTTPError as e:
        print("API error", e.code, e.read().decode("utf-8", errors="replace")[:300])
        raise RuntimeError(f"Ошибка API, код {e.code}")
    except urllib.error.URLError as e:
        print("Network error", e)
        raise RuntimeError("Не удалось подключиться к API")


@app.get("/")
async def index():
    return FileResponse(BASE_DIR / "index.html")


@app.websocket("/ws")
async def chat(ws: WebSocket):
    await ws.accept()
    history = []

    try:
        while True:
            try:
                data = await ws.receive_json()
            except ValueError:
                continue

            text = str(data.get("message", "")).strip() if isinstance(data, dict) else ""
            if not text:
                continue
            if len(text) > 4000:
                await ws.send_json({"type": "error", "text": "Слишком длинное сообщение"})
                continue

            history.append({"role": "user", "content": text})
            history = history[-20:]

            try:
                answer = await asyncio.to_thread(ask_ai, [SYSTEM] + history)
                history.append({"role": "assistant", "content": answer})
                await ws.send_json({"type": "answer", "text": answer})
            except Exception as e:
                history.pop()  # убираем вопрос, на который не было ответа
                await ws.send_json({"type": "error", "text": str(e)})
    except WebSocketDisconnect:
        pass


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)