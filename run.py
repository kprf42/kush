"""
Точка входа для запуска калькулятора.
Поднимает локальный веб-сервер на http://127.0.0.1:5173 и открывает браузер.
"""

import threading
import time
import webbrowser
from app import create_server


HOST = "127.0.0.1"
PORT = 5173
URL = f"http://{HOST}:{PORT}"


def open_browser():
    time.sleep(0.8)
    webbrowser.open(URL)


def main():
    print("=" * 68)
    print("  Калькулятор математической модели: Оценка последствий аварии на ХОО")
    print(f"  Сервер запущен: {URL}")
    print("  Для остановки нажмите Ctrl+C")
    print("=" * 68)
    threading.Thread(target=open_browser, daemon=True).start()
    server = create_server(HOST, PORT)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nСервер остановлен.")
        server.server_close()


if __name__ == "__main__":
    main()
