from __future__ import annotations

import os
import threading
import time
import webbrowser

import uvicorn

HOST = "127.0.0.1"
PORT = 8000
URL = f"http://{HOST}:{PORT}"


def open_browser() -> None:
    time.sleep(1.2)
    webbrowser.open(URL)


if __name__ == "__main__":
    print("============================================================")
    print(" ИИС · Web-среда для ИЗ1 и ИЗ2")
    print("============================================================")
    print(f"Локальный адрес: {URL}")
    print("Браузер откроется автоматически. Для остановки нажмите Ctrl+C.")
    print("============================================================")
    if os.environ.get("IIS_NO_BROWSER") != "1":
        threading.Thread(target=open_browser, daemon=True).start()
    uvicorn.run("app.main:app", host=HOST, port=PORT, reload=False)
