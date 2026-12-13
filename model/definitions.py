"""
Определения показателей K1..K15, внешних возмущений R1..R4,
вспомогательных функций f1..f55, системы 15 дифференциальных уравнений
и знаковой матрицы зависимостей A размером 15 x 19.
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple


INDICATORS: List[Dict[str, str]] = [
    {"id": "K1", "index": 0, "name": "Время испарения химически опасных веществ в районе аварии с поверхности земли"},
    {"id": "K2", "index": 1, "name": "Время ликвидации последствий аварии на химически опасном объекте"},
    {"id": "K3", "index": 2, "name": "Площадь заражения в результате аварии"},
    {"id": "K4", "index": 3, "name": "Время подхода первичного и/или вторичного облака к населенным пунктам"},
    {"id": "K5", "index": 4, "name": "Потери от первичного облака"},
    {"id": "K6", "index": 5, "name": "Потери от вторичного облака"},
    {"id": "K7", "index": 6, "name": "Количество получивших амбулаторную помощь, чел."},
    {"id": "K8", "index": 7, "name": "Количество размещенных в стационаре и реанимации, чел."},
    {"id": "K9", "index": 8, "name": "Количество пораженной техники"},
    {"id": "K10", "index": 9, "name": "Количество объемов и растворов для обеззараживания местности"},
    {"id": "K11", "index": 10, "name": "Количество сил и средств, необходимых для проведения аварийно-спасательных работ"},
    {"id": "K12", "index": 11, "name": "Эффективность системы оповещения, %."},
    {"id": "K13", "index": 12, "name": "Количество людей в зоне поражения"},
    {"id": "K14", "index": 13, "name": "Количество спасателей в зоне поражения"},
    {"id": "K15", "index": 14, "name": "Развитость системы МЧС"},
]

PERTURBATIONS: List[Dict[str, str]] = [
    {"id": "R1", "index": 0, "name": "Уровень финансирования системы МЧС города"},
    {"id": "R2", "index": 1, "name": "Степень экономического развития города"},
    {"id": "R3", "index": 2, "name": "Наличие прибыли у предприятия"},
    {"id": "R4", "index": 3, "name": "Доля современного оборудования на предприятии"},
]

# Карта всех 55 вспомогательных кубических функций: (номер f_idx, индекс уравнения eq_idx (1..15), аргумент K_arg (1..15))
FUNCTION_SPECS: List[Tuple[int, int, int]] = [
    # Eq 1: dK1/dt = -(f1(K10) * f2(K11) * f3(K14))
    (1, 1, 10), (2, 1, 11), (3, 1, 14),
    # Eq 2: dK2/dt = f4(K3)*f5(K7)*f6(K8)*f7(K9)*f8(K13) - (f9(K10)*f10(K11)*f11(K14)*f12(K15)*R1 + R2 + R3 + R4)
    (4, 2, 3), (5, 2, 7), (6, 2, 8), (7, 2, 9), (8, 2, 13),
    (9, 2, 10), (10, 2, 11), (11, 2, 14), (12, 2, 15),
    # Eq 3: dK3/dt = f13(K1) - (f14(K15)*R1 + R3 + R4)
    (13, 3, 1), (14, 3, 15),
    # Eq 4: dK4/dt = f15(K1)
    (15, 4, 1),
    # Eq 5: dK5/dt = f16(K1)*R2 - (R1)
    (16, 5, 1),
    # Eq 6: dK6/dt = R2 - (f17(K4)*f18(K11)*f19(K12)*f20(K14)*R1)
    (17, 6, 4), (18, 6, 11), (19, 6, 12), (20, 6, 14),
    # Eq 7: dK7/dt = f21(K5)*f22(K6)*f23(K13)*f24(K15)*R1 + R2 + R3
    (21, 7, 5), (22, 7, 6), (23, 7, 13), (24, 7, 15),
    # Eq 8: dK8/dt = f25(K5)*f26(K6)*f27(K11)*f28(K13)*f29(K14)*f30(K15)*R1 + R2 + R3
    (25, 8, 5), (26, 8, 6), (27, 8, 11), (28, 8, 13), (29, 8, 14), (30, 8, 15),
    # Eq 9: dK9/dt = f31(K3)*f32(K13)*R2 - (f33(K10)*f34(K11)*f35(K14)*R1)
    (31, 9, 3), (32, 9, 13), (33, 9, 10), (34, 9, 11), (35, 9, 14),
    # Eq 10: dK10/dt = f36(K3)*f37(K9)*f38(K15)*R1 + R2 + R3 + R4
    (36, 10, 3), (37, 10, 9), (38, 10, 15),
    # Eq 11: dK11/dt = f39(K3)*f40(K13)*f41(K14)*R1 + R2 + R3 - (f42(K15)*R4)
    (39, 11, 3), (40, 11, 13), (41, 11, 14), (42, 11, 15),
    # Eq 12: dK12/dt = f43(K11)*f44(K13)*f45(K14)*R1 + R2 + R3 - (f46(K15))
    (43, 12, 11), (44, 12, 13), (45, 12, 14), (46, 12, 15),
    # Eq 13: dK13/dt = f47(K2)*f48(K3)*R2
    (47, 13, 2), (48, 13, 3),
    # Eq 14: dK14/dt = f49(K11)*f50(K12)*f51(K13)*R1 + R2
    (49, 14, 11), (50, 14, 12), (51, 14, 13),
    # Eq 15: dK15/dt = f52(K2)*f53(K3)*f54(K13)*f55(K14)*R1 + R2
    (52, 15, 2), (53, 15, 3), (54, 15, 13), (55, 15, 14),
]

# Структурированное описание всех 15 дифференциальных уравнений:
# Каждый элемент задаёт:
#   eq_idx: номер уравнения (1..15)
#   formula_str: исходная символьная запись из документа
#   pos_terms: список слагаемых со знаком '+', каждое слагаемое = {"funcs": [(f_id, k_id), ...], "r_mult": [r_id, ...], "r_only": r_id or None}
#   neg_terms: список слагаемых внутри вычитаемой скобки '-(...)', каждое слагаемое = {"funcs": [...], "r_mult": [...], "r_only": ...}
EQUATION_STRUCTURES: List[Dict] = [
    {
        "eq_idx": 1,
        "formula_str": "dK<sub>1</sub>(t)/dt = -(f<sub>1</sub>(K<sub>10</sub>(t)) · f<sub>2</sub>(K<sub>11</sub>(t)) · f<sub>3</sub>(K<sub>14</sub>(t)))",
        "pos_terms": [],
        "neg_terms": [
            {"funcs": [(1, 10), (2, 11), (3, 14)], "r_mult": [], "r_only": None},
        ],
    },
    {
        "eq_idx": 2,
        "formula_str": "dK<sub>2</sub>(t)/dt = f<sub>4</sub>(K<sub>3</sub>(t))·f<sub>5</sub>(K<sub>7</sub>(t))·f<sub>6</sub>(K<sub>8</sub>(t))·f<sub>7</sub>(K<sub>9</sub>(t))·f<sub>8</sub>(K<sub>13</sub>(t)) - (f<sub>9</sub>(K<sub>10</sub>(t))·f<sub>10</sub>(K<sub>11</sub>(t))·f<sub>11</sub>(K<sub>14</sub>(t))·f<sub>12</sub>(K<sub>15</sub>(t)) × R<sub>1</sub>(t) + R<sub>2</sub>(t) + R<sub>3</sub>(t) + R<sub>4</sub>(t))",
        "pos_terms": [
            {"funcs": [(4, 3), (5, 7), (6, 8), (7, 9), (8, 13)], "r_mult": [], "r_only": None},
        ],
        "neg_terms": [
            {"funcs": [(9, 10), (10, 11), (11, 14), (12, 15)], "r_mult": [1], "r_only": None},
            {"funcs": [], "r_mult": [], "r_only": 2},
            {"funcs": [], "r_mult": [], "r_only": 3},
            {"funcs": [], "r_mult": [], "r_only": 4},
        ],
    },
    {
        "eq_idx": 3,
        "formula_str": "dK<sub>3</sub>(t)/dt = f<sub>13</sub>(K<sub>1</sub>(t)) - (f<sub>14</sub>(K<sub>15</sub>(t)) × R<sub>1</sub>(t) + R<sub>3</sub>(t) + R<sub>4</sub>(t))",
        "pos_terms": [
            {"funcs": [(13, 1)], "r_mult": [], "r_only": None},
        ],
        "neg_terms": [
            {"funcs": [(14, 15)], "r_mult": [1], "r_only": None},
            {"funcs": [], "r_mult": [], "r_only": 3},
            {"funcs": [], "r_mult": [], "r_only": 4},
        ],
    },
    {
        "eq_idx": 4,
        "formula_str": "dK<sub>4</sub>(t)/dt = f<sub>15</sub>(K<sub>1</sub>(t))",
        "pos_terms": [
            {"funcs": [(15, 1)], "r_mult": [], "r_only": None},
        ],
        "neg_terms": [],
    },
    {
        "eq_idx": 5,
        "formula_str": "dK<sub>5</sub>(t)/dt = f<sub>16</sub>(K<sub>1</sub>(t)) × R<sub>2</sub>(t) - (R<sub>1</sub>(t))",
        "pos_terms": [
            {"funcs": [(16, 1)], "r_mult": [2], "r_only": None},
        ],
        "neg_terms": [
            {"funcs": [], "r_mult": [], "r_only": 1},
        ],
    },
    {
        "eq_idx": 6,
        "formula_str": "dK<sub>6</sub>(t)/dt = R<sub>2</sub>(t) - (f<sub>17</sub>(K<sub>4</sub>(t))·f<sub>18</sub>(K<sub>11</sub>(t))·f<sub>19</sub>(K<sub>12</sub>(t))·f<sub>20</sub>(K<sub>14</sub>(t)) × R<sub>1</sub>(t))",
        "pos_terms": [
            {"funcs": [], "r_mult": [], "r_only": 2},
        ],
        "neg_terms": [
            {"funcs": [(17, 4), (18, 11), (19, 12), (20, 14)], "r_mult": [1], "r_only": None},
        ],
    },
    {
        "eq_idx": 7,
        "formula_str": "dK<sub>7</sub>(t)/dt = f<sub>21</sub>(K<sub>5</sub>(t))·f<sub>22</sub>(K<sub>6</sub>(t))·f<sub>23</sub>(K<sub>13</sub>(t))·f<sub>24</sub>(K<sub>15</sub>(t)) × R<sub>1</sub>(t) + R<sub>2</sub>(t) + R<sub>3</sub>(t)",
        "pos_terms": [
            {"funcs": [(21, 5), (22, 6), (23, 13), (24, 15)], "r_mult": [1], "r_only": None},
            {"funcs": [], "r_mult": [], "r_only": 2},
            {"funcs": [], "r_mult": [], "r_only": 3},
        ],
        "neg_terms": [],
    },
    {
        "eq_idx": 8,
        "formula_str": "dK<sub>8</sub>(t)/dt = f<sub>25</sub>(K<sub>5</sub>(t))·f<sub>26</sub>(K<sub>6</sub>(t))·f<sub>27</sub>(K<sub>11</sub>(t))·f<sub>28</sub>(K<sub>13</sub>(t))·f<sub>29</sub>(K<sub>14</sub>(t))·f<sub>30</sub>(K<sub>15</sub>(t)) × R<sub>1</sub>(t) + R<sub>2</sub>(t) + R<sub>3</sub>(t)",
        "pos_terms": [
            {"funcs": [(25, 5), (26, 6), (27, 11), (28, 13), (29, 14), (30, 15)], "r_mult": [1], "r_only": None},
            {"funcs": [], "r_mult": [], "r_only": 2},
            {"funcs": [], "r_mult": [], "r_only": 3},
        ],
        "neg_terms": [],
    },
    {
        "eq_idx": 9,
        "formula_str": "dK<sub>9</sub>(t)/dt = f<sub>31</sub>(K<sub>3</sub>(t))·f<sub>32</sub>(K<sub>13</sub>(t)) × R<sub>2</sub>(t) - (f<sub>33</sub>(K<sub>10</sub>(t))·f<sub>34</sub>(K<sub>11</sub>(t))·f<sub>35</sub>(K<sub>14</sub>(t)) × R<sub>1</sub>(t))",
        "pos_terms": [
            {"funcs": [(31, 3), (32, 13)], "r_mult": [2], "r_only": None},
        ],
        "neg_terms": [
            {"funcs": [(33, 10), (34, 11), (35, 14)], "r_mult": [1], "r_only": None},
        ],
    },
    {
        "eq_idx": 10,
        "formula_str": "dK<sub>10</sub>(t)/dt = f<sub>36</sub>(K<sub>3</sub>(t))·f<sub>37</sub>(K<sub>9</sub>(t))·f<sub>38</sub>(K<sub>15</sub>(t)) × R<sub>1</sub>(t) + R<sub>2</sub>(t) + R<sub>3</sub>(t) + R<sub>4</sub>(t)",
        "pos_terms": [
            {"funcs": [(36, 3), (37, 9), (38, 15)], "r_mult": [1], "r_only": None},
            {"funcs": [], "r_mult": [], "r_only": 2},
            {"funcs": [], "r_mult": [], "r_only": 3},
            {"funcs": [], "r_mult": [], "r_only": 4},
        ],
        "neg_terms": [],
    },
    {
        "eq_idx": 11,
        "formula_str": "dK<sub>11</sub>(t)/dt = f<sub>39</sub>(K<sub>3</sub>(t))·f<sub>40</sub>(K<sub>13</sub>(t))·f<sub>41</sub>(K<sub>14</sub>(t)) × R<sub>1</sub>(t) + R<sub>2</sub>(t) + R<sub>3</sub>(t) - (f<sub>42</sub>(K<sub>15</sub>(t)) × R<sub>4</sub>(t))",
        "pos_terms": [
            {"funcs": [(39, 3), (40, 13), (41, 14)], "r_mult": [1], "r_only": None},
            {"funcs": [], "r_mult": [], "r_only": 2},
            {"funcs": [], "r_mult": [], "r_only": 3},
        ],
        "neg_terms": [
            {"funcs": [(42, 15)], "r_mult": [4], "r_only": None},
        ],
    },
    {
        "eq_idx": 12,
        "formula_str": "dK<sub>12</sub>(t)/dt = f<sub>43</sub>(K<sub>11</sub>(t))·f<sub>44</sub>(K<sub>13</sub>(t))·f<sub>45</sub>(K<sub>14</sub>(t)) × R<sub>1</sub>(t) + R<sub>2</sub>(t) + R<sub>3</sub>(t) - (f<sub>46</sub>(K<sub>15</sub>(t)))",
        "pos_terms": [
            {"funcs": [(43, 11), (44, 13), (45, 14)], "r_mult": [1], "r_only": None},
            {"funcs": [], "r_mult": [], "r_only": 2},
            {"funcs": [], "r_mult": [], "r_only": 3},
        ],
        "neg_terms": [
            {"funcs": [(46, 15)], "r_mult": [], "r_only": None},
        ],
    },
    {
        "eq_idx": 13,
        "formula_str": "dK<sub>13</sub>(t)/dt = f<sub>47</sub>(K<sub>2</sub>(t))·f<sub>48</sub>(K<sub>3</sub>(t)) × R<sub>2</sub>(t)",
        "pos_terms": [
            {"funcs": [(47, 2), (48, 3)], "r_mult": [2], "r_only": None},
        ],
        "neg_terms": [],
    },
    {
        "eq_idx": 14,
        "formula_str": "dK<sub>14</sub>(t)/dt = f<sub>49</sub>(K<sub>11</sub>(t))·f<sub>50</sub>(K<sub>12</sub>(t))·f<sub>51</sub>(K<sub>13</sub>(t)) × R<sub>1</sub>(t) + R<sub>2</sub>(t)",
        "pos_terms": [
            {"funcs": [(49, 11), (50, 12), (51, 13)], "r_mult": [1], "r_only": None},
            {"funcs": [], "r_mult": [], "r_only": 2},
        ],
        "neg_terms": [],
    },
    {
        "eq_idx": 15,
        "formula_str": "dK<sub>15</sub>(t)/dt = f<sub>52</sub>(K<sub>2</sub>(t))·f<sub>53</sub>(K<sub>3</sub>(t))·f<sub>54</sub>(K<sub>13</sub>(t))·f<sub>55</sub>(K<sub>14</sub>(t)) × R<sub>1</sub>(t) + R<sub>2</sub>(t)",
        "pos_terms": [
            {"funcs": [(52, 2), (53, 3), (54, 13), (55, 14)], "r_mult": [1], "r_only": None},
            {"funcs": [], "r_mult": [], "r_only": 2},
        ],
        "neg_terms": [],
    },
]


def build_sign_matrix() -> Dict:
    col_labels = [f"K<sub>{i}</sub>" for i in range(1, 16)] + [f"R<sub>{j}</sub>" for j in range(1, 5)]
    row_labels = [f"K<sub>{i}</sub>" for i in range(1, 16)]
    matrix = [[0 for _ in range(19)] for _ in range(15)]
    consistent = True

    for eq in EQUATION_STRUCTURES:
        r_idx = eq["eq_idx"] - 1
        for term in eq["pos_terms"]:
            for _, k_id in term["funcs"]:
                c_idx = k_id - 1
                if matrix[r_idx][c_idx] == -1:
                    consistent = False
                matrix[r_idx][c_idx] = 1
            for r_id in term["r_mult"]:
                c_idx = 15 + (r_id - 1)
                if matrix[r_idx][c_idx] == -1:
                    consistent = False
                matrix[r_idx][c_idx] = 1
            if term["r_only"] is not None:
                c_idx = 15 + (term["r_only"] - 1)
                if matrix[r_idx][c_idx] == -1:
                    consistent = False
                matrix[r_idx][c_idx] = 1

        for term in eq["neg_terms"]:
            for _, k_id in term["funcs"]:
                c_idx = k_id - 1
                if matrix[r_idx][c_idx] == 1:
                    consistent = False
                matrix[r_idx][c_idx] = -1
            for r_id in term["r_mult"]:
                c_idx = 15 + (r_id - 1)
                if matrix[r_idx][c_idx] == 1:
                    consistent = False
                matrix[r_idx][c_idx] = -1
            if term["r_only"] is not None:
                c_idx = 15 + (term["r_only"] - 1)
                if matrix[r_idx][c_idx] == 1:
                    consistent = False
                matrix[r_idx][c_idx] = -1

    return {
        "rows": 15,
        "cols": 19,
        "row_labels": row_labels,
        "col_labels": col_labels,
        "matrix": matrix,
        "valid": consistent and len(matrix) == 15 and len(matrix[0]) == 19,
    }
