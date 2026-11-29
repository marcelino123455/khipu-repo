"""Busca la estructura de Huánuco con alineamientos y nulos reproducibles."""

import argparse
import csv
import json
import math
import os
import sqlite3
import time
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

SEED = 2026
CONFIG = {
    "version": "v2",
    "weights": (3, 2, 1),
    "alternate_weights": ((2, 2, 2), (1, 3, 1)),
    "tau": math.log10(1.5),
    "gap_open": 3,
    "gap_extend": 1,
    "scale_min": 1 / 40,
    "alternate_scale_min": 3 / 40,
    "scale_max": 10,
    "log_scale_step": 1 / 12,
    "base_unit": 40,
    "min_cords": 8,
    "min_values": 4,
    "min_query_coverage": 0.5,
    "min_value_coverage": 0.5,
    "permutations": 500,
    "quick_permutations": 50,
    "null_corpora": 200,
    "global_alpha": 0.05,
    "e_threshold": 0.05,
    "q_threshold": 0.10,
    "decoy_threshold": 0.05,
    "decoys": 199,
    "quick_decoys": 49,
    "decoys_with_permutations": 20,
    "quick_decoys_with_permutations": 5,
    "calibration_levels": (0.5, 0.2, 0.05, 0.01, 0.001),
    "control_replicates": 50,
    "negative_replicates": 300,
}

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
os.environ["MPLCONFIGDIR"] = str(ROOT / "__pycache__" / "matplotlib")

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from numba import get_num_threads, njit, prange, set_num_threads
from scipy.optimize import linear_sum_assignment, minimize
from scipy.stats import gumbel_r, kendalltau, rankdata

NEG_INF = -np.inf
BLOCKS = {
    "estatal": (*range(1, 7), 25),
    "local": (*range(7, 22), 26),
    "relleno": (22, 23, 24),
}
PREVIOUS_TOP = {
    "try-1": ("QU0055", "QU0226", "QU0298", "QU0458", "QU0219"),
    "try-2": ("QU0300", "QU0263", "QU0175", "QU0329", "QU0375"),
}
CSV_FIELDS = (
    "quipu_id", "okr_id", "record_index", "n_cuerdas", "S*", "s*", "unidad_implicita",
    "p", "q_BH", "E", "cobertura_consulta", "cobertura_valores", "tramo_objetivo",
    "estatal_suma", "local_suma", "razon", "bloques_incompletos", "cierre_q25_q26",
    "color_biyeccion", "p_color", "evaluable", "motivo_no_evaluable",
    "rank", "n_valores_conocidos", "n_colores_conocidos", "n_fronteras_desconocidas",
    "p_gumbel_ficha", "q_BH_gumbel", "p_gumbel_comun", "E_comun", "S*/S_max",
    "p_senuelo", "senuelos_media", "senuelos_max", "S_invertida", "escala_en_borde",
    "pares_alineados", "pares_valor_conocido", "relleno_suma",
    "detalle_bloques_incompletos", "mapeo_colores", "pares_color", "permutaciones_color",
    "S_local", "s_local", "tramo_consulta_local", "tramo_objetivo_local",
    "E_unidad3", "S_invertida_sobre_S",
)


@dataclass
class Record:
    quipu_id: str
    okr_id: str | None
    record_index: int
    orders: tuple
    values: tuple
    colors: tuple
    groups: tuple
    ends: np.ndarray


@dataclass
class Hit:
    record: Record
    row: dict
    mapping: np.ndarray
    components: list
    repeats: np.ndarray


@dataclass
class Target:
    payload: np.ndarray
    ends: np.ndarray
    encoded: np.ndarray
    shuffles: np.ndarray


@dataclass
class ControlSummary:
    n: int
    e_hits: int
    empirical_hits: int
    median: float


@dataclass
class Validation:
    observed: int
    corpus_counts: np.ndarray
    global_p: float
    decoy_counts: np.ndarray
    reverse_count: int
    common_fit: tuple
    heldout: np.ndarray
    heldout_common: np.ndarray
    recall: dict
    negative_p: np.ndarray
    negative_rejected: int
    comparisons: dict
    sensitivity_e_counts: dict


def read_records():
    """Lee el inventario completo y conserva separadas las fichas de un mismo QU."""
    with closing(sqlite3.connect(f"file:{REPO / 'data/medium/quipus.sqlite'}?mode=ro", uri=True)) as db:
        inventory = db.execute("""
            SELECT q.quipu_id, kh.value, CAST(kh.key AS INTEGER) + 1
            FROM quipu q JOIN json_each(q.okr_ids) kh
            WHERE q.quipu_id != 'QU1001'
            ORDER BY q.quipu_id, CAST(kh.key AS INTEGER)
        """).fetchall()
        cords = {}
        for quipu, index, *cord in db.execute("""
            SELECT quipu_id, record_index, recorded_order, total_value, color_pattern, okr_group_id
            FROM cord WHERE okr_level = 1 AND quipu_id != 'QU1001'
            ORDER BY quipu_id, record_index, recorded_order, cord_id
        """):
            cords.setdefault((quipu, index), []).append(cord)

    records = []
    for quipu, okr, index in inventory:
        rows = cords.pop((quipu, index), [])
        # El fin de un grupo conocido es su última aparición en el orden de la ficha.
        last = {row[3]: i for i, row in enumerate(rows) if row[3] and row[3] > 0}
        records.append(make_record(quipu, okr, index, rows, last))
    if cords:
        raise ValueError(f"Hay cuerdas sin ficha en el inventario: {list(cords)}")

    with closing(sqlite3.connect(f"file:{REPO / 'data/huanuco/quipus.sqlite'}?mode=ro", uri=True)) as db:
        rows = db.execute("""
            SELECT c.recorded_order, c.total_value, c.color_pattern, g.model_group
            FROM cord c
            JOIN model_group_spacing g ON c.quipu_id = g.quipu_id
                AND c.recorded_order BETWEEN g.first_order AND g.last_order
            WHERE c.quipu_id = 'QU1001' AND c.record_index = 1 AND c.okr_level = 1
            ORDER BY c.recorded_order, c.cord_id
        """).fetchall()
        last = {group: stop - 1 for group, stop in db.execute("""
            SELECT model_group, last_order FROM model_group_spacing WHERE quipu_id = 'QU1001'
        """)}
    query = make_record("QU1001", None, 1, rows, last)
    if query.orders != tuple(range(1, 27)) or any(v is None for v in query.values):
        raise ValueError("QU1001 debe tener 26 cuerdas de nivel 1 ordenadas y con valor")
    return query, records


def make_record(quipu, okr, index, rows, last):
    orders, values, colors, groups = zip(*rows) if rows else ((), (), (), ())
    ends = np.array([int(last[g] == i) if g in last else -1 for i, g in enumerate(groups)],
                    dtype=np.int8)
    return Record(quipu, okr, index, orders, values, tuple(c or None for c in colors), groups, ends)


class Encoding:
    """El índice cero de los diccionarios representa un dato ausente."""

    def __init__(self, records):
        self.values = (None, *sorted({v for r in records for v in r.values if v is not None}))
        self.colors = (None, *sorted({c for r in records for c in r.colors if c is not None}))
        self.value_ids = {v: i for i, v in enumerate(self.values)}
        self.color_ids = {c: i for i, c in enumerate(self.colors)}
        self.mottled = np.array([bool(c and ":" in c) for c in self.colors], dtype=np.int32)

    def encode(self, record):
        values = [self.value_ids[v] for v in record.values]
        colors = [self.color_ids[c] for c in record.colors]
        return np.column_stack((values, colors, self.mottled[colors])).astype(np.int32)


def scale_grid(minimum):
    maximum = CONFIG["scale_max"]
    step = CONFIG["log_scale_step"]
    first = math.ceil(math.log10(minimum) / step)
    last = math.floor(math.log10(maximum) / step)
    # Los puntos interiores son k/12. Los extremos se incorporan exactamente.
    return np.unique(np.r_[minimum, 10.0 ** (np.arange(first, last + 1) * step), maximum])


def score_tables(query, query_payload, encoding, scales, weights):
    """Precalcula los aportes para todos los valores y estados del corpus."""
    wv = weights[1]
    scaled = np.array(query.values)[:, None] * scales
    tau = CONFIG["tau"] + np.log10(1 + 1 / scaled)
    logs = np.log10(np.array(encoding.values[1:]))[:, None, None]
    numeric = np.zeros((len(encoding.values), *scaled.shape))
    numeric[1:] = np.clip(wv * (1 - np.abs(logs - np.log10(scaled)) / tau), -wv, wv)

    pos, color = structure_tables(states(query_payload, query.ends), weights)
    return numeric, pos, color


def structure_tables(query_states, weights):
    wp, _, wc = weights
    qe, qr, qm = decode_states(query_states)
    te, tr, tm = (part[:, None] for part in decode_states(np.arange(18)))
    pos = np.where((te < 0) | (qe < 0), 0,
                   np.where((te == 1) & (qe == 1), wp, np.where(te != qe, -wp / 2, 0)))
    color = np.where((tr < 0) | (qr < 0), 0, np.where(tr == qr, wc, -wc / 2))
    color += (tm * qm) * (wc / 2)
    return pos, color


def decode_states(encoded):
    return encoded // 6 - 1, (encoded % 6) // 2 - 1, encoded % 2


@njit(cache=True)
def states(payload, ends):
    """Codifica fin de grupo, igualdad con la cuerda anterior y jaspeado."""
    result = np.empty(len(payload), dtype=np.int8)
    previous = 0
    for j in range(len(payload)):
        color = payload[j, 1]
        repeat = 0
        if color != 0 and previous != 0:
            repeat = 2 if color == previous else 1
        result[j] = (ends[j] + 1) * 6 + repeat * 2 + payload[j, 2]
        previous = color
    return result


@njit(cache=True)
def max_scores(payload, target_states, numeric, structure, gap_open, gap_extend, local):
    """Puntúa todas las escalas, conservando solo la última columna del DP.

    H recoge el mejor camino, I un hueco en Q y D un hueco en T. El bucle
    interior recorre escalas contiguas, que el compilador puede vectorizar.
    """
    _, m, k = numeric.shape
    h = np.zeros((m + 1, k))
    insertion = np.full((m + 1, k), NEG_INF)
    diagonal = np.empty(k)
    deletion = np.empty(k)
    best = np.zeros(k)
    if not local:
        for i in range(1, m + 1):
            h[i, :] = -gap_open - (i - 1) * gap_extend
        best[:] = h[m, :]

    for j in range(len(payload)):
        value = payload[j, 0]
        state = target_states[j]
        diagonal[:] = 0
        deletion[:] = NEG_INF
        for i in range(1, m + 1):
            position_color = structure[state, i - 1]
            for s in range(k):
                left = h[i, s]
                ins = max(left - gap_open, insertion[i, s] - gap_extend)
                delete = max(h[i - 1, s] - gap_open, deletion[s] - gap_extend)
                match = diagonal[s] + (position_color + numeric[value, i - 1, s])
                score = max(match, delete, ins)
                if local:
                    score = max(score, 0.0)
                    best[s] = max(best[s], score)
                diagonal[s] = left
                insertion[i, s] = ins
                deletion[s] = delete
                h[i, s] = score
        if not local:
            for s in range(k):
                best[s] = max(best[s], h[m, s])
    return best


@njit(cache=True)
def traceback(payload, encoded, numeric, structure, scale, gap_open, gap_extend, local):
    """Reconstruye el camino en una escala, con desempate diagonal, D, I."""
    _, m, _ = numeric.shape
    n = len(payload)
    h = np.zeros((m + 1, n + 1))
    d = np.full_like(h, NEG_INF)
    ins = np.full_like(h, NEG_INF)
    if not local:
        for i in range(1, m + 1):
            h[i, 0] = -gap_open - (i - 1) * gap_extend
            d[i, 0] = h[i, 0]
    end_i, end_j = (0, 0) if local else (m, 0)
    best = h[end_i, end_j]
    for j in range(1, n + 1):
        val = payload[j - 1, 0]
        state = encoded[j - 1]
        for i in range(1, m + 1):
            ins[i, j] = max(h[i, j - 1] - gap_open, ins[i, j - 1] - gap_extend)
            d[i, j] = max(h[i - 1, j] - gap_open, d[i - 1, j] - gap_extend)
            match = h[i - 1, j - 1] + (structure[state, i - 1] + numeric[val, i - 1, scale])
            score = max(match, d[i, j], ins[i, j])
            h[i, j] = max(0.0, score) if local else score
            if (local or i == m) and h[i, j] > best:
                end_i, end_j, best = i, j, h[i, j]

    mapping = np.full(m, -1, dtype=np.int32)
    i, j = end_i, end_j
    mode = 0
    while i > 0 and j > 0:
        if mode == 0:
            if local and h[i, j] == 0:
                break
            pair = structure[encoded[j - 1], i - 1] + numeric[payload[j - 1, 0], i - 1, scale]
            if h[i, j] == h[i - 1, j - 1] + pair:
                mapping[i - 1] = j - 1
                i -= 1
                j -= 1
                continue
            mode = 1 if h[i, j] == d[i, j] else 2
        if mode == 1:
            if d[i, j] == h[i - 1, j] - gap_open:
                mode = 0
            i -= 1
        else:
            if ins[i, j] == h[i, j - 1] - gap_open:
                mode = 0
            j -= 1
    return best, mapping


@njit(cache=True, parallel=True)
def permuted_alignments(payload, ends, permutations, numeric, structure, gap_open, gap_extend):
    scores = np.empty(len(permutations))
    paired_colors = np.zeros((len(permutations), numeric.shape[1]), dtype=np.int32)
    for b in prange(len(permutations)):
        shuffled = payload[permutations[b]]
        encoded = states(shuffled, ends)
        all_scores = max_scores(shuffled, encoded, numeric, structure, gap_open, gap_extend, False)
        scale = np.argmax(all_scores)
        scores[b], mapping = traceback(shuffled, encoded, numeric, structure, scale,
                                      gap_open, gap_extend, False)
        for i in range(len(mapping)):
            if mapping[i] >= 0:
                paired_colors[b, i] = shuffled[mapping[i], 1]
    return scores, paired_colors


@njit(cache=True, parallel=True)
def permuted_scores(payload, ends, permutations, numeric, structure, gap_open, gap_extend):
    result = np.empty(len(permutations))
    for b in prange(len(permutations)):
        shuffled = payload[permutations[b]]
        result[b] = max_scores(shuffled, states(shuffled, ends), numeric, structure,
                               gap_open, gap_extend, False).max()
    return result


def optimum(payload, encoded, numeric, structure, local=False, with_path=True):
    gaps = CONFIG["gap_open"], CONFIG["gap_extend"]
    scores = max_scores(payload, encoded, numeric, structure, *gaps, local)
    index = int(scores.argmax())
    score = scores[index]
    mapping = None
    if with_path:
        traced, mapping = traceback(payload, encoded, numeric, structure, index, *gaps, local)
        if traced != score:
            raise RuntimeError(f"El score sin traza ({score}) difiere de la traza ({traced})")
    return score, index, mapping


def self_control(query, payload, tables, scales):
    ends, repeats, mottled = decode_states(states(payload, query.ends))
    wp, wv, wc = CONFIG["weights"]
    components = (wp * np.count_nonzero(ends == 1),
                  wv * np.count_nonzero(payload[:, 0]),
                  wc * (np.count_nonzero(repeats >= 0) + 0.5 * mottled.sum()))
    maximum = float(sum(components))
    numeric, position, color = tables
    score, scale, mapping = optimum(payload, states(payload, query.ends), numeric, position + color)
    if (not np.array_equal(mapping, np.arange(len(query.orders))) or scales[scale] != 1
            or not math.isclose(score, maximum, rel_tol=0, abs_tol=1e-10)):
        raise AssertionError(f"El autocontrol dio S={score}, s={scales[scale]} y traza={mapping}")
    return maximum, components


def color_assignment(query_colors, target_colors, names=None):
    valid = (query_colors != 0) & (target_colors != 0)
    if not valid.any():
        return None, 0, {}
    q_codes, q_inv = np.unique(query_colors[valid], return_inverse=True)
    t_codes, t_inv = np.unique(target_colors[valid], return_inverse=True)
    counts = np.bincount(q_inv * len(t_codes) + t_inv,
                         minlength=len(q_codes) * len(t_codes)).reshape(len(q_codes), len(t_codes))
    qi, ti = linear_sum_assignment(counts, maximize=True)
    paired = int(valid.sum())
    mapping = {}
    if names is not None:
        mapping = {names[q_codes[i]]: names[t_codes[j]] for i, j in zip(qi, ti) if counts[i, j]}
    return counts[qi, ti].sum() / paired, paired, mapping


def span(orders, indices):
    if len(indices) == 0:
        return ""
    first, last = (orders[indices[0]], orders[indices[-1]])
    return f"{first if first is not None else '?'}–{last if last is not None else '?'}"


def block_diagnostics(query, target, mapping):
    values = {order: target.values[t] if t >= 0 else None for order, t in zip(query.orders, mapping)}
    incomplete = {}
    sums = {}
    for name, orders in BLOCKS.items():
        missing = [f"Q{q} ({'deleción' if mapping[q - 1] < 0 else 'valor NULL'})"
                   for q in orders if values[q] is None]
        sums[f"{name}_suma"] = None if missing else sum(values[q] for q in orders)
        if missing:
            incomplete[name] = missing
    part_a, part_b = sums["estatal_suma"], sums["local_suma"]
    closing = None if values[25] is None or values[26] is None else values[25] == values[26]
    return {
        **sums,
        "razon": part_a / part_b if part_a is not None and part_b else None,
        "bloques_incompletos": ", ".join(incomplete),
        "detalle_bloques_incompletos": json.dumps(incomplete, ensure_ascii=False) if incomplete else "",
        "cierre_q25_q26": closing,
    }


def record_info(record):
    n = len(record.orders)
    known = sum(v is not None for v in record.values)
    reasons = []
    if n < CONFIG["min_cords"]:
        reasons.append(f"{n} cuerdas de nivel 1 (< {CONFIG['min_cords']})")
    if known < CONFIG["min_values"]:
        reasons.append(f"{known} valores conocidos (< {CONFIG['min_values']})")
    return {
        "quipu_id": record.quipu_id, "okr_id": record.okr_id, "record_index": record.record_index,
        "n_cuerdas": n, "n_valores_conocidos": known,
        "n_colores_conocidos": sum(c is not None for c in record.colors),
        "n_fronteras_desconocidas": int(np.count_nonzero(record.ends < 0)),
        "evaluable": not reasons, "motivo_no_evaluable": "; ".join(reasons),
    }


def make_target(payload, ends, permutations, rng):
    shuffles = np.array([rng.permutation(len(payload)) for _ in range(permutations)], dtype=np.int32)
    return Target(payload, ends, states(payload, ends), shuffles)


def evaluate(query, query_payload, record, row, target, encoding, tables, scales):
    numeric, pos, color = tables
    structure = pos + color
    payload, encoded = target.payload, target.encoded
    score, scale, mapping = optimum(payload, encoded, numeric, structure)
    local, local_scale, local_mapping = optimum(payload, encoded, numeric, structure, local=True)
    aligned = np.flatnonzero(mapping >= 0)
    target_indices = mapping[aligned]
    known = int(np.count_nonzero(payload[target_indices, 0]))
    matched_colors = np.zeros(len(mapping), dtype=np.int32)
    matched_colors[aligned] = payload[target_indices, 1]
    fraction, n_colors, color_map = color_assignment(query_payload[:, 1], matched_colors, encoding.colors)
    components = [(pos[encoded[j], i], numeric[payload[j, 0], i, scale], color[encoded[j], i])
                  if j >= 0 else None for i, j in enumerate(mapping)]

    null, null_colors = permuted_alignments(payload, target.ends, target.shuffles, numeric, structure,
                                          CONFIG["gap_open"], CONFIG["gap_extend"])
    color_p, color_b = None, None
    if fraction is not None:
        fractions = [color_assignment(query_payload[:, 1], c)[0] for c in null_colors]
        valid_fractions = [f for f in fractions if f is not None]
        color_b = len(valid_fractions)
        if color_b:
            color_p = (1 + sum(f >= fraction for f in valid_fractions)) / (color_b + 1)

    row.update({
        "S*": score, "s*": scales[scale], "unidad_implicita": CONFIG["base_unit"] * scales[scale],
        "p": (1 + np.count_nonzero(null >= score)) / (len(null) + 1),
        "cobertura_consulta": len(aligned) / len(mapping),
        "cobertura_valores": known / len(aligned) if len(aligned) else None,
        "pares_alineados": len(aligned), "pares_valor_conocido": known,
        "tramo_objetivo": span(record.orders, target_indices),
        "color_biyeccion": fraction, "p_color": color_p, "pares_color": n_colors,
        "mapeo_colores": json.dumps(color_map, ensure_ascii=False) if color_map else "",
        "permutaciones_color": color_b,
        "escala_en_borde": scale in (0, len(scales) - 1),
        "S_local": local, "s_local": scales[local_scale],
        "tramo_consulta_local": span(query.orders, np.flatnonzero(local_mapping >= 0)),
        "tramo_objetivo_local": span(record.orders, local_mapping[local_mapping >= 0]),
        **block_diagnostics(query, record, mapping),
    })
    return Hit(record, row, mapping, components, decode_states(encoded)[1]), null


def gumbel_fit(lengths, null):
    log_n = np.log(lengths)
    center = log_n.mean()
    x = log_n - center
    b, a = np.polyfit(x, null.mean(axis=1), 1)
    residuals = null - (a + b * x[:, None])
    beta = residuals.std() * np.sqrt(6) / np.pi
    initial = (a - np.euler_gamma * beta, b, np.log(beta))

    def objective(parameters):
        a, b, log_beta = parameters
        with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
            beta = np.exp(log_beta)
            z = (null - (a + b * x)[:, None]) / beta
            exp_z = np.exp(-z)
            nll = log_beta + (z + exp_z).mean()
            if not np.isfinite(nll):
                return np.inf, np.zeros(3)
            dmu = (exp_z.mean(axis=1) - 1) / beta
            gradient = (dmu.mean(), (dmu * x).mean(), 1 + (z * (exp_z - 1)).mean())
        return nll, gradient

    fit = minimize(objective, initial, jac=True, method="L-BFGS-B",
                   options={"ftol": 1e-12, "gtol": 1e-8})
    if not fit.success:
        raise RuntimeError(f"No se ajustó la Gumbel: {fit.message}")
    a, b, log_beta = fit.x
    return float(a - b * center), float(b), float(np.exp(log_beta))


def survival(scores, lengths, fit):
    a, b, beta = fit
    return gumbel_r.sf(scores, loc=a + b * np.log(lengths), scale=beta)


def empirical_tail(scores, null):
    return (1 + np.count_nonzero(null >= np.asarray(scores)[:, None], axis=1)) / (null.shape[1] + 1)


def record_tail(scores, null):
    """Estima la cola Gumbel por ficha mediante media y desviación del nulo."""
    beta = null.std(axis=1) * np.sqrt(6) / np.pi
    mu = null.mean(axis=1) - np.euler_gamma * beta
    constant = np.ptp(null, axis=1) == 0
    probabilities = np.empty_like(scores, dtype=float)
    fitted = ~constant
    probabilities[fitted] = gumbel_r.sf(scores[fitted], loc=mu[fitted, None],
                                       scale=beta[fitted, None])
    # Con un nulo constante se conserva la resolución empírica.
    for i in np.flatnonzero(constant):
        probabilities[i] = (1 + null.shape[1] * (scores[i] <= null[i, 0])) / (null.shape[1] + 1)
    return probabilities


def calibration_fractions(probabilities):
    return [float(np.mean(probabilities <= level)) for level in CONFIG["calibration_levels"]]


def bh(p):
    order = np.argsort(p, kind="stable")
    adjusted = p[order] * len(p) / np.arange(1, len(p) + 1)
    result = np.empty_like(p)
    result[order] = np.minimum(1, np.minimum.accumulate(adjusted[::-1])[::-1])
    return result


def global_test(real, null, rng):
    joint = np.column_stack((real, null))
    # Cada columna puede hacer de observada y las demás de referencia.
    p = rankdata(-joint, method="max", axis=1) / joint.shape[1]
    significant = p <= CONFIG["global_alpha"]
    observed = int(significant[:, 0].sum())
    n = CONFIG["null_corpora"]
    if n <= null.shape[1]:
        counts = significant[:, 1:n + 1].sum(axis=0)
    else:
        sampled = rng.integers(1, joint.shape[1], size=(len(real), n))
        counts = significant[np.arange(len(real))[:, None], sampled].sum(axis=0)
    return observed, counts, (1 + np.count_nonzero(counts >= observed)) / (n + 1)


def synthetic_record(values, colors, ends):
    return Record("control", None, 1, range(1, len(values) + 1), tuple(values), tuple(colors),
                  (), np.asarray(ends, dtype=np.int8))


def build_controls(query, records, positive_rng, negative_rng):
    controls = {"QU1001 sin cambios": []}
    scales = (0.1, 0.5, 3)
    noises = (0.1, 0.25)
    insertions = (3, 6)
    missing_rates = (0.20, 0.40)
    population = [r for r in records if r.orders]
    pool = [(v, c, e) for r in population for v, c, e in zip(r.values, r.colors, r.ends)]
    color_codes = sorted({c for _, c, _ in pool if c} | set(query.colors))
    color_classes = [[c for c in color_codes if (":" in c) == mottled] for mottled in (False, True)]

    for _ in range(CONFIG["control_replicates"]):
        background = population[positive_rng.integers(len(population))]
        index = positive_rng.integers(len(background.orders) + 1)
        variants = {"QU1001 sin cambios": (query.values, query.colors, query.ends)}
        for scale in scales:
            v = np.rint(np.array(query.values) * scale).astype(int)
            variants[f"Escala ×{scale:g}"] = (v, query.colors, query.ends)
        for sigma in noises:
            v = np.rint(np.array(query.values) * positive_rng.lognormal(0, sigma, len(query.orders)))
            variants[f"Ruido σ={sigma:g}"] = (np.maximum(1, v).astype(int), query.colors, query.ends)
        for count in insertions:
            values, colors, ends = list(query.values), list(query.colors), list(query.ends)
            slots = positive_rng.choice(len(query.orders), count, replace=False)
            for slot in sorted(slots, reverse=True):
                v, c, _ = pool[positive_rng.integers(len(pool))]
                values.insert(slot, v)
                colors.insert(slot, c)
                ends.insert(slot, 0)
            variants[f"{count} cuerdas residuales"] = (values, colors, ends)

        order = np.arange(len(query.orders))
        order[[6, 9, 7, 12]] = order[[9, 6, 12, 7]]
        variants["2 pares fuera de lugar"] = (
            [query.values[i] for i in order], [query.colors[i] for i in order], query.ends,
        )
        for rate in missing_rates:
            missing = positive_rng.choice(len(query.orders), round(rate * len(query.orders)), replace=False)
            v = [None if i in missing else value for i, value in enumerate(query.values)]
            variants[f"{rate:.0%} valores NULL"] = (v, query.colors, query.ends)
        remapped_label = "Colores remapeados"
        variants[remapped_label] = (query.values, query.colors, query.ends)

        for label, (values, colors, ends) in variants.items():
            combined_values = (*background.values[:index], *values, *background.values[index:])
            combined_colors = (*background.colors[:index], *colors, *background.colors[index:])
            combined_ends = np.r_[background.ends[:index], ends, background.ends[index:]]
            if label == remapped_label:
                # La biyección conserva las clases de jaspeado, incluidas las uniones con la ficha.
                color_map = {a: b for group in color_classes
                             for a, b in zip(group, positive_rng.permutation(group))}
                combined_colors = tuple(color_map.get(c) for c in combined_colors)
            controls.setdefault(label, []).append(synthetic_record(combined_values, combined_colors,
                                                                  combined_ends))

    negative = []
    rejected = 0
    while len(negative) < CONFIG["negative_replicates"]:
        n = len(population[negative_rng.integers(len(population))].orders)
        values, colors, ends = zip(*(pool[i] for i in negative_rng.integers(len(pool), size=n)))
        candidate = synthetic_record(values, colors, ends)
        if record_info(candidate)["evaluable"]:
            negative.append(candidate)
        else:
            rejected += 1
    return controls, negative, rejected


def score_targets(targets, numeric, structure, with_null=True):
    real = np.array([optimum(t.payload, t.encoded, numeric, structure, with_path=False)[0]
                     for t in targets])
    null = None
    if with_null:
        gaps = CONFIG["gap_open"], CONFIG["gap_extend"]
        null = np.array([permuted_scores(t.payload, t.ends, t.shuffles, numeric, structure, *gaps)
                         for t in targets])
    return real, null


def evaluate_controls(controls, negative, encoding, tables, permutations, seed, n_tested):
    numeric, pos, color = tables
    structure = pos + color
    seeds = seed.spawn(len(controls) + 1)

    def scores(records, shuffle_seed):
        rng = np.random.default_rng(shuffle_seed)
        targets = [make_target(encoding.encode(r), r.ends, permutations, rng) for r in records]
        return score_targets(targets, numeric, structure)

    results = {}
    for (label, records), shuffle_seed in zip(controls.items(), seeds):
        # El control remapeado comparte mezclas con su réplica base para verificar la invariancia.
        remapped = label == "Colores remapeados"
        real, null = scores(records, seeds[0] if remapped else shuffle_seed)
        p_ficha = record_tail(real[:, None], null).ravel()
        p_emp = empirical_tail(real, null)
        results[label] = ControlSummary(
            len(real), int(np.count_nonzero(n_tested * p_ficha < CONFIG["e_threshold"])),
            int(np.count_nonzero(p_emp <= CONFIG["global_alpha"])), float(np.median(real)),
        )
        if label == "QU1001 sin cambios":
            baseline_real, baseline_null = real, null
        if remapped and (not np.array_equal(real, baseline_real) or not np.array_equal(null, baseline_null)):
            raise AssertionError("Renombrar colores dentro de su clase de jaspeado cambió algún S*")
    real, null = scores(negative, seeds[-1])
    p_negative = record_tail(real[:, None], null).ravel()
    return results, p_negative


def specificity(query, query_payload, targets, tables, real, quick, rng):
    k = CONFIG["quick_decoys" if quick else "decoys"]
    n_tested = CONFIG["quick_decoys_with_permutations" if quick else "decoys_with_permutations"]
    numeric = tables[0]
    weights = CONFIG["weights"]

    def evaluate_order(order, ends, with_null):
        pos, color = structure_tables(states(query_payload[order], ends), weights)
        reordered_values = np.ascontiguousarray(numeric[:, order, :])
        return score_targets(targets, reordered_values, pos + color, with_null=with_null)

    scores = np.empty((k, len(targets)))
    counts = []
    for i in range(k):
        scores[i], null = evaluate_order(rng.permutation(len(query.orders)), query.ends, i < n_tested)
        if null is not None:
            counts.append(np.count_nonzero(empirical_tail(scores[i], null) <= CONFIG["global_alpha"]))

    reverse = np.arange(len(query.orders) - 1, -1, -1)
    # Al invertir, los inicios originales pasan a ser fines.
    reverse_ends = np.r_[np.int8(1), query.ends[:-1]][::-1].copy()
    inverted, null = evaluate_order(reverse, reverse_ends, True)
    reverse_count = int(np.count_nonzero(empirical_tail(inverted, null) <= CONFIG["global_alpha"]))

    # El denominador K+1 corresponde a K consultas aleatorias. La invertida es un contraste fijo.
    p_decoy = (1 + np.count_nonzero(scores >= real, axis=0)) / (k + 1)
    return p_decoy, scores.mean(axis=0), scores.max(axis=0), inverted, np.array(counts), reverse_count


def sensitivity(hits, query, query_payload, encoding, scales, targets):
    main = np.array([h.row["E"] for h in hits])
    scores = np.array([h.row["S*"] for h in hits])
    orders = np.lexsort((-scores, main))
    primary = set(orders[:10])
    comparisons = {}
    e_counts = {}
    unit3 = "Unidad implícita ≥ 3"
    scenarios = [(str(w), w, scales) for w in CONFIG["alternate_weights"]]
    scenarios.append((unit3, CONFIG["weights"], scale_grid(CONFIG["alternate_scale_min"])))
    for label, weights, scenario_scales in scenarios:
        numeric, pos, color = score_tables(query, query_payload, encoding, scenario_scales, weights)
        real, null = score_targets(targets, numeric, pos + color)
        alt = record_tail(real[:, None], null).ravel()
        order = np.lexsort((-real, alt))
        shared = len(primary.intersection(order[:10]))
        comparisons[label] = (shared, float(kendalltau(main, alt).statistic))
        estimates = len(hits) * alt
        e_counts[label] = int(np.count_nonzero(estimates <= CONFIG["e_threshold"]))
        if label == unit3:
            for hit, e_value in zip(hits, estimates):
                hit.row["E_unidad3"] = e_value
    return comparisons, e_counts


def qualifies(row):
    return ((row["E"] <= CONFIG["e_threshold"] or row["q_BH_gumbel"] <= CONFIG["q_threshold"])
            and row["cobertura_consulta"] >= CONFIG["min_query_coverage"]
            and (row["cobertura_valores"] or 0) >= CONFIG["min_value_coverage"]
            and row["p_senuelo"] <= CONFIG["decoy_threshold"])


def best_per_quipu(hits):
    result = {}
    for hit in hits:
        result.setdefault(hit.record.quipu_id, hit)
    return list(result.values())


def write_csv(path, hits, excluded):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows([hit.row for hit in hits])
        writer.writerows(excluded)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick", action="store_true", help="50 permutaciones por ficha y salidas separadas")
    quick = parser.parse_args().quick
    start = time.perf_counter()
    out = ROOT / "out" / "quick" if quick else ROOT / "out"
    out.mkdir(parents=True, exist_ok=True)
    set_num_threads(min(get_num_threads(), 12))
    permutations = CONFIG["quick_permutations" if quick else "permutations"]
    seeds = np.random.SeedSequence(SEED).spawn(6)
    permutation_rng, global_rng, positive_rng, negative_rng = map(np.random.default_rng, seeds[:4])
    query, records = read_records()
    controls, negative, rejected = build_controls(query, records, positive_rng, negative_rng)
    extra = [r for variants in controls.values() for r in variants]
    encoding = Encoding([query, *records, *extra])
    query_payload = encoding.encode(query)
    scales = scale_grid(CONFIG["scale_min"])
    tables = score_tables(query, query_payload, encoding, scales, CONFIG["weights"])
    score_max, components = self_control(query, query_payload, tables, scales)

    hits, excluded, null, targets = [], [], [], []
    print(f"QuipuBLAST {CONFIG['version']} | autocontrol 26/26, s*=1, S*={score_max:g} | "
          f"{len(records)} fichas | {permutations} permutaciones por ficha", flush=True)
    for index, record in enumerate(records, 1):
        row = record_info(record)
        if row["evaluable"]:
            target = make_target(encoding.encode(record), record.ends, permutations, permutation_rng)
            hit, scores = evaluate(query, query_payload, record, row, target, encoding, tables, scales)
            hits.append(hit)
            null.append(scores)
            targets.append(target)
        else:
            excluded.append(row)
        if index % 100 == 0 or index == len(records):
            print(f"  Fichas procesadas {index}/{len(records)} ({time.perf_counter() - start:.1f} s)",
                  flush=True)

    print("Ajustes Gumbel y controles con permutaciones propias", flush=True)
    null = np.asarray(null)
    lengths = np.array([h.row["n_cuerdas"] for h in hits])
    real = np.array([h.row["S*"] for h in hits])
    n_tested = len(hits)
    fit = gumbel_fit(lengths, null)
    p_common = survival(real, lengths, fit)
    p_ficha = record_tail(real[:, None], null).ravel()
    for hit, q, q_model, p, common in zip(hits, bh(np.array([h.row["p"] for h in hits])),
                                          bh(p_ficha), p_ficha, p_common):
        hit.row.update(q_BH=q, q_BH_gumbel=q_model, p_gumbel_ficha=p, p_gumbel_comun=common,
                       E=n_tested * p, E_comun=n_tested * common, **{"S*/S_max": hit.row["S*"] / score_max})
    middle = permutations // 2
    training, retained = null[:, :middle], null[:, middle:]
    heldout = record_tail(retained, training).ravel()
    heldout_common = survival(retained, lengths[:, None], gumbel_fit(lengths, training)).ravel()
    observed, counts, global_p = global_test(real, null, global_rng)
    recall, negative_p = evaluate_controls(controls, negative, encoding, tables, permutations, seeds[4], n_tested)
    print(f"Controles terminados ({time.perf_counter() - start:.1f} s). Consultas señuelo", flush=True)
    p_decoy, mean, maximum, reversed_scores, decoy_counts, reverse_count = specificity(
        query, query_payload, targets, tables, real, quick, np.random.default_rng(seeds[5]))
    for hit, p, avg_score, max_score, reverse_score in zip(hits, p_decoy, mean, maximum, reversed_scores):
        score = hit.row["S*"]
        hit.row.update(p_senuelo=p, senuelos_media=avg_score, senuelos_max=max_score, S_invertida=reverse_score,
                       S_invertida_sobre_S=reverse_score / score if score != 0 else None)
    print(f"Señuelos terminados ({time.perf_counter() - start:.1f} s). Sensibilidad", flush=True)
    comparisons, e_counts = sensitivity(hits, query, query_payload, encoding, scales, targets)
    hits.sort(key=lambda h: (h.row["E"], -h.row["S*"], h.record.quipu_id, h.record.record_index))
    for rank, hit in enumerate(hits, 1):
        hit.row["rank"] = rank
    distinct = best_per_quipu(hits)
    eligible = best_per_quipu(h for h in hits if qualifies(h.row))
    top = eligible[:5]

    write_csv(out / "hits.csv", hits, excluded)
    selected = {h.record.quipu_id for h in top}
    displayed = (top + [h for h in distinct if h.record.quipu_id not in selected])[:5]
    write_top(out / "top5.md", displayed, eligible, distinct, query,
              decode_states(states(query_payload, query.ends))[1])
    plot_alignments(out / "alineamientos_top5.png", displayed, query)
    plot_global(out / "nulo_vs_real.png", observed, counts, global_p)
    plot_qq(out / "calibracion_qq.png", heldout, negative_p)
    plot_recall(out / "sensibilidad_controles.png", recall)
    plot_specificity(out / "especificidad.png", observed, reverse_count, decoy_counts)
    elapsed = time.perf_counter() - start
    readme = out / "README.md" if quick else ROOT / "README.md"
    validation = Validation(observed, counts, global_p, decoy_counts, reverse_count, fit, heldout,
                            heldout_common, recall, negative_p, rejected, comparisons, e_counts)
    write_readme(readme, quick, permutations, scales, elapsed, records, hits, excluded, eligible,
                 distinct, score_max, components, validation)
    print(f"Terminado en {elapsed:.2f} s | {len(hits)} evaluables | {len(eligible)} quipus elegibles", flush=True)


def number(value, fmt="g"):
    return "—" if value is None else format(value, fmt)


def cell(value):
    return "—" if value is None else str(value).replace("|", r"\|")


def evidence_table(query, hit):
    target, row = hit.record, hit.row
    lines = [
        "| Orden Q | Valor Q | Color Q | Grupo Q | Orden T | Valor T | Valor T/s | Color T | Fin de grupo T | Posición | Valor | Color |",
        "| ---: | ---: | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | ---: |",
    ]

    def target_cells(j):
        end = {-1: "desconocido", 0: "no", 1: "sí"}[target.ends[j]]
        scaled = target.values[j] / row["s*"] if target.values[j] is not None else None
        return (target.orders[j], target.values[j], number(scaled, ".4g"), target.colors[j], end)

    previous = None
    for i, j in enumerate(hit.mapping):
        q_cells = (query.orders[i], query.values[i], query.colors[i], f"G{query.groups[i]}")
        if j < 0:
            cells = (*q_cells, "deleción", *(None,) * 7)
        else:
            if previous is not None:
                for skipped in range(previous + 1, j):
                    extra = ("inserción", None, None, None, *target_cells(skipped), *(None,) * 3)
                    lines.append("| " + " | ".join(map(cell, extra)) + " |")
            previous = j
            wp, wv, wc = hit.components[i]
            cells = (*q_cells, *target_cells(j), f"{wp:+g}", f"{wv:+.3f}", f"{wc:+g}")
        lines.append("| " + " | ".join(map(cell, cells)) + " |")
    return "\n".join(lines)


def evidence_summary(query, hit, query_repeat):
    row, target = hit.row, hit.record
    paired = [(i, j) for i, j in enumerate(hit.mapping) if j >= 0]
    num_positive = sum(hit.components[i][1] > 0 for i, _ in paired)
    num_negative = sum(hit.components[i][1] < 0 for i, _ in paired)
    boundaries = sum(query.ends[i] == target.ends[j] == 1 for i, j in paired)
    position_mismatch = sum(target.ends[j] >= 0 and target.ends[j] != query.ends[i] for i, j in paired)
    unknown = sum(target.ends[j] < 0 for _, j in paired)
    target_repeat = hit.repeats
    color_match = sum(query_repeat[i] == target_repeat[j] >= 0 for i, j in paired)
    color_mismatch = sum(query_repeat[i] >= 0 and target_repeat[j] >= 0
                         and query_repeat[i] != target_repeat[j] for i, j in paired)
    color_unknown = len(paired) - color_match - color_mismatch
    mottled = sum(":" in (query.colors[i] or "") and ":" in (target.colors[j] or "") for i, j in paired)
    inserted = int(paired[-1][1] - paired[0][1] + 1 - len(paired)) if paired else 0
    missing_values = len(paired) - row["pares_valor_conocido"]
    closure = {True: "sí", False: "no", None: "sin evaluar"}[row["cierre_q25_q26"]]
    details = json.loads(row["detalle_bloques_incompletos"] or "{}")
    missing = ". ".join(f"{name}: {', '.join(orders)}" for name, orders in details.items())
    labels = json.loads(row["mapeo_colores"] or "{}")
    color_map = ", ".join(f"{cell(a)} → {cell(b)}" for a, b in labels.items()) or "—"
    return (
        f"- Coincidieron {boundaries} fines de grupo, {num_positive} valores con aporte positivo, "
        f"{color_match} relaciones cromáticas con la cuerda anterior y {mottled} pares jaspeados.\n"
        f"- Discrepancias de frontera ({position_mismatch}), valores con aporte negativo ({num_negative}) "
        f"y discrepancias cromáticas ({color_mismatch}). El DP registra {26 - len(paired)} "
        f"deleciones de Q y {inserted} inserciones de T.\n"
        f"- Quedaron sin evaluar el valor en {missing_values} pares, la frontera en {unknown} "
        f"y la relación cromática en {color_unknown}. La señal ausente aporta cero al score.\n"
        f"- Sumas en T de estatal ({number(row['estatal_suma'])}), "
        f"local ({number(row['local_suma'])}) y relleno ({number(row['relleno_suma'])}). "
        f"Razón estatal/local {number(row['razon'], '.4g')} frente a 1,064 en QU1001. "
        f"Igualdad del cierre Q25/Q26 {closure}.\n"
        + (f"- Bloques incompletos con sus cuerdas pendientes. {missing}.\n" if missing else "")
        + f"- Biyección óptima {color_map}. Fracción {number(row['color_biyeccion'], '.3g')} "
        f"sobre {row['pares_color']} pares con color, con p de permutación "
        f"{number(row['p_color'], '.3g')}.\n"
        f"- Smith–Waterman obtuvo S = {row['S_local']:.4g} a escala {row['s_local']:.4g} "
        f"en Q {row['tramo_consulta_local'] or '—'} y T {row['tramo_objetivo_local'] or '—'}.\n"
    )


def scale_edge(row):
    if row["escala_en_borde"]:
        return "borde inferior" if row["s*"] == CONFIG["scale_min"] else "borde superior"
    return ""


def brief_row(hit):
    r = hit.row
    name = f"{hit.record.quipu_id} / {hit.record.okr_id}"
    if edge := scale_edge(r):
        name += f" ({edge})"
    return (f"| {name} | {r['rank']} | {r['E']:.4g} | "
            f"{r['q_BH_gumbel']:.4g} | {r['p_senuelo']:.3g} | {r['cobertura_consulta']:.1%} | "
            f"{number(r['cobertura_valores'], '.1%')} | {r['S*']:.4g} | {r['S*/S_max']:.1%} | "
            f"{r['unidad_implicita']:.4g} | {r['E_unidad3']:.4g} | {number(r['S_invertida_sobre_S'], '.3f')} |")


BRIEF_HEADER = (
    "| Ficha | Puesto por E | E | q BH Gumbel | p_senuelo | Cobertura Q | Cobertura de valores | "
    "S* | S*/S_max | Unidad implícita | E (unidad ≥ 3) | S_inv/S* |\n"
    "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"
)


def write_top(path, displayed, eligible, distinct, query, query_repeat):
    sections = [
        "# Quipus con menor E y evidencia del alineamiento",
        f"Cumplen los criterios **{len(eligible)} quipus**. Se eligió la ficha con menor E "
        "entre las que satisfacen E ≤ 0,05 o q BH Gumbel ≤ 0,10, p_senuelo ≤ 0,05 "
        "y al menos 50 % de cobertura de consulta y de valores. Cada QU aparece una sola vez.",
        "Las tablas muestran el mejor alineamiento glocal. El símbolo «—» indica una celda "
        "sin dato aplicable.",
        BRIEF_HEADER + "\n" + "\n".join(brief_row(hit) for hit in displayed),
    ]
    if len(eligible) < len(displayed):
        sections.insert(3, "Las fichas rotuladas como exploratorias quedan fuera de la selección.")
    for hit in displayed:
        name = f"{hit.record.quipu_id} / {hit.record.okr_id}"
        status = "elegible" if qualifies(hit.row) else "exploratorio"
        row = hit.row
        edge = scale_edge(row)
        if edge:
            name += f" ({edge})"
        caveat = ""
        if row["E"] <= CONFIG["e_threshold"] < row["E_unidad3"]:
            caveat = (f" **Cruza el umbral de E al exigir unidad ≥ 3.** "
                      f"E pasa de {row['E']:.5g} a {row['E_unidad3']:.5g}.")
        sections.extend([
            f"## {name} ({status})",
            f"Escala {row['s*']:.5g}, unidad implícita {row['unidad_implicita']:.5g}, "
            f"tramo T {row['tramo_objetivo'] or '—'}, p empírico {row['p']:.4g} "
            f"y p_senuelo {row['p_senuelo']:.3g}.{caveat}",
            evidence_summary(query, hit, query_repeat).rstrip(),
            evidence_table(query, hit),
        ])

    sections.append("## Comparación entre el quinto y el sexto")
    if len(eligible) >= 6:
        fifth, sixth = eligible[4:6]
        sections.append("La comparación usa el quinto y el sexto quipu elegible.")
    else:
        fifth, sixth = distinct[4:6]
        sections.append("Con menos de seis elegibles, la comparación usa el quinto y sexto "
                        "del ranking descriptivo de quipus distintos por E.")
    sections.append(BRIEF_HEADER + "\n" + "\n".join(brief_row(h) for h in (fifth, sixth)))
    descriptions = []
    for h in (fifth, sixth):
        r = h.row
        shared_ends = sum(query.ends[i] == h.record.ends[j] == 1 for i, j in enumerate(h.mapping)
                          if j >= 0)
        value_total = sum(c[1] for c in h.components if c is not None)
        descriptions.append(
            f"- {h.record.quipu_id} alinea {r['pares_alineados']} cuerdas, "
            f"{r['pares_valor_conocido']} con valor, y {shared_ends} fines de grupo. "
            f"El aporte numérico neto es {value_total:+.2f} y se estimó el E para "
            f"una ficha de {r['n_cuerdas']} cuerdas."
        )
    sections.append("\n".join(descriptions))
    sections.append(f"La cola Gumbel ajustada al nulo de cada ficha es "
                    f"{fifth.row['p_gumbel_ficha']:.3g} en {fifth.record.quipu_id} y "
                    f"{sixth.row['p_gumbel_ficha']:.3g} en {sixth.record.quipu_id}.")
    path.write_text("\n\n".join(sections) + "\n", encoding="utf-8")


def plot_alignments(path, hits, query):
    fig, axes = plt.subplots(len(hits), 1, figsize=(12, 2.45 * len(hits)), squeeze=False,
                             layout="constrained")
    norm = TwoSlopeNorm(vmin=-4, vcenter=0, vmax=6.5)
    palette = LinearSegmentedColormap.from_list("aportes", ["#a64b05", "#9c9c9c", "#45237c"])
    for ax, hit in zip(axes[:, 0], hits):
        pairs = [(i, j) for i, j in enumerate(hit.mapping) if j >= 0]
        row = hit.row
        edge = scale_edge(row)
        status = (f"{edge}, unidad {row['unidad_implicita']:.4g}" if edge
                  else "Elegible" if qualifies(row) else "Exploratorio")
        ax.set_title(f"{hit.record.quipu_id} / {hit.record.okr_id}  ·  E = {row['E']:.4g}  ·  {status}", loc="left")
        ax.set(xlim=(-0.04, 1.04), ylim=(-0.38, 1.37))
        ax.axis("off")
        if not pairs:
            ax.text(0.5, 0.5, "Sin pares alineados", ha="center")
            continue
        n = len(query.orders)
        qx = np.linspace(0, 1, n)
        left, right = pairs[0][1], pairs[-1][1]
        tx = np.linspace(0, 1, right - left + 1) if right > left else np.array([0.5])
        segments = [[(qx[i], 1), (tx[j - left], 0)] for i, j in pairs]
        lc = LineCollection(segments, cmap=palette, norm=norm, linewidths=1.4, alpha=0.88)
        lc.set_array(np.array([sum(hit.components[i]) for i, _ in pairs]))
        ax.add_collection(lc)
        for y, xs, ends, orders, prefix in (
            (1, qx, query.ends, query.orders, "Q"),
            (0, tx, hit.record.ends[left:right + 1], hit.record.orders[left:right + 1], "T"),
        ):
            ax.hlines(y, xs[0], xs[-1], color="#555555", linewidth=0.5)
            ax.scatter(xs, np.full(len(xs), y), s=7, color="#555555", zorder=3)
            ax.vlines(xs[ends == 1], y - 0.09, y + 0.09, color="#111111", linewidth=1.4, zorder=4)
            labelled = set(np.linspace(0, len(xs) - 1, min(len(xs), 7), dtype=int))
            for p in sorted(labelled):
                ax.text(xs[p], y + (0.15 if y else -0.15), f"{prefix}{cell(orders[p])}",
                        ha="center", va="bottom" if y else "top", fontsize=8)
    fig.suptitle("Alineamientos de Huánuco  ·  Marcas negras en los fines de grupo", fontsize=14)
    fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=palette), ax=axes[:, 0],
                 shrink=0.85, label="Aporte de posición, valor y color (por par)")
    save_plot(fig, path)


def plot_global(path, observed, counts, global_p):
    fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")
    bins = np.arange(counts.min() - 0.5, counts.max() + 1.5)
    ax.hist(counts, bins=bins, color="#4c7195", label=f"{len(counts)} corpus nulos")
    ax.axvline(observed, color="#aa4935", linewidth=2, label=f"Orden real ({observed})")
    ax.set(title=f"Test global de orden  ·  p = {global_p:.4f}",
           xlabel="Fichas con p empírico ≤ 0,05", ylabel="Corpus nulos")
    ax.legend()
    save_plot(fig, path)


def plot_qq(path, heldout, negative):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.7), layout="constrained")
    for ax, sample, title in zip(axes, (heldout, negative),
                                 ("A. Permutaciones retenidas", "B. Control negativo i.i.d.")):
        ordered = np.sort(sample)
        positions = np.linspace(0, len(ordered) - 1, min(1200, len(ordered)), dtype=int)
        expected = (positions + 0.5) / len(ordered)
        ax.plot([0, 1], [0, 1], "--", color="#666666", linewidth=1, label="Uniforme")
        ax.scatter(expected, ordered[positions], s=6, color="#4c7195", alpha=0.65)
        ax.set(title=title, xlabel="Cuantiles uniformes esperados", ylabel="p Gumbel por ficha, ordenados",
               xlim=(0, 1), ylim=(0, 1), aspect="equal")
        ax.legend(loc="upper left")
    fig.suptitle("Calibración de la Gumbel por ficha")
    save_plot(fig, path)


def plot_recall(path, recall):
    fig, ax = plt.subplots(figsize=(10, 7), layout="constrained")
    y = np.arange(len(recall))
    for offset, label, attr, color in ((-0.18, "E < 0,05", "e_hits", "#4c7195"),
                                        (0.18, "p empírico ≤ 0,05", "empirical_hits", "#aa4935")):
        fractions = [getattr(s, attr) / s.n for s in recall.values()]
        ax.barh(y + offset, fractions, height=0.34, color=color, label=label)
        for i, (summary, fraction) in enumerate(zip(recall.values(), fractions)):
            ax.text(fraction + 0.012, i + offset, f"{getattr(summary, attr)}/{summary.n}",
                    va="center", fontsize=8)
    ax.set(yticks=y, yticklabels=list(recall), xlim=(0, 1.11),
           xlabel="Proporción de réplicas detectadas", title="Sensibilidad en variantes de QU1001")
    ax.set_xticks(np.linspace(0, 1, 6), ["0 %", "20 %", "40 %", "60 %", "80 %", "100 %"])
    ax.invert_yaxis()
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.07), ncols=2, frameon=False)
    save_plot(fig, path)


def plot_specificity(path, observed, reverse, shuffled):
    fig, ax = plt.subplots(figsize=(8.5, 4.5), layout="constrained")
    bins = np.arange(shuffled.min() - 0.5, shuffled.max() + 1.5)
    ax.hist(shuffled, bins=bins, color="#4c7195", label=f"{len(shuffled)} consultas barajadas")
    ax.axvline(observed, color="#aa4935", linewidth=2.5, label=f"QU1001 real ({observed})")
    ax.axvline(reverse, color="#111111", linestyle="--", linewidth=1.7, label=f"Invertida ({reverse})")
    ax.set(title="Especificidad de la consulta", xlabel="Fichas con p empírico ≤ 0,05",
           ylabel="Consultas barajadas")
    ax.legend()
    save_plot(fig, path)


def save_plot(fig, path):
    fig.savefig(path, dpi=160)
    plt.close(fig)


def previous_comparison(distinct, selected):
    rows, overlaps = [], []
    selected_ids = {h.record.quipu_id for h in selected}
    descriptive_ids = {h.record.quipu_id for h in distinct[:5]}
    lookup = {hit.record.quipu_id: hit for hit in distinct}
    for method, ids in PREVIOUS_TOP.items():
        overlaps.append(
            f"- {method} comparte **{len(selected_ids.intersection(ids))}/5** con los elegidos "
            f"y **{len(descriptive_ids.intersection(ids))}/5** con el top 5 general por E."
        )
        for quipu in ids:
            hit = lookup.get(quipu)
            if hit is None:
                rows.append(f"| {method} | {quipu} | Sin ficha evaluable | — |")
            else:
                rows.append(f"| {method} | {quipu} / {hit.record.okr_id} | {hit.row['rank']} | {hit.row['E']:.5g} |")
    return "\n".join(overlaps), (
        "| Enfoque previo | Mejor ficha de ese QU en QuipuBLAST | Puesto por E | E |\n"
        "| --- | --- | ---: | ---: |\n" + "\n".join(rows)
    )


def scale_fragility(hits, selected, n_e, k):
    lead = hits[0]
    row = lead.row
    threshold = CONFIG["e_threshold"]
    identity = lead.record.quipu_id
    note = f"El menor E del ranking es {row['E']:.5g} ({identity})."
    if n_e and scale_edge(row) == "borde inferior":
        subject = "El único E ≤ 0,05" if n_e == 1 else "El menor E"
        note = (f"{subject} corresponde a **{identity}**, en el borde inferior "
                f"(s* = 1/40, unidad {row['unidad_implicita']:.4g}). "
                f"Su E = {row['E']:.5g} queda a {threshold - row['E']:.5g} del umbral 0,05 "
                f"({1 - row['E'] / threshold:.1%} por debajo).")
        aligned = lead.mapping[lead.mapping >= 0]
        start, stop = aligned[0], aligned[-1] + 1
        known = [v for v in lead.record.values[start:stop] if v is not None]
        small = sum(v in (1, 2) for v in known)
        note += (f" En el tramo, {small}/{len(known)} valores conocidos son 1 o 2, "
                 "donde la tolerancia de valor es más ancha.")
    note += f" Con unidad ≥ 3, {identity} tiene E = {row['E_unidad3']:.5g}."
    if row["E"] <= threshold < row["E_unidad3"]:
        note += " Deja de cumplir E ≤ 0,05 con esa rejilla."
    note += (f" La invertida obtiene S = {row['S_invertida']:.2f} frente a S* = {row['S*']:.2f} "
             f"({number(row['S_invertida_sobre_S'], '.1%')}).")

    interior = [hit for hit in selected if not scale_edge(hit.row)]
    if interior:
        stable = min(interior, key=lambda h: h.row["E_unidad3"])
        r = stable.row
        note += (f" **{stable.record.quipu_id}** es el candidato del top 5 menos dependiente "
                 f"de la escala en esta comparación (unidad {r['unidad_implicita']:.3g}, "
                 f"E con unidad ≥ 3 de {r['E_unidad3']:.5g} y S_inv/S* = "
                 f"{number(r['S_invertida_sobre_S'], '.1%')}).")

    for hit in selected:
        limit = CONFIG["decoy_threshold"]
        if hit.row["p_senuelo"] == limit:
            next_p = number(limit + 1 / (k + 1), ".3f").replace(".", ",")
            note += (f" {hit.record.quipu_id} queda justo en p_senuelo = 0,05. "
                     f"Una excedencia más lo situaría en {next_p}.")
    return note


def write_readme(path, quick, permutations, scales, elapsed, records, hits, excluded, eligible,
                 distinct, score_max, components, validation):
    output, docs = (".", "../../../docs") if quick else ("out", "../docs")
    command = ".venv/bin/python try-8/quipublast.py" + (" --quick" if quick else "")
    selected = eligible[:5]
    showcase = selected or distinct[:5]
    n = len(hits)
    observed, counts = validation.observed, validation.corpus_counts
    decoy_counts = validation.decoy_counts
    reverse = validation.reverse_count
    k = CONFIG["quick_decoys" if quick else "decoys"]

    if selected:
        answer = f"**{len(eligible)} quipus cumplen el filtro v2.** La tabla muestra los {len(selected)} primeros."
        if len(selected) < 5:
            answer += " Las plazas restantes quedan vacantes."
    else:
        answer = "**Ningún quipu cumple el filtro v2.** La tabla muestra los cinco primeros por E con fines descriptivos."

    n_e = sum(h.row["E"] <= CONFIG["e_threshold"] for h in hits)
    q_emp = sum(h.row["q_BH"] <= CONFIG["q_threshold"] for h in hits)
    q_model = sum(h.row["q_BH_gumbel"] <= CONFIG["q_threshold"] for h in hits)
    at_minimum = [h for h in hits if h.row["s*"] == CONFIG["scale_min"]]
    at_maximum = sum(h.row["s*"] == CONFIG["scale_max"] for h in hits)
    low_significant = sum(h.row["p"] <= CONFIG["global_alpha"] for h in at_minimum)
    incomplete = sum(bool(h.row["bloques_incompletos"]) for h in hits)
    ratio_count = sum(h.row["razon"] is not None for h in hits)
    top_incomplete = sum(h.row["razon"] is None for h in selected)
    common_under_05 = sum(h.row["p_gumbel_comun"] <= CONFIG["global_alpha"] for h in hits)
    mode = "rápida" if quick else "completa"
    a, b, beta = validation.common_fit
    quantiles = "–".join(str(x) for x in np.quantile(counts, [0.025, 0.975], method="nearest"))
    global_denominator = len(counts) + 1
    global_floor = number(1 / global_denominator, ".5f").replace(".", ",")
    decoy_step = number(1 / (k + 1), ".3f").replace(".", ",")

    n_cords = sum(len(r.orders) for r in records)
    n_null = sum(v is None for r in records for v in r.values)
    n_missing_color = sum(c is None for r in records for c in r.colors)
    n_unknown_ends = sum(int(np.count_nonzero(r.ends < 0)) for r in records)
    n_empty = sum(not r.orders for r in records)
    cut_length = sum(row["n_cuerdas"] < CONFIG["min_cords"] for row in excluded)
    cut_value = sum(row["n_valores_conocidos"] < CONFIG["min_values"] for row in excluded)

    recall = validation.recall
    negative = validation.negative_p
    fpr = int(np.count_nonzero(n * negative < CONFIG["e_threshold"]))
    false_05 = int(np.count_nonzero(negative <= CONFIG["global_alpha"]))
    false_01 = int(np.count_nonzero(negative <= 0.01))
    threshold = CONFIG["e_threshold"] / n
    cal_table = (
        "| Umbral nominal p ≤ | Gumbel por ficha | Gumbel común |\n"
        "| ---: | ---: | ---: |\n"
        + "\n".join(f"| {level:.1%} | {ficha:.3%} | {common:.3%} |"
                    for level, ficha, common in zip(CONFIG["calibration_levels"],
                                                   calibration_fractions(validation.heldout),
                                                   calibration_fractions(validation.heldout_common)))
    )
    pos_table = (
        "| Variante | Recall E < 0,05 | Recall p empírico ≤ 0,05 | Mediana S* | Mediana S*/S_max |\n"
        "| --- | ---: | ---: | ---: | ---: |\n"
        + "\n".join(f"| {label} | {s.e_hits}/{s.n} ({s.e_hits / s.n:.0%}) | "
                    f"{s.empirical_hits}/{s.n} ({s.empirical_hits / s.n:.0%}) | "
                    f"{s.median:.2f} | {s.median / score_max:.1%} |" for label, s in recall.items())
    )
    sensitivity_table = (
        "| Cambio | Top 10 por E compartido | Kendall τ-b |\n"
        "| --- | ---: | ---: |\n"
        + "\n".join(f"| {label} | {shared}/10 | {tau:.3f} |"
                    for label, (shared, tau) in validation.comparisons.items())
    )
    if selected:
        best = max(selected, key=lambda h: h.row["S*"])
        leading = selected[0]
        eligible_max = max(h.row["S*"] for h in eligible)
        control_min = min(s.median for s in recall.values())
        control_max = max(s.median for s in recall.values())
        score_note = (
            f"El primero por E, {leading.record.quipu_id}, tiene S* = {leading.row['S*']:.2f} "
            f"({leading.row['S*/S_max']:.1%} de S_max). El mayor S* de todo el conjunto elegible "
            f"es {eligible_max:.2f} y el mayor dentro del top 5 es {best.row['S*']:.2f} "
            f"({best.record.quipu_id}). En los controles, las medianas van "
            f"de {control_min:.2f} a {control_max:.2f}."
        )
        if eligible_max < control_min:
            score_note += " Incluso la variante de control más degradada tiene una mediana superior a todos los elegibles."
        block_note = f"En el top 5, {top_incomplete}/{len(selected)} carecen de razón estatal/local."
    else:
        score_note = f"El menor E del ranking corresponde a S* = {hits[0].row['S*']:.2f}."
        block_note = "La razón estatal/local se resume para todas las evaluables."
    previous = previous_comparison(distinct, selected)

    sections = [
        "# try-8 · QuipuBLAST v2 · Huánuco en Open Quipu",
        "> Este método se desarrolló como «try-3a». El 28-nov pasó a `try-5/`, porque el try-3 oficial es el árbol de sumas, y al migrar a este repo se renombró a `try-8/`, porque aquí `try-5/` ya es otro intento (grupos y color). `SPEC.md`, `VERIFICACION.md` y `logs/` conservan las rutas antiguas (`try-3/` y `try-5/`).",
        "La pregunta principal es la **3**, sobre cuánto respaldo tiene la correspondencia al variar el "
        "orden y la consulta. La pregunta **1** se responde con un ranking de estructuras compatibles "
        "y la **2** con la evidencia cuerda a cuerda de hasta cinco quipus.",
        "## Resultados de la corrida",
        answer,
        BRIEF_HEADER + "\n" + "\n".join(brief_row(h) for h in showcase),
        f"Entre las {n} fichas evaluables hubo {n_e} con E ≤ 0,05, {q_emp} con q BH empírico "
        f"≤ 0,10 y {q_model} con q BH Gumbel ≤ 0,10. El E mínimo del ranking fue {hits[0].row['E']:.5g}. "
        f"El CSV contiene también las {len(excluded)} no evaluables y sus motivos. "
        f"[Ranking completo]({output}/hits.csv) · [Alineamientos y comparación entre quinto y sexto]({output}/top5.md).",
        "## Qué demuestra y qué no",
        f"1. **El orden importa.** QU1001 real obtiene {observed} fichas con p empírico ≤ 0,05. "
        f"Los {len(counts)} corpus nulos tienen una media de {counts.mean():.2f} fichas, "
        f"un intervalo central del 95 % de {quantiles} y un rango de {counts.min()}–{counts.max()}. "
        f"El p global unilateral es **{number(validation.global_p, '.5f').replace('.', ',')}**. "
        f"Con {len(counts)} corpus nulos, el mínimo alcanzable es 1/{global_denominator} = {global_floor}.",
        f"2. **La orientación de Huánuco queda sin demostrar.** La consulta invertida obtiene "
        f"**{reverse}** fichas frente a **{observed}** con la real. Las {len(decoy_counts)} barajadas "
        f"con prueba completa obtienen **{decoy_counts.min()}–{decoy_counts.max()}**, "
        f"con media {decoy_counts.mean():.2f}. Las rachas de valor y color también sobreviven "
        "a la inversión. El exceso global detecta estructura serial y por sí solo "
        f"es insuficiente para atribuirla al modelo de Huánuco. [Figura de especificidad]({output}/especificidad.png).",
        f"3. **Distancia frente al autocontrol.** Una copia alinea 26/26 con s* = 1 "
        f"y S_max = {score_max:.1f}. {score_note}",
        f"4. **El ranking es sensible a los pesos.** Dar más peso al valor con (1, 3, 1) "
        f"conserva {validation.comparisons['(1, 3, 1)'][0]}/10 puestos del top 10 por E "
        f"y da τ-b = {validation.comparisons['(1, 3, 1)'][1]:.3f}. En v1 conservaba 3/10.",
        f"5. **La dualidad 2.000/1.880 apenas se pudo evaluar.** {incomplete}/{n} fichas presentan "
        f"algún bloque incompleto y solo {ratio_count}/{n} tienen ambos bloques principales completos. "
        f"{block_note}",
        f"6. **El E del primer puesto es frágil frente a la escala.** {scale_fragility(hits, selected, n_e, k)}",
        "## Cambios v2 y verificación independiente de v1",
        "Los pesos, la tolerancia, el coste de huecos y los umbrales se fijan en `CONFIG` antes "
        "de puntuar el corpus. Las cifras siguientes documentan los motivos de la ronda 1.",
        "- **v2, rejilla y autocontrol.** En v1 la escala más cercana a 1 era 0,958 y la copia "
        "obtuvo S* = 93,66. Con s = 1 el control independiente obtuvo 99,0 "
        "(21 de posición, 52 de valor y 26 de color). La v2 centra la rejilla en 1, verifica "
        "el máximo con los pesos vigentes y reporta S*/S_max.",
        "- **v2, calibración por ficha.** En los propios nulos v1, la Gumbel común dio 1,6 % "
        "de p ≤ 0,05 y 0,01 % de p ≤ 0,01. En fichas reales dio 3,0 % de p ≤ 0,05, frente al "
        "18,3 % empírico. El E mínimo rondaba 9,6 pese a 16 fichas con p empírico de 1/501. "
        "El ensayo independiente por momentos, con mitad de ajuste y mitad retenida, dio "
        "4,4 % y 0,43 % a esos dos umbrales. La v2 estima E por ficha, conserva el modelo común "
        "como diagnóstico y ajusta BH por separado en ambos conjuntos de p que intervienen en el informe.",
        "- **v2, permutaciones en controles.** En v1 el 0/264 con E < 0,05 se comparaba con "
        "una proporción nominal de apenas 0,008 %. La v2 da su propio nulo a cada réplica, "
        "mide tasas a 0,05 y 0,01 y muestra recall empírico y degradación de S*.",
        "- **v2, especificidad.** En la verificación con B = 200 hubo 89 fichas para la "
        "consulta real, 85 para la invertida y 29–41 para cinco barajadas. Era una señal "
        "compatible con orden serial general. La v2 añade consultas señuelo y exige p_senuelo "
        "≤ 0,05. En el ensayo independiente con K = 199, QU0506 obtuvo 0,155 y QU0270 0,12. "
        "QU0110, QU0329, QU0333 y QU0028 superaron ese filtro de la verificación.",
        "- **v2, bordes.** En v1 126/498 fichas (25 %) tocaron el límite inferior, incluidas "
        "QU0333 y QU0506, y 21/91 de las fichas con p empírico ≤ 0,05. Se marca el borde y "
        "se repite el ranking con unidad implícita mínima 3.",
        "## Uso del corpus",
        f"Se leyeron {len(records)} fichas de {len({r.quipu_id for r in records})} quipus del "
        f"inventario Medium. {n_empty} carecen de cuerdas de nivel 1. Las fichas se separaron "
        f"por QU y `record_index`, preservando KH y el orden `recorded_order, cord_id`. "
        f"De las {len(excluded)} excluidas, {cut_length} incumplen el mínimo de 8 cuerdas y "
        f"{cut_value} el de 4 valores conocidos, con {cut_length + cut_value - len(excluded)} en ambas categorías.",
        f"De las {n_cords:,} cuerdas de nivel 1, {n_null:,} tienen valor NULL, "
        f"{n_missing_color:,} carecen de color y {n_unknown_ends:,} tienen grupo desconocido. "
        "Las sumas y razones con valores ausentes o deleciones quedan sin calcular. "
        "QU1001 solo participa como consulta, con 26 cuerdas de nivel 1 y siete grupos.",
        "Fuentes locales de Open Quipu Medium y Huánuco, commit "
        "`00f56d77fd021ead55177dd046c34340638c2609`, basados en OKR 2.1.0. "
        f"[DOI de OKR](https://doi.org/10.5281/zenodo.18025748) · "
        f"[Esquema y procedencia]({docs}/datos.md) · [Ficha de Huánuco]({docs}/huanuco.md).",
        "## Método",
        "QuipuBLAST usa la idea de BLAST para localizar las 26 cuerdas de la consulta dentro de "
        "cualquier tramo de otra ficha. El alineamiento glocal admite omisiones de la consulta "
        "y cuerdas residuales en el objetivo. Smith–Waterman encuentra tramos parciales "
        "como diagnóstico.",
        f"Los pares aportan por posición, valor y color con pesos {CONFIG['weights']}. "
        "La posición usa fines de grupo y el color usa repeticiones con la cuerda anterior y "
        "jaspeado compartido. Los espaciados de QU1001 son ilustrativos. El valor usa tolerancia "
        "base log₁₀(1,5), ampliada para valores pequeños. Un valor ausente tiene aporte "
        "neutro y se registra como desconocido. El hueco cuesta 3 al abrir y 1 por cada "
        "cuerda adicional.",
        f"S* maximiza sobre {len(scales)} escalas ancladas en log₁₀(s) = k/12, con 1/40, 1 y 10 "
        "exactos. En un empate se prioriza la escala más baja, el primer extremo T y luego "
        "el par, la deleción y la inserción. El autocontrol comprueba escala, traza y máximo "
        f"teórico calculado por separado ({components[0]:g} de posición, {components[1]:g} de valor, "
        f"{components[2]:g} de color).",
        "Las sumas proyectan estatal (Q1–Q6 y Q25), local (Q7–Q21 y Q26) y relleno (Q22–Q24). "
        "La igualdad del cierre y la biyección húngara son diagnósticos. El p cromático usa "
        "las mezclas con al menos un par de colores conocidos.",
        "## Validación y calibración",
        f"Semilla **{SEED}** y **{permutations} permutaciones por ficha o réplica**. "
        "Cada mezcla fija las fronteras, permuta valor y color juntos, conserva el jaspeado "
        "asociado y recalcula el color respecto a la cuerda anterior. Reoptimiza todas las "
        "escalas. El p empírico cuenta empates y usa la corrección de una unidad. En el "
        "test global, cada permutación se contrasta con la observada y el resto de mezclas. "
        + ("Los 200 corpus se ensamblan con reemplazo del banco de 50 por ficha." if quick else
           "Los 200 corpus usan las primeras 200 mezclas de cada ficha."),
        f"Cada Gumbel por ficha usa μ = media − γβ y β = desviación estándar × √6/π "
        f"sobre sus mezclas. Un nulo constante usa la cola empírica. Se multiplica "
        f"`p_gumbel_ficha` por **{n}** para obtener E, el número de fichas en las que pudo "
        "hacerse la búsqueda. Se reportan `q_BH` de los p empíricos y `q_BH_gumbel` de "
        "los p por ficha. La selección requiere E ≤ 0,05 o q_BH_gumbel ≤ 0,10, "
        "ambas coberturas ≥ 0,5 y p_senuelo ≤ 0,05, con una ficha por QU.",
        f"El diagnóstico común por máxima verosimilitud dio "
        f"μ(n) = {a:.4f} {b:+.4f}·ln(n) y β = {beta:.4f}. Sus columnas `p_gumbel_comun` "
        f"y `E_comun` usan el mismo multiplicador {n} para comparar ambos nulos. "
        f"En fichas reales, p común ≤ 0,05 en {common_under_05}/{n} ({common_under_05/n:.1%}). "
        "La selección usa únicamente el ajuste por ficha.",
        f"Para el QQ-plot se ajustó con {permutations // 2} mezclas por ficha y se reservaron "
        f"{permutations - permutations // 2}, con {len(validation.heldout):,} p retenidos en el panel A. "
        "El ajuste común de la tabla también usó la primera mitad. El panel B usa el "
        f"control i.i.d. independiente. [QQ-plot de calibración]({output}/calibracion_qq.png).",
        cal_table,
        "### Controles positivos",
        "Se insertó cada variante de QU1001 en una posición aleatoria de una ficha real, con "
        "el mismo fondo y posición entre variantes de una réplica. Se usaron escalas, ruido "
        "lognormal, cuerdas residuales del corpus, Q7↔Q10 y Q8↔Q13 fuera de lugar y 5 o 10 NULL. "
        "Cada réplica volvió a ajustar su nulo con sus mezclas. Renombrar colores preservando "
        "el jaspeado es una **invariancia por construcción**, verificada con una aserción "
        "sobre S* real y permutado al usar mezclas emparejadas. Esa fila documenta la igualdad. "
        "Las demás variantes perturbadas miden sensibilidad a cambios de la señal.",
        pos_table,
        "### Control negativo",
        f"Se generaron {len(negative)} fichas evaluables. Se muestrearon longitudes de fichas reales "
        "con cuerdas de nivel 1 y cuerdas i.i.d. con sus valores, colores y fronteras. Se "
        f"repitieron {validation.negative_rejected} sorteos que no cumplían los mínimos de evaluación. "
        f"Cada ficha aceptada ajustó su Gumbel con {permutations} mezclas propias.",
        f"- FPR con E < 0,05 de **{fpr}/{len(negative)} ({fpr/len(negative):.2%})**. Equivale "
        f"a p < {threshold:.3g} y una tasa nominal de {threshold:.3%}.\n"
        f"- p por ficha ≤ 0,05 en **{false_05}/{len(negative)} ({false_05/len(negative):.2%})**.\n"
        f"- p por ficha ≤ 0,01 en **{false_01}/{len(negative)} ({false_01/len(negative):.2%})**.",
        "### Consultas señuelo",
        f"Se probaron {k} consultas que barajan valor y color juntos con fronteras fijas. "
        f"`p_senuelo` compara S* real con esos {k} S* usando (1 + excedencias con empate)/{k + 1}. "
        f"Su resolución es {decoy_step}. Carece de corrección por multiplicidad y se usa exclusivamente "
        "como filtro adicional de selección.",
        "La consulta invertida se evalúa por separado. "
        "Invierte orden y fronteras "
        f"convirtiendo cada inicio original en fin. La invertida y las primeras {len(decoy_counts)} "
        f"barajadas repiten el test empírico por ficha con las mismas {permutations} permutaciones por objetivo.",
        "| Consulta | Fichas con p empírico ≤ 0,05 |\n| --- | ---: |\n"
        + f"| QU1001 real | {observed} |\n| QU1001 invertida | {reverse} |\n"
        + "\n".join(f"| Barajada {i} | {count} |" for i, count in enumerate(decoy_counts, 1)),
        "### Sensibilidad y borde de escala",
        f"**{len(at_minimum)}/{n} ({len(at_minimum)/n:.1%})** alcanzaron s* = 1/40 "
        f"(unidad implícita 1). Entre las {observed} con p empírico ≤ 0,05 hubo {low_significant} "
        f"en ese borde. Otras {at_maximum} alcanzaron el límite superior. "
        "`escala_en_borde` marca cualquiera de los dos extremos. En el límite inferior, "
        "el óptimo puede estar por debajo y la tolerancia de valor es más ancha.",
        "En cada escenario se recalculó E por ficha con las mismas mezclas. El solapamiento "
        "cuenta fichas que aparecen entre los diez primeros de ambos rankings. Por ejemplo, "
        f"el {validation.comparisons['Unidad implícita ≥ 3'][0]}/10 de la rejilla restringida "
        "se refiere a los puestos de ranking. Los valores de E pueden cambiar incluso para las fichas "
        "que permanecen. Kendall τ-b compara el orden antes de aplicar los filtros del top 5.",
        sensitivity_table,
        f"Fichas con E ≤ 0,05 por escenario. Principal ({n_e}), "
        + ", ".join(f"{label} ({count})" for label, count in validation.sensitivity_e_counts.items()) + ".",
        "## Comparación con try-1 y try-2",
        *previous,
        "## Límites",
        "La calibración por ficha reduce la mezcla de nulos heterogéneos. El ajuste Gumbel "
        "sigue extrapolando una cola más allá de la resolución empírica y los controles "
        "i.i.d. no reproducen todas las dependencias del corpus. El nulo por ficha mantiene "
        "longitud, composición y fronteras, de modo que incorpora las oportunidades de "
        "alineamiento de registros largos. Las correspondencias describen estructura "
        "compatible y su interpretación requiere evidencia arqueológica.",
        "## Reproducción",
        f"Desde la raíz, con los SQLite locales. La corrida {mode} tardó **{elapsed:.2f} s**.",
        f"```bash\n{command}\n```",
        "El programa usa NumPy, SciPy, Numba y Matplotlib. `--quick` reduce B a 50, "
        "usa 49 señuelos y repite el test empírico con cinco barajadas y la invertida. "
        "Las salidas rápidas quedan en `out/quick/`.",
        f"- [Alineamientos]({output}/alineamientos_top5.png)\n"
        f"- [Nulo frente al orden real]({output}/nulo_vs_real.png)\n"
        f"- [Calibración QQ]({output}/calibracion_qq.png)\n"
        f"- [Sensibilidad de los controles]({output}/sensibilidad_controles.png)\n"
        f"- [Especificidad de la consulta]({output}/especificidad.png)",
        "## Declaración de uso de IA",
        "Se usó OpenAI Codex para implementar y verificar el pipeline, generar las tablas "
        "y figuras y redactar los informes. Las cifras de la ronda 1 proceden de la "
        "verificación independiente comunicada por el revisor.",
    ]
    path.write_text("\n\n".join(sections) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
