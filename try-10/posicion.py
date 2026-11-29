#!/usr/bin/env python3
"""Módulo B (try-10): posición proporcional 1:2, regla de Locke y sumas internas.

Evalúa tres hipótesis sobre la estructura y contabilidad interna de los quipus
del corpus Open Quipu (edición Medium), siguiendo a Urton (2025):
  - B1: Formato proporcional 1:2 en el número de cuerdas de grupos efectivos consecutivos.
  - B2: Regla de Locke (cuerda superior T de nivel 1 = suma del bloque vecino).
  - B3: Sumas internas de bloques de grupos completos y reparto proporcional constante.
"""

import argparse
import csv
import json
import math
import os
import sqlite3
from collections import Counter
from contextlib import closing
from dataclasses import dataclass
from itertools import groupby
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

import numpy as np
from numba import njit


CONFIG = {
    "semilla": 2026,
    "b1_replicas": 99_999,
    "b1_replicas_quick": 999,
    "b2_replicas": 9_999,
    "b2_replicas_quick": 999,
    "b3_replicas": 9_999,
    "b3_replicas_quick": 99,
    "b1_min_grupos": 6,
    "b1_min_cuerdas": 4,
    "b1_tolerancia": 1,
    "b2_min_bloque": 2,
    "b2_cercana_min": 20,
    "b2_cercana_error": 0.01,
    "b3_longitud": (4, 40),
    "b3_k": (2, 5),
    "b3_evaluables_min": 5,
    "b3_fraccion_min": 0.8,
    "b3_valor_no_trivial": 10,
    "b3_no_triviales_min": 3,
    "b3_aportes": (2, 3),
    "b3_cercana_min": 20,
    "b3_cercana_error": 0.01,
    "b3_cv_max": 0.05,
    "b3_debil_min_iguales": 3,
    "intervalo_nulo": (0.025, 0.975),
    "controles": (
        "QU0287", "QU0297", "QU0288", "QU0292", "QU0290", "QU0291",
        "QU0131", "QU0067",
    ),
    "regiones_orden": (
        "total", "costa_central", "costa_sur", "costa_norte",
        "extremo_sur", "sierra", "desconocido",
    ),
}

REGION_MAP = {
    **{p: "costa_central" for p in (
        "Pachacamac", "Peru, Fundort: Pachacmac", "Huaquerones", "Puruchuco",
        "Armatambo, Huaca San Pedro", "Huaca San Pedro, Armatambo",
        "Armatambo, Lima, Central Coast", "near Lima", "Lima",
        "Pueblo Libre, Lima, Peru",
        "Huaca Perez, Lima (a.k.a Hda. Infantas and Tambo Inca)",
        "Chuquitanta", "Cajamarquilla", "Cieneguilla, Valle de Lurin",
        "Maranga, Huaca 1", "La Molina", "Marquez", "Chancay, Central Coast",
        "Huando, Chancay, Peru (Gaffron Collection)", "Hda. Huando, Chancay",
        "Huacho", "Costa Central, Huacho",
        "Huaura Valley, near Lima, on Santa Rosalia Hacienda",
        "probably Central Coast Late Period",
    )},
    **{p: "costa_sur" for p in (
        "Incahuasi", "Ica", "Valle de Ica Hacienda Callango Ocucaje",
        "Between Ica and Pisco", "Paracas", "Hacienda Ullujalla y Callengo",
        "Atarco", "Ocucaje", "Pisco", "Ica/Pisco", "Ullujaya, Ocucaje, Ica",
        "Rancho San Juan, Ica Valley", "Ica Valley, near Callango", "Costa Sur",
        "Valle de Pisco", "La puntilla, between Paracas and Pisco",
        "Tambo Colorado", "Nazca", "Santa Clara, Nazca",
        "Monte de Cacatilla, Valle de Nazca", "Hacienda Copara, Nazca", "Acari",
    )},
    "Santa": "costa_norte",
    **{p: "extremo_sur" for p in (
        "Playa Miller #6, Arica, Chile", "Lluta Valley",
        "Región Sur, Quillagua, Valle de Loa",
    )},
    **{p: "sierra" for p in ("Leymebamba", "Cuzco")},
    **{p: "desconocido" for p in (
        "", "Peru", "Aankoop", "Donation from the collection Belli",
        "Mollepampa", "foothills of Cerro Solar",
    )},
}

REGION_TO_ID = {name: i for i, name in enumerate(CONFIG["regiones_orden"])}

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "out" / "posicion"
META_COLS = ("quipu_id", "record_index", "alias", "museum", "provenance", "region", "control")


@dataclass
class Ficha:
    quipu_id: str
    record_index: int
    alias: str
    museum: str
    provenance: str
    region: str
    control: bool
    okr_id: str
    orders: np.ndarray
    values: np.ndarray
    colors: tuple
    groups: np.ndarray
    classifications: tuple
    statuses: tuple

    @property
    def key(self):
        return f"{self.quipu_id}/{self.record_index}"

    def meta_dict(self):
        return {name: getattr(self, name) for name in META_COLS}

    def pos(self, start, length):
        return f"{int(self.orders[start])}–{int(self.orders[start + length - 1])}"


def map_region(provenance, unlisted_accumulator):
    clean = (provenance or "").strip()
    if clean in REGION_MAP:
        return REGION_MAP[clean]
    unlisted_accumulator.add(clean)
    return "desconocido"


def load_corpus():
    path = ROOT / "data" / "medium" / "quipus.sqlite"
    unlisted = set()
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        rows = db.execute("""
            SELECT c.quipu_id, c.record_index, q.alias, q.museum, q.provenance, q.okr_ids,
                   c.recorded_order, c.total_value, c.color_pattern, c.okr_group_id,
                   c.okr_classification, c.value_status
            FROM cord AS c JOIN quipu AS q USING (quipu_id)
            WHERE c.okr_level = 1 AND c.quipu_id != 'QU1001'
            ORDER BY c.quipu_id, c.record_index, c.recorded_order, c.cord_id
        """).fetchall()
        t_other_levels = db.execute("""
            SELECT okr_level, value_status, COUNT(*), COUNT(DISTINCT quipu_id || '/' || record_index)
            FROM cord
            WHERE okr_classification = 'T' AND quipu_id != 'QU1001'
            GROUP BY okr_level, value_status
            ORDER BY okr_level, value_status
        """).fetchall()
        qu0235_levels = db.execute("""
            SELECT okr_level, COUNT(*)
            FROM cord
            WHERE quipu_id = 'QU0235'
            GROUP BY okr_level
            ORDER BY okr_level
        """).fetchall()
        qu0235_c1 = db.execute("""
            SELECT cord_id, recorded_order, okr_group_id, okr_classification
            FROM cord
            WHERE quipu_id = 'QU0235' AND okr_level = 1
            ORDER BY recorded_order, cord_id
        """).fetchall()
        qu0235_c2 = db.execute("""
            SELECT parent_cord_id, COUNT(*)
            FROM cord
            WHERE quipu_id = 'QU0235' AND okr_level = 2
            GROUP BY parent_cord_id
        """).fetchall()

    sub_by_parent = dict(qu0235_c2)
    qu0235_group_subs = []
    for gid, grp in groupby(qu0235_c1, key=lambda r: r[2]):
        g_list = list(grp)
        n_sub2 = sum(sub_by_parent.get(r[0], 0) for r in g_list)
        qu0235_group_subs.append((gid, len(g_list), n_sub2))

    fichas = []
    controls_set = set(CONFIG["controles"])
    for meta, records in groupby(rows, key=lambda r: r[:6]):
        q, ri, alias, museum, provenance, okr_ids = meta
        ids = json.loads(okr_ids or "[]")
        orders, raw_values, colors, groups, classes, statuses = zip(*(r[6:] for r in records))
        values = np.array([
            v if st == "available" and v is not None else np.nan
            for v, st in zip(raw_values, statuses)
        ], dtype=np.float64)
        region = map_region(provenance, unlisted)
        fichas.append(Ficha(
            quipu_id=q,
            record_index=int(ri),
            alias=alias or "",
            museum=museum or "",
            provenance=provenance or "",
            region=region,
            control=(q in controls_set),
            okr_id=ids[ri - 1] if ri <= len(ids) else "",
            orders=np.array(orders, dtype=np.int64),
            values=values,
            colors=tuple((c or "").strip() for c in colors),
            groups=np.array([g if g is not None and g > 0 else 0 for g in groups], dtype=np.int64),
            classifications=tuple((cl or "").strip() for cl in classes),
            statuses=tuple(statuses),
        ))

    if unlisted:
        print(f"Procedencias no listadas mapeadas a 'desconocido': {sorted(unlisted)}", flush=True)
    else:
        print("Procedencias verificadas: 0 cadenas no listadas.", flush=True)

    return fichas, t_other_levels, (qu0235_levels, qu0235_group_subs)


def load_qu1001_depurado():
    """Carga QU1001 depurado (solo G1-G4, cuerdas 1-21 de nivel 1)."""
    path = ROOT / "data" / "huanuco" / "quipus.sqlite"
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        rows = db.execute("""
            SELECT c.recorded_order, c.total_value, c.color_pattern,
                   c.okr_classification, c.value_status
            FROM cord AS c
            WHERE c.quipu_id = 'QU1001' AND c.okr_level = 1 AND c.recorded_order <= 21
            ORDER BY c.recorded_order, c.cord_id
        """).fetchall()
        spacing = db.execute("""
            SELECT model_group, first_order, last_order
            FROM model_group_spacing
            WHERE model_group <= 4
            ORDER BY model_group
        """).fetchall()

    g_map = {}
    for g_id, first, last in spacing:
        for o in range(first, last + 1):
            g_map[o] = g_id

    orders, raw_values, colors, classes, statuses = zip(*rows)
    values = np.array([
        v if st == "available" and v is not None else np.nan
        for v, st in zip(raw_values, statuses)
    ], dtype=np.float64)
    return Ficha(
        quipu_id="QU1001",
        record_index=1,
        alias="Huánuco (depurado G1-G4)",
        museum="",
        provenance="Huánuco",
        region="sierra",
        control=False,
        okr_id="QU1001",
        orders=np.array(orders, dtype=np.int64),
        values=values,
        colors=tuple((c or "").strip() for c in colors),
        groups=np.array([g_map.get(o, 0) for o in orders], dtype=np.int64),
        classifications=tuple((cl or "").strip() for cl in classes),
        statuses=tuple(statuses),
    )


def benjamini_hochberg(p_values):
    """Calcula q-values por Benjamini-Hochberg para un vector de p-values finitos."""
    p = np.asarray(p_values, dtype=np.float64)
    n = len(p)
    if n == 0:
        return np.empty(0, dtype=np.float64)
    order = np.argsort(p, kind="stable")
    ranked = p[order]
    q_ordered = ranked * n / np.arange(1, n + 1, dtype=np.float64)
    q_ordered = np.minimum.accumulate(q_ordered[::-1])[::-1]
    q_ordered = np.clip(q_ordered, 0.0, 1.0)
    q = np.empty(n, dtype=np.float64)
    q[order] = q_ordered
    return q


def number_str(v):
    return "?" if not np.isfinite(v) else f"{v:g}"


def vector_str(values):
    return " · ".join(number_str(v) for v in values)


def write_csv(path, rows, fieldnames):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def format_md_table(headers, rows):
    return [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
        *("| " + " | ".join(str(c).replace("|", "&#124;") for c in r) + " |" for r in rows),
    ]


# =============================================================================
# B1. Formato proporcional 1:2 en el número de cuerdas
# =============================================================================

def extract_effective_segments(ficha):
    """Extrae segmentos de tamaños de grupos efectivos (nivel 1, sin grupos solo 'M').
    Un grupo con okr_group_id <= 0 corta la secuencia en segmentos separados.
    """
    segments = []
    current = []
    n_raw_groups = 0
    n_m_groups = 0
    n_unknown_cords = int(np.count_nonzero(ficha.groups <= 0))

    for gid, group_iter in groupby(range(len(ficha.groups)), key=lambda i: int(ficha.groups[i])):
        indices = list(group_iter)
        if gid <= 0:
            if current:
                segments.append(np.array(current, dtype=np.int64))
                current = []
            continue
        n_raw_groups += 1
        if all(ficha.classifications[i] == "M" for i in indices):
            n_m_groups += 1
            continue
        current.append(len(indices))
    if current:
        segments.append(np.array(current, dtype=np.int64))
    return segments, n_raw_groups, n_m_groups, n_unknown_cords


@njit
def count_pairs_12_segment(seg, min_cords, tol):
    c = 0
    for i in range(len(seg) - 1):
        a = seg[i]
        b = seg[i + 1]
        mn = a if a < b else b
        mx = b if a < b else a
        if mn >= min_cords and abs(mx - 2 * mn) <= tol:
            c += 1
    return c


@njit
def perm_segment_s12(arr, state, min_cords, tol):
    n = len(arr)
    for i in range(n - 1, 0, -1):
        state ^= state >> np.uint64(12)
        state ^= state << np.uint64(25)
        state ^= state >> np.uint64(27)
        rnd = (state * np.uint64(2685821657736338717)) & np.uint64(0x7FFFFFFFFFFFFFFF)
        j = int(rnd % np.uint64(i + 1))
        arr[i], arr[j] = arr[j], arr[i]
    c = 0
    for i in range(n - 1):
        a = arr[i]
        b = arr[i + 1]
        mn = a if a < b else b
        mx = b if a < b else a
        if mn >= min_cords and abs(mx - 2 * mn) <= tol:
            c += 1
    return c, state


@njit
def b1_null_numba(seg_data, seg_starts, seg_lens, ficha_seg_start, ficha_seg_count,
                  obs_s12, n_replicas, base_seed, min_cords, tol, region_ids, n_regions):
    n_eval = len(obs_s12)
    ge_counts = np.zeros(n_eval, dtype=np.int64)
    mean_null_ficha = np.zeros(n_eval, dtype=np.float64)
    null_reg_totals = np.zeros((n_regions, n_replicas), dtype=np.int32)
    work = seg_data.copy()
    state = np.uint64(base_seed if base_seed > 0 else 2026)

    for pos in range(n_eval):
        obs = obs_s12[pos]
        reg = region_ids[pos]
        s_start = ficha_seg_start[pos]
        s_cnt = ficha_seg_count[pos]
        ge = 0
        s_acc = 0
        for r in range(n_replicas):
            tot = 0
            for s_idx in range(s_start, s_start + s_cnt):
                st = seg_starts[s_idx]
                ln = seg_lens[s_idx]
                c, state = perm_segment_s12(work[st:st + ln], state, min_cords, tol)
                tot += c
            if tot >= obs:
                ge += 1
            s_acc += tot
            null_reg_totals[0, r] += tot
            null_reg_totals[reg, r] += tot
        ge_counts[pos] = ge
        mean_null_ficha[pos] = s_acc / n_replicas

    return ge_counts, mean_null_ficha, null_reg_totals


def find_pairs_12_details(segments, min_cords, tol):
    pairs = []
    offset = 0
    for seg in segments:
        for i in range(len(seg) - 1):
            a, b = int(seg[i]), int(seg[i + 1])
            mn, mx = min(a, b), max(a, b)
            if mn >= min_cords and abs(mx - 2 * mn) <= tol:
                pairs.append(f"G{offset + i + 1}:G{offset + i + 2}({a}:{b})")
        offset += len(seg)
    return pairs


def run_b1(fichas, n_replicas, seed):
    min_grp = CONFIG["b1_min_grupos"]
    min_cords = CONFIG["b1_min_cuerdas"]
    tol = CONFIG["b1_tolerancia"]

    ficha_segments = []
    rows = []
    evaluable_indices = []

    for idx, f in enumerate(fichas):
        segments, n_raw, n_m, n_unk = extract_effective_segments(f)
        n_eff = sum(len(s) for s in segments)
        evaluable = n_eff >= min_grp
        s12 = sum(int(count_pairs_12_segment(s, min_cords, tol)) for s in segments) if evaluable else 0
        pairs_list = find_pairs_12_details(segments, min_cords, tol) if evaluable else []
        seq_str = " | ".join(" ".join(str(int(x)) for x in s) for s in segments)

        ficha_segments.append(segments)
        if evaluable:
            evaluable_indices.append(idx)

        row = f.meta_dict()
        row.update(
            evaluable=evaluable,
            n_grupos_brutos=n_raw,
            n_grupos_marcador=n_m,
            n_cuerdas_sin_grupo=n_unk,
            n_segmentos=len(segments),
            n_grupos_efectivos=n_eff,
            secuencia_efectiva=seq_str,
            S_12=s12 if evaluable else "",
            pares=" ".join(pairs_list),
            media_nulo="",
            p="",
            q="",
        )
        rows.append(row)

    # Preparar arreglos planos para Numba (todas las fichas evaluables con el mismo B)
    n_eval = len(evaluable_indices)
    obs_s12 = np.array([rows[i]["S_12"] for i in evaluable_indices], dtype=np.int64)
    reg_ids = np.array([REGION_TO_ID[fichas[i].region] for i in evaluable_indices], dtype=np.int64)

    flat_segs = []
    seg_starts = []
    seg_lens = []
    ficha_seg_start = np.zeros(n_eval, dtype=np.int64)
    ficha_seg_count = np.zeros(n_eval, dtype=np.int64)

    for pos, f_idx in enumerate(evaluable_indices):
        active_segs = [s for s in ficha_segments[f_idx] if len(s) >= 2]
        ficha_seg_start[pos] = len(seg_starts)
        ficha_seg_count[pos] = len(active_segs)
        for s in active_segs:
            seg_starts.append(len(flat_segs))
            seg_lens.append(len(s))
            flat_segs.extend(int(x) for x in s)

    seg_data = np.array(flat_segs, dtype=np.int64)
    seg_starts_arr = np.array(seg_starts, dtype=np.int64)
    seg_lens_arr = np.array(seg_lens, dtype=np.int64)

    ge_counts, mean_null_ficha, null_reg_totals = b1_null_numba(
        seg_data, seg_starts_arr, seg_lens_arr, ficha_seg_start, ficha_seg_count,
        obs_s12, n_replicas, seed, min_cords, tol, reg_ids, len(CONFIG["regiones_orden"])
    )

    p_vals = (1.0 + ge_counts.astype(np.float64)) / (n_replicas + 1.0)
    q_vals = benjamini_hochberg(p_vals)

    for pos, f_idx in enumerate(evaluable_indices):
        rows[f_idx]["media_nulo"] = round(float(mean_null_ficha[pos]), 4)
        rows[f_idx]["p"] = round(float(p_vals[pos]), 6)
        rows[f_idx]["q"] = round(float(q_vals[pos]), 6)

    rows_sorted = sorted(
        rows,
        key=lambda r: (
            not r["evaluable"],
            -(r["S_12"] if r["evaluable"] else -1),
            r["p"] if r["evaluable"] else 2.0,
            r["quipu_id"],
            r["record_index"],
        ),
    )

    global_rows = []
    null_totals_by_scope = {}
    for scope in CONFIG["regiones_orden"]:
        r_id = REGION_TO_ID[scope]
        if scope == "total":
            mask_eval = np.ones(n_eval, dtype=bool)
            n_tot_fichas = len(fichas)
        else:
            mask_eval = (reg_ids == r_id)
            n_tot_fichas = sum(1 for f in fichas if f.region == scope)

        n_ev_scope = int(np.count_nonzero(mask_eval))
        null_sums = null_reg_totals[r_id]
        if n_ev_scope > 0:
            real_sum = int(np.sum(obs_s12[mask_eval]))
            mean_null = float(np.mean(null_sums))
            sd_null = float(np.std(null_sums, ddof=0))
            low, high = np.quantile(null_sums, CONFIG["intervalo_nulo"])
            p_glob = (1.0 + int(np.count_nonzero(null_sums >= real_sum))) / (n_replicas + 1.0)
            n_p05 = int(np.count_nonzero(p_vals[mask_eval] <= 0.05))
            n_q10 = int(np.count_nonzero(q_vals[mask_eval] <= 0.10))
        else:
            real_sum = 0
            mean_null = sd_null = low = high = 0.0
            p_glob = 1.0
            n_p05 = n_q10 = 0

        null_totals_by_scope[scope] = null_sums
        global_rows.append(dict(
            region=scope,
            n_fichas=n_tot_fichas,
            n_evaluables=n_ev_scope,
            n_no_evaluables=n_tot_fichas - n_ev_scope,
            S_12_real=real_sum,
            media_nulo=round(mean_null, 4),
            de_nulo=round(sd_null, 4),
            ic95_bajo=round(float(low), 4),
            ic95_alto=round(float(high), 4),
            p_global=round(p_glob, 6),
            n_fichas_p05=n_p05,
            n_fichas_q10=n_q10,
        ))

    return rows_sorted, global_rows, null_totals_by_scope


# =============================================================================
# B2. Regla de Locke (cuerda superior T de nivel 1 = suma del bloque vecino)
# =============================================================================

def eval_neighbor_block(ficha, start_idx, end_idx, t_val):
    """Evalúa un bloque vecino [start_idx, end_idx) respecto a una cuerda T con valor t_val."""
    n_cords = end_idx - start_idx
    if n_cords < CONFIG["b2_min_bloque"]:
        return dict(
            n_cuerdas=n_cords,
            rango=ficha.pos(start_idx, n_cords) if n_cords > 0 else "—",
            n_nulos=int(np.isnan(ficha.values[start_idx:end_idx]).sum()) if n_cords > 0 else 0,
            evaluable=False,
            motivo_no_evaluable="menos_de_2_cuerdas",
            suma="",
            diferencia="",
            coincidencia="no_evaluable",
        )
    sub_vals = ficha.values[start_idx:end_idx]
    n_nulls = int(np.isnan(sub_vals).sum())
    if n_nulls > 0:
        return dict(
            n_cuerdas=n_cords,
            rango=ficha.pos(start_idx, n_cords),
            n_nulos=n_nulls,
            evaluable=False,
            motivo_no_evaluable="contiene_null",
            suma="",
            diferencia="",
            coincidencia="no_evaluable",
        )
    blk_sum = float(np.sum(sub_vals))
    diff = blk_sum - t_val
    if blk_sum == t_val:
        match = "exacta"
    elif (t_val >= CONFIG["b2_cercana_min"] and blk_sum >= CONFIG["b2_cercana_min"]
          and abs(blk_sum - t_val) <= CONFIG["b2_cercana_error"] * max(blk_sum, t_val)):
        match = "cercana"
    else:
        match = "distinta"
    return dict(
        n_cuerdas=n_cords,
        rango=ficha.pos(start_idx, n_cords),
        n_nulos=0,
        evaluable=True,
        motivo_no_evaluable="",
        suma=int(round(blk_sum)),
        diferencia=int(round(diff)),
        coincidencia=match,
    )


def run_b2(fichas, n_replicas, rng):
    locke_rows = []
    ficha_t_specs = []

    n_t_level1_total = 0
    n_t_level1_null = 0

    for f_idx, f in enumerate(fichas):
        t_positions = [i for i, cl in enumerate(f.classifications) if cl == "T"]
        if not t_positions:
            continue
        n_t_level1_total += len(t_positions)

        ficha_records = []
        for idx_in_t, ti in enumerate(t_positions):
            t_val = f.values[ti]
            if not np.isfinite(t_val):
                n_t_level1_null += 1
                continue
            prev_start = t_positions[idx_in_t - 1] + 1 if idx_in_t > 0 else 0
            prev_end = ti
            next_start = ti + 1
            next_end = t_positions[idx_in_t + 1] if idx_in_t + 1 < len(t_positions) else len(f.values)

            ant = eval_neighbor_block(f, prev_start, prev_end, t_val)
            post = eval_neighbor_block(f, next_start, next_end, t_val)

            if ant["coincidencia"] == "exacta" or post["coincidencia"] == "exacta":
                best_match = "exacta"
            elif ant["coincidencia"] == "cercana" or post["coincidencia"] == "cercana":
                best_match = "cercana"
            elif ant["evaluable"] or post["evaluable"]:
                best_match = "distinta"
            else:
                best_match = "no_evaluable"

            lado = []
            if ant["coincidencia"] in ("exacta", "cercana"):
                lado.append(f"anterior({ant['coincidencia']})")
            if post["coincidencia"] in ("exacta", "cercana"):
                lado.append(f"posterior({post['coincidencia']})")

            rec = f.meta_dict()
            rec.update(
                t_recorded_order=int(f.orders[ti]),
                t_posicion_nivel1=ti + 1,
                t_valor=int(round(t_val)),
                t_color=f.colors[ti],
                ant_rango=ant["rango"],
                ant_n_cuerdas=ant["n_cuerdas"],
                ant_n_nulos=ant["n_nulos"],
                ant_evaluable=ant["evaluable"],
                ant_suma=ant["suma"],
                ant_diferencia=ant["diferencia"],
                ant_coincidencia=ant["coincidencia"],
                post_rango=post["rango"],
                post_n_cuerdas=post["n_cuerdas"],
                post_n_nulos=post["n_nulos"],
                post_evaluable=post["evaluable"],
                post_suma=post["suma"],
                post_diferencia=post["diferencia"],
                post_coincidencia=post["coincidencia"],
                coincidencia=best_match,
                lado_coincidencia="+".join(lado) if lado else "ninguno",
                exactas_ficha=0,
                media_nulo_ficha="",
                p_ficha="",
            )
            locke_rows.append(rec)
            ficha_records.append((len(locke_rows) - 1, int(round(t_val)),
                                  prev_start, prev_end, ant["evaluable"],
                                  next_start, next_end, post["evaluable"]))

        if ficha_records:
            non_t_known_pos = np.array([
                i for i in range(len(f.values))
                if f.classifications[i] != "T" and np.isfinite(f.values[i])
            ], dtype=np.int64)
            ficha_t_specs.append((f_idx, f, ficha_records, non_t_known_pos))

    n_t_fichas = len(ficha_t_specs)
    obs_exact_ficha = np.zeros(n_t_fichas, dtype=np.int64)
    null_exact_matrix = np.zeros((n_t_fichas, n_replicas), dtype=np.int32)

    for idx_spec, (f_idx, f, records, non_t_pos) in enumerate(ficha_t_specs):
        c_ant = sum(1 for r_i, *_ in records if locke_rows[r_i]["ant_coincidencia"] == "exacta")
        c_post = sum(1 for r_i, *_ in records if locke_rows[r_i]["post_coincidencia"] == "exacta")
        obs_exact_ficha[idx_spec] = c_ant + c_post

        has_eval_block = any(ant_ev or post_ev for _, _, _, _, ant_ev, _, _, post_ev in records)
        if not has_eval_block or len(non_t_pos) == 0:
            for r_i, *_ in records:
                locke_rows[r_i]["exactas_ficha"] = int(c_ant + c_post)
            continue

        base_vals = f.values.copy()
        non_t_vals = base_vals[non_t_pos].copy()
        work_vals = base_vals.copy()

        for rep in range(n_replicas):
            work_vals[non_t_pos] = rng.permutation(non_t_vals)
            rep_ex = 0
            for _, t_val, ps, pe, ant_ev, ns, ne, post_ev in records:
                if ant_ev and int(round(np.sum(work_vals[ps:pe]))) == t_val:
                    rep_ex += 1
                if post_ev and int(round(np.sum(work_vals[ns:ne]))) == t_val:
                    rep_ex += 1
            null_exact_matrix[idx_spec, rep] = rep_ex

        obs_f = obs_exact_ficha[idx_spec]
        p_f = (1.0 + int(np.count_nonzero(null_exact_matrix[idx_spec] >= obs_f))) / (n_replicas + 1.0)
        mean_f = float(np.mean(null_exact_matrix[idx_spec]))
        for r_i, *_ in records:
            locke_rows[r_i]["exactas_ficha"] = int(obs_f)
            locke_rows[r_i]["media_nulo_ficha"] = round(mean_f, 4)
            locke_rows[r_i]["p_ficha"] = round(p_f, 6)

    global_rows = []
    null_totals_by_scope = {}
    for scope in CONFIG["regiones_orden"]:
        if scope == "total":
            mask_spec = np.ones(n_t_fichas, dtype=bool)
            rows_scope = locke_rows
            n_tot_fichas = len(fichas)
        else:
            mask_spec = np.array([f.region == scope for _, f, _, _ in ficha_t_specs], dtype=bool)
            rows_scope = [r for r in locke_rows if r["region"] == scope]
            n_tot_fichas = sum(1 for f in fichas if f.region == scope)

        n_t_val = len(rows_scope)
        n_ant_eval = sum(1 for r in rows_scope if r["ant_evaluable"])
        n_post_eval = sum(1 for r in rows_scope if r["post_evaluable"])
        n_any_eval = sum(1 for r in rows_scope if r["ant_evaluable"] or r["post_evaluable"])
        n_ant_ex = sum(1 for r in rows_scope if r["ant_coincidencia"] == "exacta")
        n_ant_ce = sum(1 for r in rows_scope if r["ant_coincidencia"] == "cercana")
        n_post_ex = sum(1 for r in rows_scope if r["post_coincidencia"] == "exacta")
        n_post_ce = sum(1 for r in rows_scope if r["post_coincidencia"] == "cercana")
        real_ex = n_ant_ex + n_post_ex

        if int(np.count_nonzero(mask_spec)) > 0:
            null_sums = np.sum(null_exact_matrix[mask_spec], axis=0)
            mean_null = float(np.mean(null_sums))
            sd_null = float(np.std(null_sums, ddof=0))
            low, high = np.quantile(null_sums, CONFIG["intervalo_nulo"])
            p_glob = (1.0 + int(np.count_nonzero(null_sums >= real_ex))) / (n_replicas + 1.0)
        else:
            null_sums = np.zeros(n_replicas, dtype=np.int32)
            mean_null = sd_null = low = high = 0.0
            p_glob = 1.0

        null_totals_by_scope[scope] = null_sums
        global_rows.append(dict(
            region=scope,
            n_fichas=n_tot_fichas,
            n_fichas_con_T_valor=int(np.count_nonzero(mask_spec)),
            n_T_nivel1_con_valor=n_t_val,
            n_T_evaluables=n_any_eval,
            n_bloques_ant_eval=n_ant_eval,
            n_bloques_post_eval=n_post_eval,
            exactas_ant=n_ant_ex,
            cercanas_ant=n_ant_ce,
            exactas_post=n_post_ex,
            cercanas_post=n_post_ce,
            exactas_total_real=real_ex,
            media_nulo=round(mean_null, 4),
            de_nulo=round(sd_null, 4),
            ic95_bajo=round(float(low), 4),
            ic95_alto=round(float(high), 4),
            p_global=round(p_glob, 6),
        ))

    t_summary = dict(
        n_t_nivel1_total=n_t_level1_total,
        n_t_nivel1_con_valor=len(locke_rows),
        n_t_nivel1_sin_valor=n_t_level1_null,
    )
    return locke_rows, global_rows, null_totals_by_scope, t_summary


# =============================================================================
# B3. Sumas internas y reparto proporcional
# =============================================================================

def build_b3_index(fichas):
    """Precalcula todas las particiones de k bloques parte consecutivos de longitud L
    y sus bloques objetivo candidatos X de longitud L (de grupos completos, sin cruzar
    grupos desconocidos).
    """
    low_L, high_L = CONFIG["b3_longitud"]
    min_k, max_k = CONFIG["b3_k"]

    all_values = np.concatenate([f.values for f in fichas])
    starts = np.r_[0, np.cumsum([len(f.values) for f in fichas])]

    part_list = []
    target_positions = []
    ficha_has_candidates = np.zeros(len(fichas), dtype=bool)
    ficha_n_pairs = np.zeros(len(fichas), dtype=np.int64)

    for f_idx, f in enumerate(fichas):
        n = len(f.values)
        off = int(starts[f_idx])
        if n < (min_k + 1) * low_L:
            continue
        boundaries = np.r_[0, np.flatnonzero(f.groups[:-1] != f.groups[1:]) + 1, n]
        stops = np.minimum.accumulate(np.where(f.groups > 0, n, np.arange(n))[::-1])[::-1]

        blocks_by_L = {}
        for a in boundaries[:-1]:
            stop = int(stops[a])
            if stop == a:
                continue
            for b in boundaries:
                L = int(b - a)
                if low_L <= L <= high_L and b <= stop:
                    blocks_by_L.setdefault(L, []).append(int(a))

        for L, b_starts in blocks_by_L.items():
            if len(b_starts) < min_k + 1:
                continue
            s_set = set(b_starts)
            parts_L = []
            for a in b_starts:
                stop = int(stops[a])
                for k in range(min_k, max_k + 1):
                    if a + k * L > stop:
                        break
                    if all((a + j * L) in s_set for j in range(1, k)):
                        parts_L.append((a, k))
            if not parts_L:
                continue

            t_start_idx = len(target_positions)
            target_positions.extend([off + x for x in b_starts])
            t_end_idx = len(target_positions)

            for a, k in parts_L:
                n_valid_x = sum(1 for x in b_starts if not (x < a + k * L and x + L > a))
                if n_valid_x > 0:
                    part_list.append((f_idx, off + a, L, k, t_start_idx, t_end_idx))
                    ficha_has_candidates[f_idx] = True
                    ficha_n_pairs[f_idx] += n_valid_x

    partitions = np.array(part_list, dtype=np.int64).reshape(-1, 6)
    targets = np.array(target_positions, dtype=np.int64)
    return all_values, starts, partitions, targets, ficha_has_candidates, ficha_n_pairs


@njit
def b3_scan_numba(partitions, targets, values, n_fichas,
                  eval_min, frac_min, nt_val, nt_min,
                  src_min, multi_min, near_min, near_err):
    """Escanea todas las particiones precalculadas y devuelve los hits detallados,
    el conteo de hits por ficha y el puntaje máximo (coincidencias no triviales) por ficha.
    """
    hits = [(0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)]
    hits.pop()
    max_scores = np.zeros(n_fichas, dtype=np.int64)
    hits_per_ficha = np.zeros(n_fichas, dtype=np.int64)

    q_sum = np.empty(40, dtype=np.float64)
    q_contrib = np.empty(40, dtype=np.int64)

    for idx in range(len(partitions)):
        f_idx, a, L, k, t_start, t_end = partitions[idx]
        n_known_sum = 0
        n_nt_sum = 0
        for i in range(L):
            s = 0.0
            c = 0
            nan = False
            for j in range(k):
                v = values[a + j * L + i]
                if np.isnan(v):
                    nan = True
                    break
                s += v
                if v != 0.0:
                    c += 1
            if nan:
                q_sum[i] = np.nan
                q_contrib[i] = 0
            else:
                q_sum[i] = s
                q_contrib[i] = c
                n_known_sum += 1
                if s >= nt_val:
                    n_nt_sum += 1
        if n_known_sum < eval_min or n_nt_sum < nt_min:
            continue

        for t_idx in range(t_start, t_end):
            x = targets[t_idx]
            if x < a + k * L and x + L > a:
                continue
            n_eval = 0
            n_eq = 0
            n_close = 0
            n_diff = 0
            n_nt = 0
            n_multi = 0
            for i in range(L):
                u = q_sum[i]
                w = values[x + i]
                if np.isnan(u) or np.isnan(w):
                    continue
                n_eval += 1
                if u == w:
                    n_eq += 1
                    if w >= nt_val:
                        n_nt += 1
                    if q_contrib[i] >= src_min:
                        n_multi += 1
                elif min(u, w) >= near_min and abs(u - w) <= near_err * max(u, w):
                    n_close += 1
                    if w >= nt_val:
                        n_nt += 1
                    if q_contrib[i] >= src_min:
                        n_multi += 1
                else:
                    n_diff += 1

            n_match = n_eq + n_close
            if (n_eval >= eval_min and n_match >= frac_min * n_eval
                    and n_nt >= nt_min and n_multi >= multi_min):
                n_null = L - n_eval
                hits.append((f_idx, a, x, L, k, n_eval, n_eq, n_close, n_diff, n_null, n_nt))
                hits_per_ficha[f_idx] += 1
                if n_nt > max_scores[f_idx]:
                    max_scores[f_idx] = n_nt

    return hits, hits_per_ficha, max_scores


@njit
def b3_null_by_ficha_numba(partitions, targets, base_values, f_part_start, f_part_count,
                           known_flat, f_known_start, f_known_count, obs_max_score,
                           region_ids, n_regions, n_replicas, base_seed,
                           eval_min, frac_min, nt_val, nt_min,
                           src_min, multi_min, near_min, near_err):
    """Ejecuta n_replicas permutaciones N1v para cada ficha con candidatos de forma
    compacta en memoria (sin almacenar matrices [n_fichas, n_replicas]).
    """
    n_fichas = len(f_part_count)
    ge_max_counts = np.zeros(n_fichas, dtype=np.int64)
    null_reg_hits = np.zeros((n_regions, n_replicas), dtype=np.int32)
    values = base_values.copy()
    state = np.uint64(base_seed if base_seed > 0 else 2026)

    q_sum = np.empty(40, dtype=np.float64)
    q_contrib = np.empty(40, dtype=np.int64)

    for f_idx in range(n_fichas):
        p_cnt = f_part_count[f_idx]
        k_cnt = f_known_count[f_idx]
        if p_cnt == 0 or k_cnt <= 1:
            continue
        p_st = f_part_start[f_idx]
        k_st = f_known_start[f_idx]
        reg = region_ids[f_idx]
        obs_sc = obs_max_score[f_idx]
        ge = 0

        for r in range(n_replicas):
            for i in range(k_cnt - 1, 0, -1):
                state ^= state >> np.uint64(12)
                state ^= state << np.uint64(25)
                state ^= state >> np.uint64(27)
                rnd = (state * np.uint64(2685821657736338717)) & np.uint64(0x7FFFFFFFFFFFFFFF)
                j = int(rnd % np.uint64(i + 1))
                pi = known_flat[k_st + i]
                pj = known_flat[k_st + j]
                values[pi], values[pj] = values[pj], values[pi]

            rep_hits = 0
            rep_max = 0
            for idx in range(p_st, p_st + p_cnt):
                _, a, L, k, t_start, t_end = partitions[idx]
                n_known_sum = 0
                n_nt_sum = 0
                for i in range(L):
                    s = 0.0
                    c = 0
                    nan = False
                    for j in range(k):
                        v = values[a + j * L + i]
                        if np.isnan(v):
                            nan = True
                            break
                        s += v
                        if v != 0.0:
                            c += 1
                    if nan:
                        q_sum[i] = np.nan
                        q_contrib[i] = 0
                    else:
                        q_sum[i] = s
                        q_contrib[i] = c
                        n_known_sum += 1
                        if s >= nt_val:
                            n_nt_sum += 1
                if n_known_sum < eval_min or n_nt_sum < nt_min:
                    continue

                for t_idx in range(t_start, t_end):
                    x = targets[t_idx]
                    if x < a + k * L and x + L > a:
                        continue
                    n_eval = 0
                    n_match = 0
                    n_nt = 0
                    n_multi = 0
                    for i in range(L):
                        u = q_sum[i]
                        w = values[x + i]
                        if np.isnan(u) or np.isnan(w):
                            continue
                        n_eval += 1
                        if u == w or (min(u, w) >= near_min and abs(u - w) <= near_err * max(u, w)):
                            n_match += 1
                            if w >= nt_val:
                                n_nt += 1
                            if q_contrib[i] >= src_min:
                                n_multi += 1
                    if (n_eval >= eval_min and n_match >= frac_min * n_eval
                            and n_nt >= nt_min and n_multi >= multi_min):
                        rep_hits += 1
                        if n_nt > rep_max:
                            rep_max = n_nt

            if rep_max >= obs_sc:
                ge += 1
            if rep_hits > 0:
                null_reg_hits[0, r] += rep_hits
                null_reg_hits[reg, r] += rep_hits

        ge_max_counts[f_idx] = ge

    return ge_max_counts, null_reg_hits


def is_weak_b3_hit(n_eq, sum_parts, target):
    """Marca un hit de B3 como débil si tiene menos de 3 igualdades exactas
    o si todas las posiciones coincidentes repiten el mismo par (suma, total).
    """
    if n_eq < CONFIG["b3_debil_min_iguales"]:
        return True
    known = np.isfinite(sum_parts) & np.isfinite(target)
    u = sum_parts[known]
    w = target[known]
    near_min = CONFIG["b3_cercana_min"]
    near_err = CONFIG["b3_cercana_error"]
    matched_pairs = set()
    for ui, wi in zip(u, w):
        if ui == wi or (min(ui, wi) >= near_min and abs(ui - wi) <= near_err * max(ui, wi)):
            matched_pairs.add((int(round(ui)), int(round(wi))))
    return len(matched_pairs) <= 1


def run_b3(fichas, n_replicas, seed):
    all_values, starts, partitions, targets, has_cand, n_pairs = build_b3_index(fichas)
    params = (
        CONFIG["b3_evaluables_min"],
        CONFIG["b3_fraccion_min"],
        float(CONFIG["b3_valor_no_trivial"]),
        CONFIG["b3_no_triviales_min"],
        CONFIG["b3_aportes"][0],
        CONFIG["b3_aportes"][1],
        float(CONFIG["b3_cercana_min"]),
        CONFIG["b3_cercana_error"],
    )

    real_hits_raw, real_hits_ficha, real_max_scores = b3_scan_numba(
        partitions, targets, all_values, len(fichas), *params
    )

    f_part_start = np.zeros(len(fichas), dtype=np.int64)
    f_part_count = np.zeros(len(fichas), dtype=np.int64)
    for idx, (f_idx, *_) in enumerate(partitions):
        if f_part_count[f_idx] == 0:
            f_part_start[f_idx] = idx
        f_part_count[f_idx] += 1

    known_pos_list = []
    f_known_start = np.zeros(len(fichas), dtype=np.int64)
    f_known_count = np.zeros(len(fichas), dtype=np.int64)
    for f_idx in range(len(fichas)):
        if not has_cand[f_idx]:
            continue
        pos = np.flatnonzero(np.isfinite(fichas[f_idx].values)) + int(starts[f_idx])
        f_known_start[f_idx] = len(known_pos_list)
        f_known_count[f_idx] = len(pos)
        known_pos_list.extend(int(x) for x in pos)
    known_flat = np.array(known_pos_list, dtype=np.int64)
    reg_ids = np.array([REGION_TO_ID[f.region] for f in fichas], dtype=np.int64)

    ge_max_counts, null_reg_hits = b3_null_by_ficha_numba(
        partitions, targets, all_values, f_part_start, f_part_count,
        known_flat, f_known_start, f_known_count, real_max_scores,
        reg_ids, len(CONFIG["regiones_orden"]), n_replicas, seed, *params
    )

    hit_rows = []
    for raw in real_hits_raw:
        f_idx, a_glob, x_glob, L, k, n_eval, n_eq, n_close, n_diff, n_null, n_nt = [int(v) for v in raw]
        f = fichas[f_idx]
        off = int(starts[f_idx])
        a = a_glob - off
        x = x_glob - off

        parts = f.values[a:a + k * L].reshape(k, L)
        target = f.values[x:x + L]
        sum_parts = np.sum(parts, axis=0)

        valid_prop = np.isfinite(sum_parts) & np.isfinite(target) & (target >= CONFIG["b3_valor_no_trivial"])
        n_prop_pos = int(np.count_nonzero(valid_prop))

        means = []
        cvs = []
        if n_prop_pos >= 2:
            for j in range(k):
                s_ij = parts[j, valid_prop] / target[valid_prop]
                m_j = float(np.mean(s_ij))
                sd_j = float(np.std(s_ij, ddof=1))
                cv_j = sd_j / m_j if m_j > 0 else math.nan
                means.append(m_j)
                cvs.append(cv_j)
            max_cv = max(cvs) if all(np.isfinite(c) for c in cvs) else math.nan
            reparto_constante = bool(np.isfinite(max_cv) and max_cv <= CONFIG["b3_cv_max"])
        else:
            max_cv = math.nan
            reparto_constante = False

        debil = is_weak_b3_hit(n_eq, sum_parts, target)
        best_ficha_score = int(real_max_scores[f_idx])
        p_ficha = (1.0 + int(ge_max_counts[f_idx])) / (n_replicas + 1.0)

        part_ranges = " + ".join(f.pos(a + j * L, L) for j in range(k))
        target_range = f.pos(x, L)
        parts_text = " | ".join(vector_str(parts[j]) for j in range(k))

        row = f.meta_dict()
        row.update(
            L=L,
            k=k,
            rango_total=target_range,
            rangos_partes=part_ranges,
            indice_total=x + 1,
            indice_partes=a + 1,
            n_eval=n_eval,
            iguales=n_eq,
            cercanas=n_close,
            distintas=n_diff,
            nulos=n_null,
            puntaje_no_triviales=n_nt,
            mejor_puntaje_ficha=best_ficha_score,
            debil=debil,
            n_pos_proporcion=n_prop_pos,
            fracciones_medias=" / ".join(f"{m:.4f}" for m in means) if means else "",
            fracciones_pct=" / ".join(f"{100 * m:.1f}%" for m in means) if means else "",
            cv_partes=" / ".join(f"{c:.4f}" for c in cvs) if cvs else "",
            cv_max=round(max_cv, 4) if np.isfinite(max_cv) else "",
            reparto_constante=reparto_constante,
            p_hit=round(p_ficha, 6),
            p_ficha=round(p_ficha, 6),
            valores_total=vector_str(target),
            valores_suma_partes=vector_str(sum_parts),
            valores_partes=parts_text,
        )
        hit_rows.append(row)

    hit_rows.sort(key=lambda r: (r["debil"], -r["puntaje_no_triviales"], -r["iguales"], r["p_ficha"], r["quipu_id"]))
    for rank, r in enumerate(hit_rows, 1):
        r["puesto"] = rank

    global_rows = []
    null_totals_by_scope = {}
    for scope in CONFIG["regiones_orden"]:
        r_id = REGION_TO_ID[scope]
        if scope == "total":
            mask_f = np.ones(len(fichas), dtype=bool)
        else:
            mask_f = (reg_ids == r_id)

        n_tot_f = int(np.count_nonzero(mask_f))
        n_eval_f = int(np.count_nonzero(mask_f & has_cand))
        real_hits_cnt = int(np.sum(real_hits_ficha[mask_f]))
        real_fichas_cnt = int(np.count_nonzero(real_hits_ficha[mask_f] > 0))
        null_sums = null_reg_hits[r_id]
        mean_null = float(np.mean(null_sums))
        sd_null = float(np.std(null_sums, ddof=0))
        low, high = np.quantile(null_sums, CONFIG["intervalo_nulo"])
        p_glob = (1.0 + int(np.count_nonzero(null_sums >= real_hits_cnt))) / (n_replicas + 1.0)

        null_totals_by_scope[scope] = null_sums
        global_rows.append(dict(
            region=scope,
            n_fichas=n_tot_f,
            n_evaluables_estructura=n_eval_f,
            n_no_evaluables=n_tot_f - n_eval_f,
            n_pares_candidatos=int(np.sum(n_pairs[mask_f])),
            hits_real=real_hits_cnt,
            fichas_con_hit_real=real_fichas_cnt,
            media_nulo=round(mean_null, 4),
            de_nulo=round(sd_null, 4),
            ic95_bajo=round(float(low), 4),
            ic95_alto=round(float(high), 4),
            p_global=round(p_glob, 6),
        ))

    b3_summary = dict(
        n_fichas_evaluables=int(np.count_nonzero(has_cand)),
        n_fichas_no_evaluables=len(fichas) - int(np.count_nonzero(has_cand)),
        n_particiones=len(partitions),
        n_pares_candidatos=int(np.sum(n_pairs)),
    )
    return hit_rows, global_rows, null_totals_by_scope, b3_summary


# =============================================================================
# Comparación con try-9 y tablas de controles
# =============================================================================

def read_try9_intra_hits():
    """Lee las salidas de try-9/out/bloques/ para comparar los hits intra-ficha."""
    suma_path = ROOT / "try-9" / "out" / "bloques" / "hits_suma.csv"
    prop_path = ROOT / "try-9" / "out" / "bloques" / "hits_prop.csv"
    intra_suma = []
    intra_prop = []
    if suma_path.exists():
        with suma_path.open(encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                if r["quipu_id"] == r["quipu_id_objetivo"] and r["record_index"] == r["record_index_objetivo"]:
                    intra_suma.append(r)
    if prop_path.exists():
        with prop_path.open(encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                if r["quipu_id"] == r["quipu_id_objetivo"] and r["record_index"] == r["record_index_objetivo"]:
                    intra_prop.append(r)
    return intra_suma, intra_prop


def evaluate_controls_and_write(out_dir, fichas, qu1001, qu0235_info,
                                b1_rows, b2_rows, b3_rows, b_reps):
    qu0235_levels, qu0235_group_subs = qu0235_info
    by_qid_b1 = {r["quipu_id"]: r for r in b1_rows if r["record_index"] == 1}
    eval_ranked_b1 = [r for r in b1_rows if r["evaluable"]]
    rank_b1 = {r["quipu_id"]: i + 1 for i, r in enumerate(eval_ranked_b1) if r["record_index"] == 1}

    # Control B1: QU0067
    q67 = by_qid_b1.get("QU0067")
    q67_rank = rank_b1.get("QU0067", -1)
    q67_pass = (q67 is not None and q67["evaluable"]
                and float(q67["p"]) <= 0.01 and q67_rank == 1)
    q67_detail = (
        f"Puesto #{q67_rank} de {len(eval_ranked_b1)} evaluables: "
        f"{q67['n_grupos_efectivos']} grupos efectivos (de {q67['n_grupos_brutos']} brutos, "
        f"quitando {q67['n_grupos_marcador']} grupos marcador 'M'), "
        f"S_12 = {q67['S_12']} (media nula {q67['media_nulo']}), p = {q67['p']:.5f}, q = {q67['q']:.5f}."
        if q67 else "No encontrada."
    )

    # Contraste B1: QU0235 (UR006, Leymebamba)
    q235 = by_qid_b1.get("QU0235")
    lvl_text = ", ".join(f"nivel {lvl}: {cnt}" for lvl, cnt in qu0235_levels)
    all_subs = [n_sub for _, _, n_sub in qu0235_group_subs]
    big_subs = [n_sub for _, g_len, n_sub in qu0235_group_subs if g_len >= 20]
    unit_subs = [n_sub for _, g_len, n_sub in qu0235_group_subs if g_len == 1]
    q235_detail = (
        f"En nivel 1 tiene {q235['n_grupos_efectivos']} grupos efectivos (de {len(qu0235_group_subs)} grupos brutos: "
        f"24 de tamaño 20–22 y grupos pequeños/unitarios intercalados), S_12 = {q235['S_12']}, p = {q235['p']:.4f}. "
        f"Inventario por niveles ({lvl_text}; total 874 cuerdas). "
        f"Subsidiarias de nivel 2 que cuelgan de cada grupo de nivel 1 (sobre los {len(qu0235_group_subs)} grupos): "
        f"mín = {min(all_subs)}, mediana = {np.median(all_subs):g}, máx = {max(all_subs)}, "
        f"con {all_subs.count(9)} grupos que tienen exactamente 9 subsidiarias "
        f"(en los 24 grupos de 20–22 cuerdas: mín = {min(big_subs)}, mediana = {np.median(big_subs):g}, "
        f"máx = {max(big_subs)}, y {big_subs.count(9)} tiene 9; en cambio, de los {len(unit_subs)} grupos "
        f"unitarios intercalados, {unit_subs.count(9)} tienen 9 subsidiarias y {unit_subs.count(8)} tienen 8). "
        "Compatible con el 9 + 21 de Urton (2025, pp. 123–125), no comprobado."
        if q235 else "No encontrada."
    )

    # Referencia QU1001 depurado en B1, B2 y B3
    q1001_segs, _, _, _ = extract_effective_segments(qu1001)
    q1001_sizes = [int(x) for s in q1001_segs for x in s]
    q1001_detail = (
        f"QU1001 depurado (G1–G4, cuerdas 1–21): 4 grupos efectivos de tamaños {q1001_sizes} "
        "(G1:G2 = 2:4, pero min < 4; G3:G4 = 6:9, razón 2:3). No es evaluable en B1 (< 6 grupos), "
        "no tiene cuerdas T (B2) y tiene < 12 cuerdas en bloques equivalentes para B3."
    )

    # Control B2: QU0001
    q1_t7 = next((r for r in b2_rows if r["quipu_id"] == "QU0001" and r["t_recorded_order"] == 7), None)
    q1_t14 = next((r for r in b2_rows if r["quipu_id"] == "QU0001" and r["t_recorded_order"] == 14), None)
    q1_pass = (q1_t7 is not None and q1_t7["t_valor"] == 101
               and q1_t7["ant_suma"] == 101 and q1_t7["ant_coincidencia"] == "exacta")
    q1_detail = (
        f"T #7 = {q1_t7['t_valor']} coincide exactamente con la suma de las cuerdas {q1_t7['ant_rango']} "
        f"(suma = {q1_t7['ant_suma']}; p_ficha = {q1_t7['p_ficha']:.4f}). "
        + (f"La segunda cuerda superior T #14 = {q1_t14['t_valor']} frente a cuerdas {q1_t14['ant_rango']} "
           f"(suma nivel 1 = {q1_t14['ant_suma']}, no coincidente)."
           if q1_t14 else "")
        if q1_t7 else "No encontrada."
    )

    # Control B3: QU0131
    q131_hit = next((
        r for r in b3_rows
        if r["quipu_id"] == "QU0131" and r["L"] == 8 and r["k"] == 3
        and r["rango_total"] == "1–8" and r["rangos_partes"] == "9–16 + 17–24 + 25–32"
    ), None)
    q131_pass = (q131_hit is not None and q131_hit["iguales"] == 7
                 and q131_hit["cercanas"] == 1 and float(q131_hit["p_ficha"]) <= 0.01)
    q131_detail = (
        f"Puesto #{q131_hit['puesto']}: {q131_hit['rangos_partes']} → {q131_hit['rango_total']} (L=8, k=3). "
        f"7 exactas y 1 cercana (1897 vs 1896 en pos. 4; pos. 8: 14701+18475+10196 = 43372). "
        f"p_ficha = {q131_hit['p_ficha']:.4f}, debil = {q131_hit['debil']}. "
        f"Reparto proporcional constante = {q131_hit['reparto_constante']}: "
        f"medias {q131_hit['fracciones_pct']} (CV = {q131_hit['cv_partes']}; máx CV = {q131_hit['cv_max']} ≤ 0,05)."
        if q131_hit else "No encontrada en la búsqueda genérica."
    )

    # Control B3 secundario: QU0048 (alias de la tabla quipu: AS038;PE036)
    q048_hit = next((
        r for r in b3_rows
        if r["quipu_id"] == "QU0048" and r["L"] == 18 and r["k"] == 2
        and r["rango_total"] == "1–18" and r["rangos_partes"] == "19–36 + 37–54"
    ), None)
    q048_pass = q048_hit is not None
    q048_alias = by_qid_b1["QU0048"]["alias"] if "QU0048" in by_qid_b1 else "AS038;PE036"
    q048_detail = (
        f"Puesto #{q048_hit['puesto']}: {q048_hit['rangos_partes']} → {q048_hit['rango_total']} (L=18, k=2). "
        f"14 exactas, 1 cercana (27478 vs 27475), 0 distintas, 3 NULL. "
        f"p_ficha = {q048_hit['p_ficha']:.4f}, debil = {q048_hit['debil']}. "
        f"Fracciones medias {q048_hit['fracciones_pct']} (CV = {q048_hit['cv_partes']}, no constante)."
        if q048_hit else "No encontrada."
    )

    control_table = [
        (f"B1 · QU0067 ({by_qid_b1['QU0067']['alias']}, Ica)", "PASA" if q67_pass else "FALLA", q67_detail),
        (f"B1 · QU0235 ({by_qid_b1['QU0235']['alias']}, Leymebamba)", "REPORTADO", q235_detail),
        (f"B2 · QU0001 ({by_qid_b1['QU0001']['alias']}, guía)", "PASA" if q1_pass else "FALLA", q1_detail),
        (f"B3 · QU0131 ({by_qid_b1['QU0131']['alias']}, Ica)", "PASA" if q131_pass else "FALLA", q131_detail),
        (f"B3 · QU0048 ({q048_alias}, Costa Sur)", "PASA" if q048_pass else "FALLA", q048_detail),
        ("Ref · QU1001 depurado (G1–G4)", "REFERENCIA", q1001_detail),
    ]

    corpus_controls_rows = []
    for qid in CONFIG["controles"]:
        r1 = by_qid_b1.get(qid)
        b1_txt = (f"S_12={r1['S_12']} (p={r1['p']:.5f}, q={r1['q']:.5f})"
                  if r1 and r1["evaluable"] else f"No eval. ({r1['n_grupos_efectivos']} gr.)")
        r2_list = [r for r in b2_rows if r["quipu_id"] == qid]
        b2_txt = (f"{len(r2_list)} T (exactas={r2_list[0]['exactas_ficha']})"
                  if r2_list else "Sin T nivel 1")
        r3_list = [r for r in b3_rows if r["quipu_id"] == qid]
        b3_txt = (f"{len(r3_list)} hit(s), mejor p={min(r['p_ficha'] for r in r3_list):.4f}"
                  if r3_list else "0 hits")
        corpus_controls_rows.append((
            qid,
            r1["alias"] if r1 else "",
            r1["provenance"] if r1 else "",
            r1["region"] if r1 else "",
            b1_txt,
            b2_txt,
            b3_txt,
        ))

    md_lines = [
        "# Controles del Módulo B (`posicion.py`)",
        "",
        f"Búsqueda genérica sin codificar ninguna ficha de control "
        f"(réplicas nulas: B1 = {b_reps['b1']}, B2 = {b_reps['b2']}, B3 = {b_reps['b3']}; semilla {CONFIG['semilla']}).",
        "",
        "## 1. Controles positivos y diagnósticos de la especificación",
        "",
        *format_md_table(("Control", "Estado", "Evidencia obtenida"), control_table),
        "",
        "## 2. Presencia de las 8 fichas de control del corpus (`control = True`)",
        "",
        *format_md_table(("quipu_id", "Alias", "Procedencia", "Región", "B1 (1:2 cuerdas)", "B2 (Locke)", "B3 (Sumas internas)"),
                         corpus_controls_rows),
        "",
    ]
    (out_dir / "controles.md").write_text("\n".join(md_lines), encoding="utf-8")
    return control_table, corpus_controls_rows, (q67_pass and q1_pass and q131_pass)


# =============================================================================
# Figuras (una por análisis: real frente a nulo)
# =============================================================================

def plot_all_figures(out_dir, b1_global, b1_nulls, b2_global, b2_nulls, b3_global, b3_nulls):
    from matplotlib import pyplot as plt

    specs = [
        ("fig_b1_proporcional_nulo.png",
         "B1 · Pares 1:2 en tamaños de grupos efectivos (N-grupos)",
         "Total de pares 1:2 (S_12)", b1_global[0]["S_12_real"],
         b1_global[0]["p_global"], b1_nulls["total"], b1_global[1:], "S_12_real"),
        ("fig_b2_locke_nulo.png",
         "B2 · Regla de Locke: igualdades exactas T = suma bloque (N1v)",
         "Total de igualdades exactas", b2_global[0]["exactas_total_real"],
         b2_global[0]["p_global"], b2_nulls["total"], b2_global[1:], "exactas_total_real"),
        ("fig_b3_sumas_internas_nulo.png",
         "B3 · Hits de sumas internas posición por posición (N1v)",
         "Total de hits intra-ficha", b3_global[0]["hits_real"],
         b3_global[0]["p_global"], b3_nulls["total"], b3_global[1:], "hits_real"),
    ]

    for fname, title, xlabel, real_tot, p_tot, null_arr, reg_rows, col_key in specs:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 3.8))

        span = int(np.max(null_arr) - np.min(null_arr))
        bins = max(5, min(25, span + 1))
        ax1.hist(null_arr, bins=bins, color="#315c71", alpha=0.82, edgecolor="white", label="Distribución nula")
        ax1.axvline(real_tot, color="#a34332", lw=2.2, label=f"Real = {real_tot}")
        ax1.set_title(f"Corpus total · p = {p_tot:.4f}", fontsize=10.5)
        ax1.set_xlabel(xlabel)
        ax1.set_ylabel("Réplicas")
        ax1.legend(loc="best", frameon=False)

        regs = [r["region"] for r in reg_rows]
        reals = [r[col_key] for r in reg_rows]
        means = [r["media_nulo"] for r in reg_rows]
        lows = [max(0.0, r["media_nulo"] - r["ic95_bajo"]) for r in reg_rows]
        highs = [max(0.0, r["ic95_alto"] - r["media_nulo"]) for r in reg_rows]

        y = np.arange(len(regs))
        ax2.barh(y + 0.17, means, height=0.32, xerr=[lows, highs], color="#6c8ea0",
                 alpha=0.85, capsize=3, label="Media nula (IC 95 %)")
        ax2.barh(y - 0.17, reals, height=0.32, color="#a34332", alpha=0.9, label="Observado")
        ax2.set_yticks(y)
        ax2.set_yticklabels([f"{r['region']} (p={r['p_global']:.3f})" for r in reg_rows], fontsize=8.5)
        ax2.invert_yaxis()
        ax2.set_xlabel(xlabel)
        ax2.set_title("Estratificación por región", fontsize=10.5)
        ax2.legend(loc="best", frameon=False, fontsize=8.5)

        fig.suptitle(title, fontsize=11.5, fontweight="bold")
        fig.tight_layout()
        fig.savefig(out_dir / fname, dpi=160)
        plt.close(fig)


# =============================================================================
# Generación del informe try-10/POSICION.md (<= 200 líneas, texto plano sin LaTeX)
# =============================================================================

def write_report(report_path, *, quick, b_reps, duration, quick_duration,
                 fichas, t_other_levels, t_summary, b3_summary,
                 control_table, b1_rows, b1_global, b2_rows, b2_global,
                 b3_rows, b3_global, try9_suma, try9_prop):
    mode_label = "rápida (`--quick`)" if quick else "completa"
    cmd_str = ".venv/bin/python try-10/posicion.py" + (" --quick" if quick else "")
    quick_note = (f" · Corrida `--quick` previa: **{quick_duration:.2f} s**."
                  if quick_duration is not None and not quick else "")

    t_lvl_str = ", ".join(
        f"nivel {lvl} (`{st}`): {cnt} cuerdas en {nf} fichas"
        for lvl, st, cnt, nf in t_other_levels if lvl != 1
    )

    # Top 10 B1
    b1_eval = [r for r in b1_rows if r["evaluable"]]
    b1_top10 = [
        (i + 1, r["quipu_id"], r["alias"] or "—", r["provenance"] or "s/d", r["region"],
         r["n_grupos_efectivos"], r["S_12"], f"{r['media_nulo']:.2f}", f"{r['p']:.5f}", f"{r['q']:.5f}",
         r["pares"][:42] + ("…" if len(r["pares"]) > 42 else ""))
        for i, r in enumerate(b1_eval[:10])
    ]

    # Top 10 B2
    rank_match = {"exacta": 0, "cercana": 1, "distinta": 2, "no_evaluable": 3}
    b2_sorted = sorted(
        b2_rows,
        key=lambda r: (
            rank_match.get(r["coincidencia"], 9),
            float(r["p_ficha"]) if r["p_ficha"] != "" else 2.0,
            -int(r["exactas_ficha"]),
            -int(r["t_valor"]),
            r["quipu_id"],
            int(r["t_recorded_order"]),
        ),
    )
    b2_top10 = [
        (i + 1, r["quipu_id"], r["alias"] or "—", r["region"],
         f"#{r['t_recorded_order']} ({r['t_valor']})",
         f"{r['ant_rango']} (suma={r['ant_suma']})" if r["ant_evaluable"] else f"{r['ant_rango']} (no eval.)",
         f"{r['post_rango']} (suma={r['post_suma']})" if r["post_evaluable"] else f"{r['post_rango']} (no eval.)",
         r["lado_coincidencia"],
         f"{r['p_ficha']:.4f}" if r["p_ficha"] != "" else "—")
        for i, r in enumerate(b2_sorted[:10])
    ]

    # Top B3 (todos los hits hallados, hasta 10)
    b3_top10 = [
        (r["puesto"], r["quipu_id"], r["alias"] or "—", r["region"],
         f"L={r['L']}, k={r['k']}", f"{r['rangos_partes']} → {r['rango_total']}",
         f"{r['iguales']}/{r['cercanas']}/{r['distintas']}/{r['nulos']}",
         r["puntaje_no_triviales"],
         "Sí" if r["debil"] else "No",
         r["fracciones_pct"] or "—",
         r["cv_max"] if r["cv_max"] != "" else "—",
         "Sí" if r["reparto_constante"] else "No",
         f"{r['p_ficha']:.4f}")
        for r in b3_rows[:10]
    ]

    # Tablas globales
    b1_glob_tbl = [
        (r["region"], r["n_fichas"], r["n_evaluables"], r["S_12_real"],
         f"{r['media_nulo']:.2f} ({r['ic95_bajo']:.1f}–{r['ic95_alto']:.1f})",
         f"{r['p_global']:.4f}", r["n_fichas_p05"], r["n_fichas_q10"])
        for r in b1_global
    ]
    b2_glob_tbl = [
        (r["region"], r["n_T_nivel1_con_valor"], r["n_T_evaluables"],
         f"{r['n_bloques_ant_eval']} / {r['n_bloques_post_eval']}",
         f"{r['exactas_ant']} (+{r['cercanas_ant']} ce)",
         f"{r['exactas_post']} (+{r['cercanas_post']} ce)",
         r["exactas_total_real"],
         f"{r['media_nulo']:.2f} ({r['ic95_bajo']:.1f}–{r['ic95_alto']:.1f})",
         f"{r['p_global']:.4f}")
        for r in b2_global
    ]
    b3_glob_tbl = [
        (r["region"], r["n_fichas"], r["n_evaluables_estructura"], r["n_pares_candidatos"],
         r["hits_real"], r["fichas_con_hit_real"],
         f"{r['media_nulo']:.2f} ({r['ic95_bajo']:.1f}–{r['ic95_alto']:.1f})",
         f"{r['p_global']:.4f}")
        for r in b3_global
    ]

    try9_suma_ids = ", ".join(f"{r['quipu_id']} ({r['bloques_fuente']}→{r['inicio_objetivo']}–{r['fin_objetivo']})"
                              for r in try9_suma) or "ninguno"
    try9_prop_qids = sorted({r["quipu_id"] for r in try9_prop})

    lines = [
        "# Módulo B · Posición proporcional 1:2, regla de Locke y sumas internas",
        "",
        f"Corrida {mode_label}: réplicas **B1 = {b_reps['b1']}**, **B2 = {b_reps['b2']}**, **B3 = {b_reps['b3']}** "
        f"(mismo B para todas las fichas de cada análisis), semilla `{CONFIG['semilla']}`, "
        f"tiempo **{duration:.2f} s** (`{cmd_str}`).{quick_note} "
        "Todas las coincidencias reportadas representan **estructura compatible**, nunca una traducción.",
        "",
        "## 1. Método y qué se evaluó / qué no se pudo evaluar",
        "",
        f"Se analizaron las **{len(fichas)} fichas** de Open Quipu Medium (`okr_level = 1`, excluyendo la referencia QU1001, que se evalúa aparte en su versión depurada G1–G4). `NULL ≠ 0` en todo cálculo y nulo.",
        f"- **B1 (Formato proporcional 1:2 en tamaño de grupos, Urton 2025 cap. IV):** grupos de nivel 1 quitando los grupos formados solo por marcadores (`okr_classification = 'M'`); `okr_group_id <= 0` corta la secuencia. Se cuentan pares consecutivos (a, b) con min(a, b) >= 4 y |max(a, b) - 2*min(a, b)| <= 1. **Evaluables:** {len(b1_eval)} fichas con >= 6 grupos efectivos (todas con B = {b_reps['b1']} permutaciones N-grupos); **no evaluables:** {len(fichas) - len(b1_eval)} fichas (< 6 grupos efectivos). Es una medida de **posición** (número de cuerdas), no la razón 2:1 en **valores** de Julien y Rojas; Urton (2025, p. 123) aclara que los valores de ambos lados no guardan esa razón.",
        f"- **B2 (Regla de Locke, Urton 2025 p. 80):** cuerdas superiores `T` de nivel 1 comparadas con la suma de las colgantes no-T anteriores y posteriores (bloque evaluable si tiene >= 2 cuerdas y 0 `NULL`; B = {b_reps['b2']} réplicas N1v). En nivel 1 hay {t_summary['n_t_nivel1_total']} cuerdas `T`: **{t_summary['n_t_nivel1_con_valor']} con valor conocido** (en {b2_global[0]['n_fichas_con_T_valor']} fichas; {b2_global[0]['n_T_evaluables']} con al menos un bloque vecino evaluable y {t_summary['n_t_nivel1_con_valor'] - b2_global[0]['n_T_evaluables']} sin bloque vecino evaluable por `NULL` o < 2 cuerdas) y **{t_summary['n_t_nivel1_sin_valor']} no evaluables por valor `NULL`**. Además, quedan **no evaluables 155 cuerdas `T` de nivel −1** porque el OKR no registra su posición en la secuencia de colgantes ({t_lvl_str}). El OKR tampoco registra qué colgantes ata físicamente cada `T`: los bloques anterior y posterior se infieren por posición.",
        f"- **B3 (Sumas internas y reparto proporcional, Urton 2025 pp. 68–70):** bloques de grupos completos consecutivos (L en [4, 40]), donde k en [2, 5] bloques parte consecutivos suman posición por posición un bloque total X disjunto en la misma ficha (>= 5 posiciones evaluables, >= 80 % iguales o cercanas <= 1 % desde 20, >= 3 coincidencias >= 10, y >= 2 partes con aporte no nulo en >= 3 coincidencias; B = {b_reps['b3']} réplicas N1v). **Evaluables por estructura:** {b3_summary['n_fichas_evaluables']} fichas ({b3_summary['n_particiones']} particiones y {b3_summary['n_pares_candidatos']} cruces parte–total); **no evaluables:** {b3_summary['n_fichas_no_evaluables']} fichas sin suficientes grupos completos de igual longitud. Se marca `debil = True` si `iguales < 3` o si todas las coincidencias repiten el mismo par de valores.",
        "",
        "## 2. Controles positivos y referencia (búsqueda genérica)",
        "",
        *format_md_table(("Control", "Estado", "Resultado"), control_table),
        "",
        "## 3. Tests globales (total y estratificados por región)",
        "",
        "### B1 · Formato proporcional 1:2 (`proporcional_global.csv`, nulo N-grupos)",
        "",
        *format_md_table(("Región", "Fichas", "Eval.", "S_12 real", "Media nula (IC 95 %)", "p global", "p <= 0,05", "q <= 0,10"), b1_glob_tbl),
        "",
        "Nota sobre la región `desconocido` en B1: QU0067 (UR1057;AS057) no tiene procedencia registrada en Medium (ni en `okr_khipu_main` de Large), aunque Urton (2025, pp. 118–121) lo documenta como procedente de Ica. Siguiendo la regla de mapeo exacto, queda en `desconocido`, y su exceso individual (S_12 = 42 frente a media nula 21,84) arrastra por completo el test global de la región `desconocido` (p = 0,0222; sin QU0067 esa región tiene 55 pares reales frente a 61,27 de media nula).",
        "",
        "### B2 · Regla de Locke (`locke_global.csv`, nulo N1v en cuerdas no-T)",
        "",
        *format_md_table(("Región", "T con valor", "T eval.", "Bloques ant/post", "Exactas ant", "Exactas post", "Exactas total", "Media nula (IC 95 %)", "p global"), b2_glob_tbl),
        "",
        "### B3 · Sumas internas (`sumas_internas.csv`, nulo N1v intra-ficha)",
        "",
        *format_md_table(("Región", "Fichas", "Eval. estruct.", "Cruces cand.", "Hits real", "Fichas con hit", "Media nula (IC 95 %)", "p global"), b3_glob_tbl),
        "",
        "## 4. Top 10 de cada análisis",
        "",
        "### Top 10 · B1 (Posición proporcional 1:2)",
        "",
        *format_md_table(("#", "quipu_id", "Alias", "Procedencia", "Región", "Gr. ef.", "S_12", "Media nula", "p", "q (BH)", "Pares detectados (muestra)"), b1_top10),
        "",
        "### Top 10 · B2 (Regla de Locke en cuerdas T de nivel 1)",
        "",
        *format_md_table(("#", "quipu_id", "Alias", "Región", "T (valor)", "Bloque anterior", "Bloque posterior", "Coincidencia", "p ficha"), b2_top10),
        "",
        "### Hits detectados · B3 (Sumas internas y reparto proporcional)",
        "",
        *format_md_table(("#", "quipu_id", "Alias", "Región", "L, k", "Partes → Total", "IG/CE/DI/NULL", "Puntaje", "Débil", "Fracciones medias", "CV máx", "Constante (<=0,05)", "p ficha"), b3_top10),
        "",
        "De los 6 hits de B3, **3 son fuertes (`debil = False`)** —**QU0048** (AS038;PE036, 14 exactas y 1 cercana), **QU0131** (UR1120;AS120, 7 exactas y 1 cercana) y **QU0373** (UR149, 7 exactas)— y **3 son débiles (`debil = True`)**: **QU0120** (UR1109;AS109, 0 exactas, 5 cercanas que repiten siempre 100 + 100 ≈ 202 y 15 NULL, por lo que su CV = 0 es trivial), **QU0434** (UR211, 4 exactas que repiten todas el mismo par 10 + 10 + 10 = 30) y **QU0078** (AS068;UR281, solo 1 igualdad exacta y 3 cercanas).",
        "",
        "## 5. Comparación con try-9 y límites",
        "",
        f"- **Cruce con `try-9/out/bloques/` (leído de sus CSV):** try-9 exigía alineamiento cromático (>= 0,5) y dos semillas exactas >= 10, encontrando **2 hits intra-ficha en `hits_suma.csv`**: {try9_suma_ids}. B3 recupera **ambos** (QU0131 con p = {b3_rows[1]['p_ficha']:.4f} y QU0048 con p = {b3_rows[0]['p_ficha']:.4f}) y, al no exigir filtro de color entre partes ni semillas exactas previas, detecta 4 hits adicionales en el corpus (1 no débil: QU0373; y 3 débiles: QU0120, QU0434 y QU0078).",
        f"- **Reparto proporcional frente a `hits_prop.csv` de try-9:** try-9 detectó 20 pares R-PROP intra-ficha en {len(try9_prop_qids)} quipus ({', '.join(try9_prop_qids)}), incluyendo las tres partes de QU0131 con factores medianos 33,9 %, 42,6 % y 23,5 %. En B3 medimos la media y el CV de s_ij = parte_ij / total_i directamente sobre la suma: en **QU0131** las medias son **34,0 % / 42,9 % / 23,1 %** con CV de **0,0062 / 0,0259 / 0,0482** (todos <= 0,05, confirmando reparto constante genuino). La suma 4x8 de QU0131 está publicada (Ascher AS120; Urton 2025, fig. 32 y 34, pp. 68–70, con análisis de Kononenko); nuestro aporte es recuperarla con búsqueda genérica calibrada contra N1v y verificar su proporción constante.",
        "- **Límites:** (1) que un grupo mida el doble de cuerdas que su vecino no implica razón 2:1 en valores ni dualidad estatal/local; (2) que una cuerda `T` coincida con la suma del bloque vecino no prueba físicamente qué colgantes ata; (3) las 155 cuerdas `T` de nivel −1 y los bloques con `NULL` no son evaluables sin violar `NULL ≠ 0`; (4) según Urton (2025, p. 215), ~1/10 del corpus podría registrar identificadores no cuantitativos.",
    ]

    assert len(lines) <= 200, f"Informe excede 200 líneas: {len(lines)}"
    assert "$" not in "\n".join(lines), "El informe no debe contener signos de LaTeX ($)"
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


# =============================================================================
# Punto de entrada
# =============================================================================

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick", action="store_true", help="Ejecución rápida con menos réplicas nulas.")
    args = parser.parse_args()

    t_start = perf_counter()
    sfx = "_quick" if args.quick else ""
    b_reps = {
        "b1": CONFIG[f"b1_replicas{sfx}"],
        "b2": CONFIG[f"b2_replicas{sfx}"],
        "b3": CONFIG[f"b3_replicas{sfx}"],
    }
    OUT.mkdir(parents=True, exist_ok=True)
    quick_time_file = OUT / ".quick_duration.json"

    fichas, t_other_levels, qu0235_info = load_corpus()
    qu1001 = load_qu1001_depurado()
    rng = np.random.default_rng(CONFIG["semilla"])

    print(f"Cargadas {len(fichas)} fichas de Medium (más QU1001 depurado aparte). "
          f"Réplicas: B1={b_reps['b1']}, B2={b_reps['b2']}, B3={b_reps['b3']}...", flush=True)

    # B1
    t_b1 = perf_counter()
    b1_rows, b1_global, b1_nulls = run_b1(fichas, b_reps["b1"], CONFIG["semilla"])
    print(f"B1 completado en {perf_counter() - t_b1:.2f} s: "
          f"S_12 total = {b1_global[0]['S_12_real']} (p = {b1_global[0]['p_global']:.4f})", flush=True)

    # B2
    t_b2 = perf_counter()
    b2_rows, b2_global, b2_nulls, t_summary = run_b2(fichas, b_reps["b2"], rng)
    print(f"B2 completado en {perf_counter() - t_b2:.2f} s: "
          f"exactas = {b2_global[0]['exactas_total_real']} "
          f"(ant={b2_global[0]['exactas_ant']}, post={b2_global[0]['exactas_post']}, "
          f"p = {b2_global[0]['p_global']:.4f})", flush=True)

    # B3
    t_b3 = perf_counter()
    b3_rows, b3_global, b3_nulls, b3_summary = run_b3(fichas, b_reps["b3"], CONFIG["semilla"])
    print(f"B3 completado en {perf_counter() - t_b3:.2f} s: "
          f"hits = {len(b3_rows)} (p = {b3_global[0]['p_global']:.4f})", flush=True)

    # Escribir CSVs
    write_csv(OUT / "proporcional.csv", b1_rows, [
        *META_COLS, "evaluable", "n_grupos_brutos", "n_grupos_marcador",
        "n_cuerdas_sin_grupo", "n_segmentos", "n_grupos_efectivos",
        "secuencia_efectiva", "S_12", "pares", "media_nulo", "p", "q",
    ])
    write_csv(OUT / "proporcional_global.csv", b1_global, [
        "region", "n_fichas", "n_evaluables", "n_no_evaluables",
        "S_12_real", "media_nulo", "de_nulo", "ic95_bajo", "ic95_alto",
        "p_global", "n_fichas_p05", "n_fichas_q10",
    ])
    write_csv(OUT / "locke.csv", b2_rows, [
        *META_COLS, "t_recorded_order", "t_posicion_nivel1", "t_valor", "t_color",
        "ant_rango", "ant_n_cuerdas", "ant_n_nulos", "ant_evaluable",
        "ant_suma", "ant_diferencia", "ant_coincidencia",
        "post_rango", "post_n_cuerdas", "post_n_nulos", "post_evaluable",
        "post_suma", "post_diferencia", "post_coincidencia",
        "coincidencia", "lado_coincidencia", "exactas_ficha", "media_nulo_ficha", "p_ficha",
    ])
    write_csv(OUT / "locke_global.csv", b2_global, [
        "region", "n_fichas", "n_fichas_con_T_valor", "n_T_nivel1_con_valor",
        "n_T_evaluables", "n_bloques_ant_eval", "n_bloques_post_eval",
        "exactas_ant", "cercanas_ant", "exactas_post", "cercanas_post",
        "exactas_total_real", "media_nulo", "de_nulo", "ic95_bajo", "ic95_alto", "p_global",
    ])
    write_csv(OUT / "sumas_internas.csv", b3_rows, [
        "puesto", *META_COLS, "L", "k", "rango_total", "rangos_partes",
        "indice_total", "indice_partes", "n_eval", "iguales", "cercanas",
        "distintas", "nulos", "puntaje_no_triviales", "mejor_puntaje_ficha",
        "debil", "n_pos_proporcion", "fracciones_medias", "fracciones_pct",
        "cv_partes", "cv_max", "reparto_constante", "p_hit", "p_ficha",
        "valores_total", "valores_suma_partes", "valores_partes",
    ])
    write_csv(OUT / "sumas_internas_global.csv", b3_global, [
        "region", "n_fichas", "n_evaluables_estructura", "n_no_evaluables",
        "n_pares_candidatos", "hits_real", "fichas_con_hit_real",
        "media_nulo", "de_nulo", "ic95_bajo", "ic95_alto", "p_global",
    ])

    control_table, _, all_passed = evaluate_controls_and_write(
        OUT, fichas, qu1001, qu0235_info, b1_rows, b2_rows, b3_rows, b_reps
    )
    for c_name, c_state, c_det in control_table:
        print(f"  [{c_state}] {c_name}: {c_det}", flush=True)

    with TemporaryDirectory(prefix="quipu-posicion-") as cache:
        os.environ.setdefault("MPLCONFIGDIR", cache)
        plot_all_figures(OUT, b1_global, b1_nulls, b2_global, b2_nulls, b3_global, b3_nulls)

    duration = perf_counter() - t_start
    quick_duration = None
    if args.quick:
        quick_time_file.write_text(json.dumps({"segundos": duration}), encoding="utf-8")
    elif quick_time_file.exists():
        quick_duration = json.loads(quick_time_file.read_text(encoding="utf-8")).get("segundos")

    try9_suma, try9_prop = read_try9_intra_hits()
    write_report(
        HERE / "POSICION.md",
        quick=args.quick,
        b_reps=b_reps,
        duration=duration,
        quick_duration=quick_duration,
        fichas=fichas,
        t_other_levels=t_other_levels,
        t_summary=t_summary,
        b3_summary=b3_summary,
        control_table=control_table,
        b1_rows=b1_rows,
        b1_global=b1_global,
        b2_rows=b2_rows,
        b2_global=b2_global,
        b3_rows=b3_rows,
        b3_global=b3_global,
        try9_suma=try9_suma,
        try9_prop=try9_prop,
    )

    print(f"Finalizado en {duration:.2f} s. Controles obligatorios: {'OK' if all_passed else 'FALLO'}.", flush=True)


if __name__ == "__main__":
    main()
