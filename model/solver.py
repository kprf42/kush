"""
Численный решатель системы 15 нелинейных ОДУ методом Рунге — Кутты 4-го порядка (RK4)
и генератор подробного пошагового математического описания для t = 0.
"""

import math
from typing import Dict, List, Tuple
import numpy as np

from .definitions import EQUATION_STRUCTURES, INDICATORS, PERTURBATIONS


def eval_cubic(coeffs: Dict[str, float], u: float) -> float:
    """Вычисляет значение кубического полинома f(u) = a*u^3 + b*u^2 + c*u + d."""
    return (
        coeffs["a"] * (u ** 3)
        + coeffs["b"] * (u ** 2)
        + coeffs["c"] * u
        + coeffs["d"]
    )


def eval_perturbation(p: Dict[str, float], t: float) -> float:
    """Вычисляет внешнее возмущение R_j(t) = (m + b*t + g*sin(w*t + phi)) / 100."""
    val = (p["m"] + p["b"] * t + p["g"] * math.sin(p["w"] * t + p["phi"])) / 100.0
    return float(val)


def evaluate_rhs(
    t: float,
    k_vec: np.ndarray,
    func_map: Dict[int, Dict[str, float]],
    pert_list: List[Dict[str, float]],
) -> np.ndarray:
    """
    Вычисляет вектор правых частей dK/dt = (dK1/dt, ..., dK15/dt) в момент времени t.
    """
    r_vals = {j + 1: eval_perturbation(pert_list[j], t) for j in range(4)}
    f_vals = {
        f_id: eval_cubic(c, float(k_vec[c["k_arg"] - 1]))
        for f_id, c in func_map.items()
    }

    dk = np.zeros(15, dtype=float)
    for eq in EQUATION_STRUCTURES:
        idx = eq["eq_idx"] - 1

        pos_sum = 0.0
        for term in eq["pos_terms"]:
            if term["r_only"] is not None:
                pos_sum += r_vals[term["r_only"]]
            else:
                prod = 1.0
                for f_id, _ in term["funcs"]:
                    prod *= f_vals[f_id]
                for r_id in term["r_mult"]:
                    prod *= r_vals[r_id]
                pos_sum += prod

        neg_sum = 0.0
        for term in eq["neg_terms"]:
            if term["r_only"] is not None:
                neg_sum += r_vals[term["r_only"]]
            else:
                prod = 1.0
                for f_id, _ in term["funcs"]:
                    prod *= f_vals[f_id]
                for r_id in term["r_mult"]:
                    prod *= r_vals[r_id]
                neg_sum += prod

        dk[idx] = pos_sum - neg_sum

    return dk


def build_t0_explanations(
    k0: np.ndarray,
    func_map: Dict[int, Dict[str, float]],
    pert_list: List[Dict[str, float]],
) -> List[Dict]:
    """
    Формирует пошаговую математическую подстановку для начального момента времени t = 0
    по всем 15 уравнениям (вкладка «Уравнения модели»).
    """
    r0 = {j + 1: eval_perturbation(pert_list[j], 0.0) for j in range(4)}
    f0 = {}
    f_lines_all = {}

    for f_id, c in func_map.items():
        k_id = c["k_arg"]
        u = float(k0[k_id - 1])
        val = eval_cubic(c, u)
        f0[f_id] = val
        f_lines_all[f_id] = (
            f"f<sub>{f_id}</sub>(K<sub>{k_id}</sub>) = f<sub>{f_id}</sub>({u:.5f}) = "
            f"{c['a']:.5f}·({u:.5f})³ + ({c['b']:.5f})·({u:.5f})² + "
            f"{c['c']:.5f}·({u:.5f}) + {c['d']:.5f} = {val:.5f}"
        )

    cards = []
    for eq in EQUATION_STRUCTURES:
        eq_idx = eq["eq_idx"]
        ind_name = INDICATORS[eq_idx - 1]["name"]

        # Шаг 2: все задействованные функции f_i
        used_f_ids = []
        used_r_ids = []
        for term in eq["pos_terms"] + eq["neg_terms"]:
            for f_id, _ in term["funcs"]:
                if f_id not in used_f_ids:
                    used_f_ids.append(f_id)
            for r_id in term["r_mult"]:
                if r_id not in used_r_ids:
                    used_r_ids.append(r_id)
            if term["r_only"] is not None and term["r_only"] not in used_r_ids:
                used_r_ids.append(term["r_only"])

        func_substitutions = [f_lines_all[fid] for fid in used_f_ids]

        # Шаг 3: задействованные внешние возмущения R_j(0)
        pert_substitutions = []
        for rid in sorted(used_r_ids):
            p = pert_list[rid - 1]
            pert_substitutions.append(
                f"R<sub>{rid}</sub>(0) = ({p['m']:.2f} + {p['b']:.2f}·0 + {p['g']:.2f}·sin({p['w']:.2f}·0 + {p['phi']:.2f})) / 100 = {r0[rid]:.5f}"
            )
        if not pert_substitutions:
            pert_substitutions.append("Внешние возмущения R₁–R₄ в данном уравнении не участвуют.")

        # Шаг 4: полная арифметическая подстановка
        def render_term(term: Dict) -> Tuple[str, float]:
            if term["r_only"] is not None:
                val = r0[term["r_only"]]
                return f"({val:.5f})", val
            parts = []
            prod = 1.0
            for f_id, _ in term["funcs"]:
                v = f0[f_id]
                parts.append(f"({v:.5f})")
                prod *= v
            for r_id in term["r_mult"]:
                v = r0[r_id]
                parts.append(f"({v:.5f})")
                prod *= v
            return " × ".join(parts), prod

        pos_strs = []
        pos_total = 0.0
        for term in eq["pos_terms"]:
            s, v = render_term(term)
            pos_strs.append(s)
            pos_total += v

        neg_strs = []
        neg_total = 0.0
        for term in eq["neg_terms"]:
            s, v = render_term(term)
            neg_strs.append(s)
            neg_total += v

        deriv = pos_total - neg_total
        expr_parts = []
        if pos_strs:
            expr_parts.append(" + ".join(pos_strs))
        if neg_strs:
            if len(neg_strs) == 1:
                expr_parts.append(f"- {neg_strs[0]}")
            else:
                expr_parts.append(f"- [{' + '.join(neg_strs)}]")

        full_expr = f"dK<sub>{eq_idx}</sub>/dt = " + (" ".join(expr_parts) if expr_parts else "0")
        final_line = f"dK<sub>{eq_idx}</sub>/dt = {deriv:.5f}"

        cards.append({
            "eq_idx": eq_idx,
            "k_id": f"K{eq_idx}",
            "name": ind_name,
            "derivative_t0": round(deriv, 5),
            "step1_formula": eq["formula_str"],
            "step2_functions": func_substitutions,
            "step3_perturbations": pert_substitutions,
            "step4_expression": full_expr,
            "step4_result": final_line,
        })

    return cards


def solve_model(payload: Dict) -> Dict:
    """
    Выполняет полный расчёт модели на отрезке t ∈ [0, 1] методом Рунге — Кутты 4-го порядка.
    """
    k0 = np.array([float(item["value"]) for item in payload["indicators"]], dtype=float)
    pert_list = payload["perturbations"]
    func_map = {int(fn["index"]): fn for fn in payload["functions"]}
    steps = max(20, min(500, int(payload.get("steps", 100))))
    clamp = bool(payload.get("clamp", True))
    threshold = float(payload.get("threshold", 0.70))

    t_grid = np.linspace(0.0, 1.0, steps + 1)
    dt = 1.0 / steps

    trajectory = np.zeros((steps + 1, 15), dtype=float)
    trajectory[0] = np.clip(k0, 0.0, 1.0) if clamp else k0.copy()

    for i in range(steps):
        t = float(t_grid[i])
        y = trajectory[i]

        k1 = evaluate_rhs(t, y, func_map, pert_list)
        k2 = evaluate_rhs(t + 0.5 * dt, y + 0.5 * dt * k1, func_map, pert_list)
        k3 = evaluate_rhs(t + 0.5 * dt, y + 0.5 * dt * k2, func_map, pert_list)
        k4 = evaluate_rhs(t + dt, y + dt * k3, func_map, pert_list)

        y_next = y + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        if clamp:
            y_next = np.clip(y_next, 0.0, 1.0)
        trajectory[i + 1] = y_next

    # Срезы для 6 лепестковых диаграмм: t = 0.000, 0.200, 0.400, 0.600, 0.800, 1.000
    radar_times = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
    radars = []
    for rt in radar_times:
        idx = int(round(rt * steps))
        vals = [round(float(v), 4) for v in trajectory[idx]]
        p_val = round(float(np.mean(trajectory[idx])), 3)
        radars.append({
            "t": round(rt, 3),
            "t_label": f"t = {rt:.3f}",
            "values": vals,
            "initial": [round(float(v), 4) for v in trajectory[0]],
            "p_value": p_val,
            "threshold": threshold,
            "compliant": p_val <= threshold,
        })

    # Серии для графиков во времени
    series = []
    for j in range(15):
        series.append({
            "id": f"K{j + 1}",
            "name": INDICATORS[j]["name"],
            "values": [round(float(trajectory[i, j]), 5) for i in range(steps + 1)],
        })

    p_final = round(float(np.mean(trajectory[-1])), 3)
    p_initial = round(float(np.mean(trajectory[0])), 3)

    explanations = build_t0_explanations(trajectory[0], func_map, pert_list)

    return {
        "t": [round(float(tv), 4) for tv in t_grid],
        "series": series,
        "radars": radars,
        "p_initial": p_initial,
        "p_final": p_final,
        "threshold": threshold,
        "explanations": explanations,
    }
