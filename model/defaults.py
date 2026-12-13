"""
Калиброванные исходные данные по умолчанию для модели:
- начальные значения показателей K1(0)..K15(0);
- параметры гармонических возмущений R1(t)..R4(t);
- коэффициенты кубических полиномов f1..f55, откалиброванные так, чтобы
  на всём отрезке t ∈ [0, 1] ни одна из 15 траекторий K1(t)..K15(t) не касалась границ 0.0 и 1.0.
"""

from typing import Dict, List
from .definitions import FUNCTION_SPECS, INDICATORS, PERTURBATIONS


DEFAULT_K0: List[float] = [
    0.76,  # K1
    0.62,  # K2
    0.48,  # K3
    0.34,  # K4
    0.46,  # K5
    0.40,  # K6
    0.26,  # K7
    0.22,  # K8
    0.32,  # K9
    0.44,  # K10
    0.56,  # K11
    0.68,  # K12
    0.38,  # K13
    0.50,  # K14
    0.60,  # K15
]

DEFAULT_PERTURBATIONS: List[Dict[str, float]] = [
    {"id": "R1", "m": 7.60, "b": 1.00, "g": 1.50, "w": 1.20, "phi": 0.25},
    {"id": "R2", "m": 8.80, "b": 0.90, "g": 1.40, "w": 1.00, "phi": 0.40},
    {"id": "R3", "m": 6.20, "b": 0.80, "g": 1.20, "w": 1.40, "phi": 0.15},
    {"id": "R4", "m": 7.00, "b": 0.95, "g": 1.35, "w": 1.10, "phi": 0.30},
]


def generate_default_functions() -> List[Dict]:
    """
    Генерирует детерминированные коэффициенты (a, b, c, d) для f_1..f_55
    с умеренными скоростями роста/убывания, исключающими выход кривых на 0 и 1.
    """
    funcs = []
    for f_idx, eq_idx, k_arg in FUNCTION_SPECS:
        a = round(0.06 + ((f_idx * 7) % 13) * 0.006, 3)
        b = round(-0.03 + ((f_idx * 11) % 15) * 0.007, 3)
        c = round(0.10 + ((f_idx * 5) % 11) * 0.010, 3)
        d = round(0.32 + ((f_idx * 3) % 17) * 0.009, 3)

        # Для уравнений с одиночными положительными слагаемыми (K4, K13, K15)
        # задаём более плавный наклон, чтобы траектории оставались ниже 0.88
        if eq_idx in (4, 13, 15):
            a = round(a * 0.60, 3)
            b = round(b * 0.60, 3)
            c = round(c * 0.60, 3)
            d = round(0.21 + ((f_idx * 3) % 11) * 0.008, 3)

        funcs.append({
            "id": f"f{f_idx}",
            "index": f_idx,
            "eq_idx": eq_idx,
            "k_arg": k_arg,
            "a": a,
            "b": b,
            "c": c,
            "d": d,
        })
    return funcs


def get_default_payload() -> Dict:
    return {
        "indicators": [
            {
                "id": ind["id"],
                "index": ind["index"],
                "name": ind["name"],
                "value": DEFAULT_K0[ind["index"]],
            }
            for ind in INDICATORS
        ],
        "perturbations": [
            {
                "id": PERTURBATIONS[i]["id"],
                "index": i,
                "name": PERTURBATIONS[i]["name"],
                **DEFAULT_PERTURBATIONS[i],
            }
            for i in range(4)
        ],
        "functions": generate_default_functions(),
        "threshold": 0.70,
        "steps": 100,
        "clamp": True,
    }


def get_demo_payload() -> Dict:
    """Учебный пример с переменными воздействиями, без эмпирической калибровки."""
    p = get_default_payload()
    p["indicators"][1]["value"] = 0.88
    p["indicators"][9]["value"] = 0.13
    for i, r in enumerate(p["perturbations"]):
        r.update(m=22, g=21, w=6 + i * 0.5, phi=i * 1.5)
    # Добавляем u - u(0), сохраняя значение функции в начальной точке.
    for f in p["functions"]:
        if f["eq_idx"] in (1, 3, 4, 5, 9, 12, 13):
            f["c"] = round(f["c"] + 1, 3)
            f["d"] = round(f["d"] - p["indicators"][f["k_arg"] - 1]["value"], 3)
    # Усиливаем динамику K9 и K13 в условном учебном сценарии.
    for f in p["functions"]:
        if f["index"] in (31, 32):
            for key in ("a", "b", "c", "d"):
                f[key] = round(f[key] * 2.5, 5)
        if f["index"] in (47, 48):
            f.update(a=0.15, b=0.1, c=0.6, d=0.9)
    return p
