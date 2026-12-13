"""
Модульные тесты для проверки математической модели, решателя RK4 и маршрутов веб-сервера.
"""

import json
import unittest
from app import handle_api_request
from model.defaults import get_default_payload
from model.definitions import FUNCTION_SPECS, INDICATORS, PERTURBATIONS, build_sign_matrix
from model.solver import solve_model


class TestChemAccidentModel(unittest.TestCase):
    def test_dimensions_and_sign_matrix(self):
        self.assertEqual(len(INDICATORS), 15)
        self.assertEqual(len(PERTURBATIONS), 4)
        self.assertEqual(len(FUNCTION_SPECS), 55)

        sm = build_sign_matrix()
        self.assertTrue(sm["valid"])
        self.assertEqual(sm["rows"], 15)
        self.assertEqual(sm["cols"], 19)

    def test_rk4_solver_output(self):
        payload = get_default_payload()
        result = solve_model(payload)

        self.assertEqual(len(result["t"]), 101)
        self.assertEqual(len(result["series"]), 15)
        self.assertEqual(len(result["radars"]), 6)
        self.assertEqual(len(result["explanations"]), 15)

        for s in result["series"]:
            self.assertEqual(len(s["values"]), 101)
            for v in s["values"]:
                self.assertGreaterEqual(v, 0.0)
                self.assertLessEqual(v, 1.0)

    def test_http_endpoints(self):
        st, _, body, _ = handle_api_request("GET", "/", b"")
        self.assertEqual(st, 200)
        self.assertIn("Оценка последствий аварии".encode("utf-8"), body)

        st, _, body, _ = handle_api_request("GET", "/api/init", b"")
        self.assertEqual(st, 200)
        data = json.loads(body.decode("utf-8"))
        self.assertIn("payload", data)
        self.assertIn("sign_matrix", data)
        self.assertIn("result", data)

        req_bytes = json.dumps(data["payload"]).encode("utf-8")
        st, _, calc_body, _ = handle_api_request("POST", "/api/calculate", req_bytes)
        self.assertEqual(st, 200)
        calc_data = json.loads(calc_body.decode("utf-8"))
        self.assertIn("result", calc_data)

        st, _, csv_body, _ = handle_api_request("POST", "/api/export-csv", req_bytes)
        self.assertEqual(st, 200)
        self.assertIn("K1;K2;K3".encode("utf-8"), csv_body)


if __name__ == "__main__":
    unittest.main()
