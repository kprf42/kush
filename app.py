"""
Локальный веб-сервер калькулятора на базе стандартной библиотеки Python (http.server)
и математического ядра (NumPy / RK4). Не требует установки сторонних веб-фреймворков.
"""

import csv
import io
import json
import os
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Tuple

from model.defaults import get_default_payload, get_demo_payload
from model.definitions import INDICATORS, PERTURBATIONS, build_sign_matrix
from model.solver import solve_model

BASE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"


def handle_api_request(method: str, path: str, body_bytes: bytes) -> Tuple[int, str, bytes, dict]:
    """Обрабатывает маршруты API и статические файлы (удобно также для модульного тестирования)."""
    extra_headers = {}

    if method == "GET" and path in ("/", "/index.html"):
        html_bytes = (TEMPLATES_DIR / "index.html").read_bytes()
        return HTTPStatus.OK, "text/html; charset=utf-8", html_bytes, extra_headers

    if method == "GET" and path.startswith("/static/"):
        rel = path[len("/static/"):]
        target = (STATIC_DIR / rel).resolve()
        if not str(target).startswith(str(STATIC_DIR.resolve())) or not target.is_file():
            return HTTPStatus.NOT_FOUND, "text/plain; charset=utf-8", b"Not Found", extra_headers
        ext = target.suffix.lower()
        mime = {
            ".css": "text/css; charset=utf-8",
            ".js": "application/javascript; charset=utf-8",
            ".json": "application/json; charset=utf-8",
            ".svg": "image/svg+xml",
            ".png": "image/png",
        }.get(ext, "application/octet-stream")
        return HTTPStatus.OK, mime, target.read_bytes(), extra_headers

    if method == "GET" and path in ("/api/init", "/api/demo"):
        payload = get_demo_payload() if path == "/api/demo" else get_default_payload()
        sign_matrix = build_sign_matrix()
        result = solve_model(payload)
        resp = json.dumps(
            {
                "payload": payload,
                "sign_matrix": sign_matrix,
                "result": result,
                "indicators_meta": INDICATORS,
                "perturbations_meta": PERTURBATIONS,
            },
            ensure_ascii=False,
        ).encode("utf-8")
        return HTTPStatus.OK, "application/json; charset=utf-8", resp, extra_headers

    if method == "POST" and path == "/api/calculate":
        payload = json.loads(body_bytes.decode("utf-8"))
        result = solve_model(payload)
        resp = json.dumps({"result": result}, ensure_ascii=False).encode("utf-8")
        return HTTPStatus.OK, "application/json; charset=utf-8", resp, extra_headers

    if method == "POST" and path == "/api/export-csv":
        payload = json.loads(body_bytes.decode("utf-8"))
        result = solve_model(payload)

        output = io.StringIO()
        writer = csv.writer(output, delimiter=";")
        header = ["t"] + [f"K{i}" for i in range(1, 16)] + ["P(t)"]
        writer.writerow(header)

        for idx, t_val in enumerate(result["t"]):
            row_vals = [s["values"][idx] for s in result["series"]]
            p_t = round(sum(row_vals) / len(row_vals), 5)
            writer.writerow([t_val] + row_vals + [p_t])

        extra_headers["Content-Disposition"] = "attachment; filename=simulation_results.csv"
        return HTTPStatus.OK, "text/csv; charset=utf-8", output.getvalue().encode("utf-8-sig"), extra_headers

    return HTTPStatus.NOT_FOUND, "application/json; charset=utf-8", b'{"error": "Not found"}', extra_headers


class CalculatorRequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path.split("?", 1)[0]
        status, ctype, data, headers = handle_api_request("GET", path, b"")
        self._send(status, ctype, data, headers)

    def do_POST(self):
        path = self.path.split("?", 1)[0]
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length) if length > 0 else b""
        status, ctype, data, headers = handle_api_request("POST", path, body)
        self._send(status, ctype, data, headers)

    def _send(self, status: int, content_type: str, data: bytes, extra_headers: dict):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        for k, v in extra_headers.items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, format, *args):
        return


def create_server(host: str = "127.0.0.1", port: int = 5173) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), CalculatorRequestHandler)


if __name__ == "__main__":
    srv = create_server()
    print("Server running on http://127.0.0.1:5173")
    srv.serve_forever()
