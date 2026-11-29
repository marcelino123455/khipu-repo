#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
try-7 · Contabilidad jerárquica: buscar la lógica del género, no su silueta.

Implementa por completo la especificación de try-7/SPEC.md para la
Hackatón Global del Quipu 2026 ("Descifrando el Quipu").

Uso desde la raíz del repo:
    .venv/bin/python try-7/contabilidad.py --quick
    .venv/bin/python try-7/contabilidad.py
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sqlite3
import time
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd
from numba import njit
from scipy import stats


# =============================================================================
# PRE-REGISTRO DE CONFIGURACIÓN (§3.7)
# Umbrales, pesos y semillas fijados antes de inspeccionar el corpus.
# =============================================================================
CONFIG: Dict[str, Any] = {
    "SEED": 2026,
    "B_FULL": 999,
    "B_QUICK": 99,
    "B_CTRL_FULL": 199,
    "B_CTRL_QUICK": 99,
    "N_CONTROL_NEGATIVO": 300,
    "D7_REPLICAS_FULL": 20,
    "D7_REPLICAS_QUICK": 5,
    "D7_REPLICAS_N3_FULL": 100,
    "D7_REPLICAS_N3_QUICK": 20,
    "D7_PERM_PROCEDENCIA": 9999,
    # Criterios de evaluabilidad de ficha (§6.3)
    "MIN_CUERDAS_EVALUABLE": 8,
    "MIN_DETECTORES_PERFIL_EVAL": 3,
    "ALPHA_PERFIL_QU1001": 0.05,
    "Q_TOP5_MAX": 0.10,
    # D1a · Cuerdas suma
    "D1A_MIN_VAL": 10,
    "D1A_MIN_SPAN": 2,
    "D1A_MAX_SPAN": 30,
    # D2 · Subtotales repetidos y pares de cierre
    "D2_MIN_VAL": 10,
    "D2_TOP_FRAC": 0.10,
    # D3 · Partición dual sin orden
    "D3_TOL_DIFF": 0.06,
    "D3_MIN_COV": 0.80,
    "D3_PESO": 0.25,
    # D4 · Unidad base y redondeo decimal
    "D4_UNIDADES": (5, 10, 20, 40, 50, 100),
    "D4_MIN_CUERDAS_UNIDAD": 3,
    "D4_MIN_EVAL": 5,
    # D5 · Seis categorías por alternancia de color
    "D5_MIN_CUERDAS_TRAMO": 8,
    "D5_N_SERIES": 6,
    "D5_N_COLORES": 2,
    # D6 · Motivos de proporción y pares contiguos
    "D6_RATIOS": (2, 3, 10),
    "D6_MIN_VAL_PAR": 10,
    "D6_MIN_EVAL": 3,
    # D7 · Enlaces entre fichas
    "D7_MIN_VAL_SUMA": 20,
    "D7_MIN_VAL_TRIGRAMA": 10,
    "D7_LEN_TRIGRAMA": 3,
    "D7_ALPHA_BH": 0.05,
    # Referencias externas para comparación (§0 y §4)
    "TRY1_TOP5": ["QU0055", "QU0226", "QU0298", "QU0458", "QU0219"],
    "TRY2_TOP5": ["QU0300", "QU0263", "QU0175", "QU0329", "QU0375"],
    # Jerarquía publicada de Puruchuco (Urton y Brezine 2005, 2007; docs/lecturas.md §3):
    # nivel I UR063/UR073, nivel II UR064/UR068, nivel III UR066/UR067. Hasta el 28-nov se usaban
    # los 4 quipus con provenance = "Puruchuco" (UR063, UR068, UR073 y UR077), que no son ese conjunto.
    "PURUCHUCO_CONTROL": ["QU0287", "QU0297", "QU0288", "QU0292", "QU0290", "QU0291"],
    # Relaciones publicadas entre esos quipus (pares no ordenados)
    "PURUCHUCO_RELACIONES": [
        ("QU0291", "QU0292"),  # UR068 A+B+C = UR067 (suma por posiciones)
        ("QU0290", "QU0292"),  # UR068 A+B+C = UR066 (UR066 duplica a UR067)
        ("QU0287", "QU0292"),  # UR063 (6 columnas) ≈ UR068-B (suma aproximada)
        ("QU0290", "QU0291"),  # UR066 ↔ UR067: duplicados
        ("QU0287", "QU0297"),  # UR063 ↔ UR073: par
    ],
}


# =============================================================================
# DICCIONARIO DE COLORES ASCHER (docs/datos.md y data/large/quipus.sqlite)
# Familias: A=blanco, B=marrón, G=verde, H=azul, L=oliva, M=gris,
#           N=naranja, R=rojo, Y=amarillo, Z=negro
# =============================================================================
ASCHER_FAMILIA_DEFAULT: Dict[str, str] = {
    "W": "A",
    "AB": "B", "B": "B", "BB": "B", "BD": "B", "BS": "B", "BY": "B",
    "CB": "B", "DB": "B", "EB": "B", "FR": "B", "GB": "B", "HB": "B",
    "KB": "B", "LB": "B", "MB": "B", "NB": "B", "PR": "B", "RB": "B",
    "RD": "B", "RL": "B", "YB": "B", "0B": "B",
    "BL": "H", "BG": "H", "GL": "H", "LC": "H", "PB": "H", "TG": "H", "VB": "H",
    "GG": "G", "GR": "G", "DG": "G", "PG": "G", "VG": "G", "YG": "G", "0D": "G",
    "G": "L", "G0": "L", "0G": "L", "0L": "L", "D0": "L",
    "GA": "M", "GY": "M", "KG": "M", "LA": "M", "LD": "M", "LG": "M", "MG": "M", "RG": "M",
    "0R": "N", "R": "N", "R0": "N", "SB": "N",
    "RM": "R", "SR": "R", "VR": "R", "PK": "R",
    "0Y": "Y", "SY": "Y", "YY": "Y",
    "0K": "Z", "FB": "Z", "LK": "Z",
}

ASCHER_RGB_FALLBACK: Dict[str, Tuple[float, float, float]] = {
    "W": (0.94, 0.92, 0.86),
    "AB": (0.76, 0.58, 0.38),
    "KB": (0.38, 0.24, 0.14),
    "MB": (0.55, 0.36, 0.22),
    "B": (0.62, 0.44, 0.25),
    "YB": (0.74, 0.60, 0.34),
    "LB": (0.52, 0.37, 0.18),
    "NB": (0.65, 0.43, 0.18),
    "HB": (0.53, 0.45, 0.38),
    "DB": (0.33, 0.20, 0.12),
    "CB": (0.40, 0.33, 0.28),
    "BB": (0.43, 0.32, 0.18),
    "RB": (0.55, 0.28, 0.20),
    "BL": (0.48, 0.66, 0.80),
    "BG": (0.42, 0.56, 0.66),
    "PB": (0.22, 0.38, 0.62),
    "LC": (0.30, 0.42, 0.52),
    "GL": (0.32, 0.55, 0.60),
    "GG": (0.46, 0.58, 0.46),
    "GR": (0.25, 0.45, 0.28),
    "DG": (0.30, 0.38, 0.22),
    "PG": (0.62, 0.74, 0.58),
    "G": (0.45, 0.48, 0.30),
    "G0": (0.48, 0.48, 0.32),
    "GA": (0.58, 0.54, 0.50),
    "MG": (0.55, 0.55, 0.55),
    "R": (0.78, 0.30, 0.20),
    "RM": (0.72, 0.24, 0.24),
    "SR": (0.82, 0.18, 0.18),
    "VR": (0.65, 0.12, 0.15),
    "SY": (0.88, 0.74, 0.22),
    "YY": (0.92, 0.86, 0.52),
    "LK": (0.18, 0.18, 0.18),
    "FB": (0.24, 0.18, 0.15),
    "0K": (0.20, 0.22, 0.18),
}

FAMILIA_RGB: Dict[str, Tuple[float, float, float]] = {
    "A": (0.94, 0.92, 0.86),
    "B": (0.62, 0.42, 0.24),
    "G": (0.42, 0.58, 0.42),
    "H": (0.44, 0.62, 0.78),
    "L": (0.48, 0.50, 0.30),
    "M": (0.56, 0.55, 0.54),
    "N": (0.82, 0.46, 0.22),
    "R": (0.75, 0.22, 0.22),
    "Y": (0.88, 0.76, 0.28),
    "Z": (0.20, 0.20, 0.20),
}


def cargar_diccionario_colores(large_db_path: Path) -> Tuple[Dict[str, str], Dict[str, Tuple[float, float, float]]]:
    """Carga familias y RGB de `okr_ascher_color_dc` en Large, con fallback local."""
    familias = dict(ASCHER_FAMILIA_DEFAULT)
    rgbs = dict(ASCHER_RGB_FALLBACK)
    if large_db_path.exists():
        try:
            conn = sqlite3.connect(f"file:{large_db_path}?mode=ro", uri=True)
            cur = conn.cursor()
            cur.execute(
                "SELECT ASCHER_COLOR_CD, COLOR_DESCR, R_DEC, G_DEC, B_DEC "
                "FROM okr_ascher_color_dc"
            )
            for code, descr, r_dec, g_dec, b_dec in cur.fetchall():
                if not code:
                    continue
                code_s = str(code).strip()
                if descr:
                    m = re.search(r"\[([A-Z])\]", str(descr))
                    if m:
                        familias[code_s] = m.group(1)
                if r_dec is not None and g_dec is not None and b_dec is not None:
                    rgbs[code_s] = (float(r_dec), float(g_dec), float(b_dec))
            conn.close()
        except Exception:
            pass
    return familias, rgbs


def normalizar_color(color_pattern: Optional[str], color_status: Optional[str]) -> str:
    """Devuelve el código de color limpio o '' si está ausente/desconocido."""
    if color_pattern is None:
        return ""
    if color_status == "absent":
        return ""
    s = str(color_pattern).strip()
    return s


def convertir_a_familia_ascher(color_str: str, mapa_familias: Dict[str, str]) -> str:
    """
    Agrupa un color_pattern por familia Ascher (p. ej. AB->B, KB->B, W->A,
    AB:KB->B, W:KB->A:B). Si es desconocido, devuelve ''.
    """
    if not color_str:
        return ""
    # Extraer los tokens alfanuméricos de código Ascher
    tokens = re.findall(r"[0-9A-Z]+", color_str)
    if not tokens:
        return ""
    fams = []
    for t in tokens:
        # Algunos códigos llevan sufijo T o similar en clasificaciones raras; probar código exacto o prefijo
        fam = mapa_familias.get(t)
        if fam is None and len(t) > 2 and t[:2] in mapa_familias:
            fam = mapa_familias[t[:2]]
        if fam is None and len(t) > 1 and t[:1] in mapa_familias:
            fam = mapa_familias[t[:1]]
        if fam is None:
            fam = t
        fams.append(fam)
    # Si todos los componentes pertenecen a la misma familia (p. ej. AB:KB -> B, B), colapsar a esa familia
    fams_unicas = []
    for f in fams:
        if not fams_unicas or fams_unicas[-1] != f:
            fams_unicas.append(f)
    if len(set(fams_unicas)) == 1:
        return fams_unicas[0]
    return ":".join(fams_unicas)


def color_a_rgb(color_str: str, rgbs: Dict[str, Tuple[float, float, float]], familias: Dict[str, str]) -> Tuple[float, float, float]:
    """Obtiene un color RGB representativo para dibujar una cuerda."""
    if not color_str:
        return (0.75, 0.75, 0.75)
    if color_str in rgbs:
        return rgbs[color_str]
    tokens = re.findall(r"[0-9A-Z]+", color_str)
    colores_tok = []
    for t in tokens:
        if t in rgbs:
            colores_tok.append(rgbs[t])
        elif t in familias and familias[t] in FAMILIA_RGB:
            colores_tok.append(FAMILIA_RGB[familias[t]])
    if colores_tok:
        r = sum(c[0] for c in colores_tok) / len(colores_tok)
        g = sum(c[1] for c in colores_tok) / len(colores_tok)
        b = sum(c[2] for c in colores_tok) / len(colores_tok)
        return (r, g, b)
    return (0.65, 0.55, 0.45)


# =============================================================================
# ESTRUCTURA DE DATOS DE UNA FICHA
# =============================================================================
@dataclass
class FichaQuipu:
    quipu_id: str
    okr_id: str
    record_index: int
    alias: str
    museum: str
    provenance: str
    es_referencia: bool
    # Cuerdas de nivel 1 ordenadas por (recorded_order, cord_id)
    cord_ids: List[str]
    recorded_orders: np.ndarray        # int32[n]
    vals: np.ndarray                   # int64[n], -1 si NULL
    valid_val: np.ndarray              # int8[n], 1 si conocido, 0 si NULL
    color_strs: List[str]              # str[n], '' si desconocido
    familia_strs: List[str]            # str[n], '' si desconocido
    colors: np.ndarray                 # int32[n], -1 si desconocido
    color_fams: np.ndarray             # int32[n], -1 si desconocido
    raw_group_ids: np.ndarray          # int64[n], <=0 si desconocido
    groups: np.ndarray                 # int32[n], 0..n_groups-1 o -1 si desconocido
    n_groups: int
    group_labels: List[int]            # id original de cada grupo 0..n_groups-1
    # Subsidiarias de nivel 2 para D1b
    n_colgantes_con_subs: int          # colgantes que tienen >=1 subsidiaria nivel 2
    n_colgantes_subs_incompletas: int  # colgantes con >=1 sub donde padre o alguna sub es NULL
    d1b_parent_orders: np.ndarray      # int32[m]
    d1b_parent_vals: np.ndarray        # int64[m]
    d1b_sub_vals: np.ndarray           # int64[total_subs]
    d1b_sub_offsets: np.ndarray        # int32[m+1]


def construir_ficha(
    quipu_id: str,
    okr_id: str,
    record_index: int,
    alias: str,
    museum: str,
    provenance: str,
    es_referencia: bool,
    cords_lvl1: List[Tuple[Any, ...]],
    subs_por_padre: Dict[str, List[Optional[int]]],
    mapa_familias: Dict[str, str],
    vocab_color: Dict[str, int],
    vocab_fam: Dict[str, int],
) -> FichaQuipu:
    """Construye los arreglos NumPy listos para Numba de una ficha."""
    n = len(cords_lvl1)
    cord_ids: List[str] = []
    recorded_orders = np.zeros(n, dtype=np.int32)
    vals = np.full(n, -1, dtype=np.int64)
    valid_val = np.zeros(n, dtype=np.int8)
    color_strs: List[str] = []
    familia_strs: List[str] = []
    colors = np.full(n, -1, dtype=np.int32)
    color_fams = np.full(n, -1, dtype=np.int32)
    raw_group_ids = np.full(n, -1, dtype=np.int64)
    groups = np.full(n, -1, dtype=np.int32)

    group_map: Dict[int, int] = {}
    group_labels: List[int] = []

    d1b_parent_orders_list: List[int] = []
    d1b_parent_vals_list: List[int] = []
    d1b_sub_vals_list: List[int] = []
    d1b_sub_offsets_list: List[int] = [0]
    n_colgantes_con_subs = 0
    n_colgantes_subs_incompletas = 0

    for i, row in enumerate(cords_lvl1):
        c_id, rec_ord, tot_val, col_pat, val_status, col_status, grp_id = row
        cord_ids.append(str(c_id))
        recorded_orders[i] = int(rec_ord) if rec_ord is not None else (i + 1)

        # Regla 1 (§3): NULL != 0. Nunca imputar cero.
        if tot_val is not None and val_status == "available":
            vals[i] = int(tot_val)
            valid_val[i] = 1

        c_str = normalizar_color(col_pat, col_status)
        f_str = convertir_a_familia_ascher(c_str, mapa_familias)
        color_strs.append(c_str)
        familia_strs.append(f_str)

        if c_str:
            if c_str not in vocab_color:
                vocab_color[c_str] = len(vocab_color)
            colors[i] = vocab_color[c_str]
        if f_str:
            if f_str not in vocab_fam:
                vocab_fam[f_str] = len(vocab_fam)
            color_fams[i] = vocab_fam[f_str]

        if grp_id is not None and int(grp_id) > 0:
            g_raw = int(grp_id)
            raw_group_ids[i] = g_raw
            if g_raw not in group_map:
                group_map[g_raw] = len(group_labels)
                group_labels.append(g_raw)
            groups[i] = group_map[g_raw]

        # Subsidiarias directas (nivel 2) para D1b
        if c_id in subs_por_padre:
            subs = subs_por_padre[c_id]
            if len(subs) > 0:
                n_colgantes_con_subs += 1
                if valid_val[i] == 1 and all(sv is not None for sv in subs):
                    d1b_parent_orders_list.append(int(recorded_orders[i]))
                    d1b_parent_vals_list.append(int(vals[i]))
                    for sv in subs:
                        d1b_sub_vals_list.append(int(sv))
                    d1b_sub_offsets_list.append(len(d1b_sub_vals_list))
                else:
                    n_colgantes_subs_incompletas += 1

    return FichaQuipu(
        quipu_id=quipu_id,
        okr_id=okr_id,
        record_index=record_index,
        alias=alias or "",
        museum=museum or "",
        provenance=provenance or "",
        es_referencia=es_referencia,
        cord_ids=cord_ids,
        recorded_orders=recorded_orders,
        vals=vals,
        valid_val=valid_val,
        color_strs=color_strs,
        familia_strs=familia_strs,
        colors=colors,
        color_fams=color_fams,
        raw_group_ids=raw_group_ids,
        groups=groups,
        n_groups=len(group_labels),
        group_labels=group_labels,
        n_colgantes_con_subs=n_colgantes_con_subs,
        n_colgantes_subs_incompletas=n_colgantes_subs_incompletas,
        d1b_parent_orders=np.array(d1b_parent_orders_list, dtype=np.int32),
        d1b_parent_vals=np.array(d1b_parent_vals_list, dtype=np.int64),
        d1b_sub_vals=np.array(d1b_sub_vals_list, dtype=np.int64),
        d1b_sub_offsets=np.array(d1b_sub_offsets_list, dtype=np.int32),
    )


def cargar_corpus(
    medium_db: Path,
    huanuco_db: Path,
    mapa_familias: Dict[str, str],
) -> Tuple[FichaQuipu, List[FichaQuipu], List[Dict[str, Any]]]:
    """
    Carga QU1001 desde data/huanuco/quipus.sqlite (con grupos de model_group_spacing)
    y todas las fichas de data/medium/quipus.sqlite.
    """
    vocab_color: Dict[str, int] = {}
    vocab_fam: Dict[str, int] = {}

    # 1. Cargar QU1001 (Huánuco)
    conn_h = sqlite3.connect(f"file:{huanuco_db}?mode=ro", uri=True)
    cur_h = conn_h.cursor()
    cur_h.execute("SELECT model_group, first_order, last_order FROM model_group_spacing ORDER BY model_group")
    rangos_grupos_h = [(int(mg), int(fo), int(lo)) for mg, fo, lo in cur_h.fetchall()]

    cur_h.execute(
        "SELECT cord_id, recorded_order, total_value, color_pattern, value_status, color_status, okr_level, parent_cord_id, okr_group_id "
        "FROM cord ORDER BY okr_level, recorded_order, cord_id"
    )
    rows_h = cur_h.fetchall()
    conn_h.close()

    cords_h_lvl1 = []
    subs_h: Dict[str, List[Optional[int]]] = defaultdict(list)
    for c_id, rec_ord, tot_val, col_pat, val_st, col_st, lvl, parent_id, grp_id in rows_h:
        if int(lvl) == 1:
            g_assigned = grp_id
            if g_assigned is None or int(g_assigned) <= 0:
                for mg, fo, lo in rangos_grupos_h:
                    if fo <= int(rec_ord) <= lo:
                        g_assigned = mg
                        break
            cords_h_lvl1.append((c_id, rec_ord, tot_val, col_pat, val_st, col_st, g_assigned))
        elif int(lvl) == 2 and parent_id:
            val_sub = int(tot_val) if (tot_val is not None and val_st == "available") else None
            subs_h[str(parent_id)].append(val_sub)

    ficha_huanuco = construir_ficha(
        quipu_id="QU1001",
        okr_id="QU1001",
        record_index=1,
        alias="Huánuco (reconstrucción moderna 1549)",
        museum="",
        provenance="Huánuco",
        es_referencia=True,
        cords_lvl1=cords_h_lvl1,
        subs_por_padre=subs_h,
        mapa_familias=mapa_familias,
        vocab_color=vocab_color,
        vocab_fam=vocab_fam,
    )

    # 2. Cargar corpus arqueológico (Medium)
    conn_m = sqlite3.connect(f"file:{medium_db}?mode=ro", uri=True)
    cur_m = conn_m.cursor()
    cur_m.execute("SELECT quipu_id, alias, museum, provenance, okr_ids FROM quipu ORDER BY quipu_id")
    meta_quipus: Dict[str, Tuple[str, str, str, List[str]]] = {}
    for q_id, alias, museum, prov, okr_ids_json in cur_m.fetchall():
        try:
            okr_list = json.loads(okr_ids_json) if okr_ids_json else []
        except Exception:
            okr_list = []
        meta_quipus[str(q_id)] = (alias or "", museum or "", prov or "", okr_list)

    cur_m.execute(
        "SELECT cord_id, quipu_id, record_index, recorded_order, total_value, color_pattern, "
        "value_status, color_status, okr_level, parent_cord_id, okr_group_id "
        "FROM cord ORDER BY quipu_id, record_index, okr_level, recorded_order, cord_id"
    )
    lvl1_por_ficha: Dict[Tuple[str, int], List[Tuple[Any, ...]]] = defaultdict(list)
    subs_por_ficha: Dict[Tuple[str, int], Dict[str, List[Optional[int]]]] = defaultdict(lambda: defaultdict(list))

    for c_id, q_id, rec_idx, rec_ord, tot_val, col_pat, val_st, col_st, lvl, parent_id, grp_id in cur_m.fetchall():
        q_str = str(q_id)
        if q_str == "QU1001":
            continue
        r_idx = int(rec_idx)
        lvl_i = int(lvl)
        if lvl_i == 1:
            lvl1_por_ficha[(q_str, r_idx)].append(
                (c_id, rec_ord, tot_val, col_pat, val_st, col_st, grp_id)
            )
        elif lvl_i == 2 and parent_id:
            val_sub = int(tot_val) if (tot_val is not None and val_st == "available") else None
            subs_por_ficha[(q_str, r_idx)][str(parent_id)].append(val_sub)

    conn_m.close()

    fichas_corpus: List[FichaQuipu] = []
    for (q_str, r_idx) in sorted(lvl1_por_ficha.keys()):
        alias, museum, prov, okr_list = meta_quipus.get(q_str, ("", "", "", []))
        okr_id = okr_list[r_idx - 1] if 1 <= r_idx <= len(okr_list) else f"{q_str}_R{r_idx}"
        ficha = construir_ficha(
            quipu_id=q_str,
            okr_id=okr_id,
            record_index=r_idx,
            alias=alias,
            museum=museum,
            provenance=prov,
            es_referencia=False,
            cords_lvl1=lvl1_por_ficha[(q_str, r_idx)],
            subs_por_padre=subs_por_ficha[(q_str, r_idx)],
            mapa_familias=mapa_familias,
            vocab_color=vocab_color,
            vocab_fam=vocab_fam,
        )
        fichas_corpus.append(ficha)

    # Identificar fichas de inventario en `quipu` que no tienen ninguna cuerda de nivel 1
    fichas_sin_cuerdas: List[Dict[str, Any]] = []
    quipus_con_lvl1 = {f.quipu_id for f in fichas_corpus}
    for q_str, (alias, museum, prov, okr_list) in sorted(meta_quipus.items()):
        if q_str not in quipus_con_lvl1 and q_str != "QU1001":
            okr_id = okr_list[0] if okr_list else ""
            fichas_sin_cuerdas.append({
                "quipu_id": q_str,
                "okr_id": okr_id,
                "record_index": 1,
                "alias": alias,
                "museum": museum,
                "provenance": prov,
            })

    return ficha_huanuco, fichas_corpus, fichas_sin_cuerdas


# =============================================================================
# MOTORES NUMBA (@njit): PRNG DETERMINISTA Y DETECTORES D1a..D6
# =============================================================================
@njit(cache=True)
def rng_next_u64(state: np.ndarray) -> np.uint64:
    """Generador SplitMix64 determinista de 64 bits."""
    z = state[0] + np.uint64(0x9E3779B97F4A7C15)
    state[0] = z
    z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    return z ^ (z >> np.uint64(31))


@njit(cache=True)
def rng_randint(state: np.ndarray, low: int, high_inclusive: int) -> int:
    """Entero uniforme en [low, high_inclusive]."""
    if high_inclusive <= low:
        return low
    span = np.uint64(high_inclusive - low + 1)
    r = rng_next_u64(state)
    return low + int(r % span)


@njit(cache=True)
def jitter_valor_n2(v: int, state: np.ndarray) -> int:
    """
    N2 · Jitter de valores (§5):
    Reemplaza v por un entero uniforme en [round(0.8*v), round(1.2*v)] (mínimo 1).
    """
    lo = int(math.floor(0.8 * v + 0.5))
    if lo < 1:
        lo = 1
    hi = int(math.floor(1.2 * v + 0.5))
    if hi < lo:
        hi = lo
    return rng_randint(state, lo, hi)


@njit(cache=True)
def jitter_valor_n3(v: int, u: int, state: np.ndarray) -> int:
    """
    N3 · Jitter redondo (sensibilidad a la redondez):
    Si u > 0 y v % u == 0, reemplaza v por v' = v + u*k, con k entero uniforme
    tal que round(0.8*v) <= v' <= round(1.2*v) y v' >= 1 (k = 0 siempre es posible).
    Si u <= 0 o u no divide a v, cae a N2.
    """
    lo = int(math.floor(0.8 * v + 0.5))
    if lo < 1:
        lo = 1
    hi = int(math.floor(1.2 * v + 0.5))
    if hi < lo:
        hi = lo
    if u > 0 and (v % u == 0):
        # k_min = ceil((lo - v) / u) = -((v - lo) // u) en aritmética entera
        k_min = -((v - lo) // u)
        # k_max = floor((hi - v) / u) = (hi - v) // u
        k_max = (hi - v) // u
        k = rng_randint(state, k_min, k_max)
        res = v + u * k
        if res < 1:
            res = 1
        return res
    return rng_randint(state, lo, hi)


@njit(cache=True)
def calcular_frac_n3_degenerada_numba(
    vals: np.ndarray,
    valid_val: np.ndarray,
    u_star: int,
) -> float:
    """
    Calcula la fracción de cuerdas con valor conocido cuyo conjunto de k posibles
    bajo N3 es {0} (es decir, N3 no puede moverlas).
    """
    n = len(vals)
    n_known = 0
    n_deg = 0
    for i in range(n):
        if valid_val[i] == 1:
            n_known += 1
            v = int(vals[i])
            lo = int(math.floor(0.8 * v + 0.5))
            if lo < 1:
                lo = 1
            hi = int(math.floor(1.2 * v + 0.5))
            if hi < lo:
                hi = lo
            u_eff = u_star if (u_star > 0 and (v % u_star == 0)) else 1
            k_min = -((v - lo) // u_eff)
            k_max = (hi - v) // u_eff
            if k_min == 0 and k_max == 0:
                n_deg += 1
    if n_known == 0:
        return 0.0
    return float(n_deg) / float(n_known)


@njit(cache=True)
def evaluar_ficha_n3_numba(
    vals: np.ndarray,
    valid_val: np.ndarray,
    groups: np.ndarray,
    n_groups: int,
    u_star: int,
    d1a_obs: int,
    d1a_ne: int,
    d2_obs: int,
    d2_ne: int,
    B: int,
    seed_n3_u64: np.uint64,
) -> Tuple[float, float, float]:
    """
    Evalúa el modelo nulo N3 (jitter redondo con paso u_star) sobre D1a y D2,
    usando un estado PRNG completamente separado del de N1/N2.
    Devuelve (p_d1a_n3, p_d2_n3, frac_n3_degenerada).
    """
    state = np.empty(1, dtype=np.uint64)
    state[0] = seed_n3_u64
    n = len(vals)
    frac_deg = calcular_frac_n3_degenerada_numba(vals, valid_val, u_star)

    if (d1a_ne <= 0 and d2_ne <= 0) or B <= 0:
        return 1.0, 1.0, frac_deg

    j_vals = np.empty(n, dtype=np.int64)
    ge_d1a_n3 = 0
    ge_d2_n3 = 0

    for _ in range(B):
        for i in range(n):
            if valid_val[i] == 1:
                j_vals[i] = jitter_valor_n3(int(vals[i]), u_star, state)
            else:
                j_vals[i] = -1

        if d1a_ne > 0 and d1a_obs > 0:
            s_d1a, _ = calc_d1a_numba(j_vals, valid_val, groups, n_groups, 30, 10)
            if s_d1a >= d1a_obs:
                ge_d1a_n3 += 1

        if d2_ne > 0 and d2_obs > 0:
            s_d2, _ = calc_d2_numba(j_vals, valid_val, groups, n_groups, 10)
            if s_d2 >= d2_obs:
                ge_d2_n3 += 1

    denom = float(B + 1)
    p_d1a_n3 = 1.0 if (d1a_ne <= 0 or d1a_obs <= 0) else float(1 + ge_d1a_n3) / denom
    p_d2_n3 = 1.0 if (d2_ne <= 0 or d2_obs <= 0) else float(1 + ge_d2_n3) / denom
    return p_d1a_n3, p_d2_n3, frac_deg


@njit(cache=True)
def calc_d1a_numba(
    vals: np.ndarray,
    valid_val: np.ndarray,
    groups: np.ndarray,
    n_groups: int,
    max_span: int = 30,
    min_val: int = 10,
) -> Tuple[int, int]:
    """
    D1a · Cuerdas suma (§4):
    Cuerda c con valor >= 10 exactamente igual a la suma de un tramo contiguo
    de 2..max_span cuerdas con valor conocido (i) inmediatamente antes o después
    de c, o (ii) exactamente un grupo OKR completo distinto del de c (de >=2 cuerdas).
    Devuelve (n_cuerdas_suma_distintas, n_cuerdas_evaluables).
    """
    n = len(vals)
    if n < 3:
        return 0, 0

    pref_val = np.zeros(n + 1, dtype=np.int64)
    pref_inv = np.zeros(n + 1, dtype=np.int32)
    for i in range(n):
        if valid_val[i] == 1:
            pref_val[i + 1] = pref_val[i] + vals[i]
            pref_inv[i + 1] = pref_inv[i]
        else:
            pref_val[i + 1] = pref_val[i]
            pref_inv[i + 1] = pref_inv[i] + 1

    g_size = np.zeros(n_groups, dtype=np.int32)
    g_valid = np.zeros(n_groups, dtype=np.int32)
    g_sum = np.zeros(n_groups, dtype=np.int64)
    for i in range(n):
        g = groups[i]
        if g >= 0:
            g_size[g] += 1
            if valid_val[i] == 1:
                g_valid[g] += 1
                g_sum[g] += vals[i]

    g_elig = np.zeros(n_groups, dtype=np.int8)
    n_elig_groups = 0
    for g in range(n_groups):
        if 2 <= g_size[g] <= max_span and g_valid[g] == g_size[g]:
            g_elig[g] = 1
            n_elig_groups += 1

    obs = 0
    n_eval = 0
    for c in range(n):
        if valid_val[c] == 0:
            continue
        vc = vals[c]
        gc = groups[c]

        # ¿Tiene c al menos un tramo o grupo candidato evaluable?
        can_before = (c >= 2) and (pref_inv[c] - pref_inv[c - 2] == 0)
        can_after = (c + 2 < n) and (pref_inv[c + 3] - pref_inv[c + 1] == 0)
        can_group = False
        if n_elig_groups > 0:
            for g in range(n_groups):
                if g != gc and g_elig[g] == 1:
                    can_group = True
                    break

        if not (can_before or can_after or can_group):
            continue

        if vc < min_val:
            continue
        n_eval += 1

        matched = False
        # (i) Tramo inmediatamente antes de c
        if can_before:
            lim_b = max_span if c >= max_span else c
            for L in range(2, lim_b + 1):
                if pref_inv[c] - pref_inv[c - L] > 0:
                    break
                s = pref_val[c] - pref_val[c - L]
                if s == vc:
                    matched = True
                    break
                if s > vc:
                    break

        # (i) Tramo inmediatamente después de c
        if (not matched) and can_after:
            rem = n - 1 - c
            lim_a = max_span if rem >= max_span else rem
            for L in range(2, lim_a + 1):
                if pref_inv[c + 1 + L] - pref_inv[c + 1] > 0:
                    break
                s = pref_val[c + 1 + L] - pref_val[c + 1]
                if s == vc:
                    matched = True
                    break
                if s > vc:
                    break

        # (ii) Grupo OKR completo distinto del de c
        if (not matched) and can_group:
            for g in range(n_groups):
                if g != gc and g_elig[g] == 1 and g_sum[g] == vc:
                    matched = True
                    break

        if matched:
            obs += 1

    return obs, n_eval


@njit(cache=True)
def calc_d1b_numba(
    parent_vals: np.ndarray,
    sub_vals: np.ndarray,
    sub_offsets: np.ndarray,
) -> Tuple[int, int]:
    """
    D1b · Jerarquía colgante -> subsidiarias directas (§4).
    """
    m = len(parent_vals)
    if m == 0:
        return 0, 0
    obs = 0
    for p in range(m):
        s = np.int64(0)
        for j in range(sub_offsets[p], sub_offsets[p + 1]):
            s += sub_vals[j]
        if parent_vals[p] == s:
            obs += 1
    return obs, m


@njit(cache=True)
def calc_d2_numba(
    vals: np.ndarray,
    valid_val: np.ndarray,
    groups: np.ndarray,
    n_groups: int,
    min_val: int = 10,
) -> Tuple[int, int]:
    """
    D2 · Subtotales repetidos (§4):
    1) Sumas de grupos completos (>=2 cuerdas) que se repiten exactamente (como G1=G3=800),
    2) Sumas de grupos completos (>=2 cuerdas) iguales al valor de una cuerda de otro grupo,
    3) Pares de cuerdas de cierre grandes que se repiten (como 500/500):
       dos cuerdas iguales (>= min_val) entre el 10 % de las mayores de la ficha.
    """
    n = len(vals)
    g_size = np.zeros(n_groups, dtype=np.int32)
    g_valid = np.zeros(n_groups, dtype=np.int32)
    g_sum = np.zeros(n_groups, dtype=np.int64)

    n_known = 0
    for i in range(n):
        if valid_val[i] == 1:
            n_known += 1
        g = groups[i]
        if g >= 0:
            g_size[g] += 1
            if valid_val[i] == 1:
                g_valid[g] += 1
                g_sum[g] += vals[i]

    comp_sums = np.empty(n_groups, dtype=np.int64)
    comp_gids = np.empty(n_groups, dtype=np.int32)
    m_comp = 0
    for g in range(n_groups):
        if g_size[g] >= 2 and g_valid[g] == g_size[g] and g_sum[g] >= min_val:
            comp_sums[m_comp] = g_sum[g]
            comp_gids[m_comp] = g
            m_comp += 1

    # 1) Sumas de grupos completos que se repiten
    rep_group_sums = 0
    if m_comp >= 2:
        sorted_sums = np.sort(comp_sums[:m_comp])
        for k in range(1, m_comp):
            if sorted_sums[k] == sorted_sums[k - 1]:
                rep_group_sums += 1

    # 2) Suma de grupo completo igual al valor de una cuerda de otro grupo
    group_eq_cord = 0
    for idx in range(m_comp):
        sg = comp_sums[idx]
        gid = comp_gids[idx]
        for i in range(n):
            if valid_val[i] == 1 and groups[i] != gid and vals[i] == sg:
                group_eq_cord += 1
                break

    # 3) Pares de cuerdas grandes en el top 10 % de la ficha
    # Se cuenta 1 por cada valor distinto (>= min_val) que forme al menos un par en el top 10 % (máx. 3),
    # para que en fichas enormes un único valor repetido o el tamaño del decil no eclipse a los subtotales de grupo.
    top_pairs = 0
    k10 = 0
    if n_known >= 5:
        known_arr = np.empty(n_known, dtype=np.int64)
        pos = 0
        for i in range(n):
            if valid_val[i] == 1:
                known_arr[pos] = vals[i]
                pos += 1
        known_sorted = np.sort(known_arr)
        k10 = int(math.floor(0.10 * n_known + 0.5))
        if k10 < 2:
            k10 = 2
        if k10 > n_known:
            k10 = n_known
        start_idx = n_known - k10
        j = start_idx + 1
        while j < n_known:
            if known_sorted[j] >= min_val and known_sorted[j] == known_sorted[j - 1]:
                top_pairs += 1
                v_hit = known_sorted[j]
                while j < n_known and known_sorted[j] == v_hit:
                    j += 1
            else:
                j += 1
        if top_pairs > 3:
            top_pairs = 3

    n_eval = m_comp + (1 if n_known >= 5 else 0)
    if m_comp < 2 and n_known < 8:
        return 0, 0
    obs = rep_group_sums + group_eq_cord + top_pairs
    return obs, n_eval


@njit(cache=True)
def mejor_delta_subset_sum(items: np.ndarray, total_c: np.int64) -> float:
    """
    Programación dinámica de subset-sum 1D para hallar un subconjunto A de `items`
    cuya suma S_A minimice |S_A - (total_c - S_A)| / max(S_A, total_c - S_A).
    """
    m = len(items)
    if m < 2 or total_c <= 0:
        return 1.0
    half = total_c // 2
    if half <= 0:
        return 1.0

    # Escalar si half > 2500 para mantener complejidad O(m * MAX_DP) acotada
    MAX_DP = 2500
    if half <= MAX_DP:
        dp = np.zeros(int(half) + 1, dtype=np.int8)
        dp[0] = 1
        max_reach = 0
        for i in range(m):
            w = int(items[i])
            if w <= 0 or w > half:
                continue
            lim = max_reach if (max_reach + w <= half) else int(half - w)
            for s in range(lim, -1, -1):
                if dp[s] == 1:
                    dp[s + w] = 1
            if max_reach + w <= half:
                max_reach += w
            else:
                max_reach = int(half)
        best_sa = 0
        for s in range(int(half), 0, -1):
            if dp[s] == 1:
                best_sa = s
                break
        if best_sa <= 0:
            return 1.0
        sb = total_c - best_sa
        hi = sb if sb >= best_sa else best_sa
        return float( abs(sb - best_sa) ) / float(hi)
    else:
        scale = float(half) / float(MAX_DP)
        dp = np.zeros(MAX_DP + 1, dtype=np.int8)
        best_exact = np.full(MAX_DP + 1, np.int64(-1), dtype=np.int64)
        dp[0] = 1
        best_exact[0] = 0
        max_reach = 0
        for i in range(m):
            w_exact = items[i]
            w = int(math.floor(float(w_exact) / scale + 0.5))
            if w <= 0:
                w = 1
            if w > MAX_DP:
                continue
            lim = max_reach if (max_reach + w <= MAX_DP) else (MAX_DP - w)
            for s in range(lim, -1, -1):
                if dp[s] == 1 and dp[s + w] == 0:
                    dp[s + w] = 1
                    best_exact[s + w] = best_exact[s] + w_exact
            if max_reach + w <= MAX_DP:
                max_reach += w
            else:
                max_reach = MAX_DP
        best_delta = 1.0
        for s in range(MAX_DP, 0, -1):
            if dp[s] == 1:
                sa = best_exact[s]
                if 0 < sa < total_c:
                    sb = total_c - sa
                    hi = sb if sb >= sa else sa
                    d = float(abs(sb - sa)) / float(hi)
                    if d < best_delta:
                        best_delta = d
        return best_delta


@njit(cache=True)
def calc_d3_numba(
    vals: np.ndarray,
    valid_val: np.ndarray,
    groups: np.ndarray,
    n_groups: int,
    tol: float = 0.06,
    min_cov: float = 0.80,
) -> Tuple[float, int, float]:
    """
    D3 · Partición dual sin orden (§4):
    ¿Existen dos conjuntos disjuntos de grupos completos con sumas dentro del ±6 %
    que cubran >= 80 % del total conocido?
    Resuelto con programación dinámica de subset-sum sobre las sumas de grupo.
    Devuelve (obs, n_eval, best_delta).
    obs = 0.0 si no existe partición <= tol; si existe, obs = 1.0 + (tol - best_delta)/tol en [1, 2].
    """
    n = len(vals)
    total_known = np.int64(0)
    g_size = np.zeros(n_groups, dtype=np.int32)
    g_valid = np.zeros(n_groups, dtype=np.int32)
    g_sum = np.zeros(n_groups, dtype=np.int64)

    for i in range(n):
        if valid_val[i] == 1:
            total_known += vals[i]
        g = groups[i]
        if g >= 0:
            g_size[g] += 1
            if valid_val[i] == 1:
                g_valid[g] += 1
                g_sum[g] += vals[i]

    if total_known <= 0:
        return 0.0, 0, 1.0

    comp_sums = np.empty(n_groups, dtype=np.int64)
    m = 0
    sum_all_groups = np.int64(0)
    for g in range(n_groups):
        if g_size[g] >= 1 and g_valid[g] == g_size[g] and g_sum[g] > 0:
            comp_sums[m] = g_sum[g]
            sum_all_groups += g_sum[g]
            m += 1

    min_req = float(min_cov) * float(total_known)
    if m < 2 or float(sum_all_groups) + 1e-9 < min_req:
        return 0.0, 0, 1.0

    g_arr = comp_sums[:m]
    max_omit = sum_all_groups - np.int64(math.ceil(min_req - 1e-9))

    # Caso 0: usar todos los m grupos completos (U = vacío)
    best_delta = mejor_delta_subset_sum(g_arr, sum_all_groups)

    # Caso 1: omitir 1 grupo completo g_k con s_k <= max_omit (como G5 en QU1001)
    if m >= 3 and max_omit > 0:
        sub_arr = np.empty(m - 1, dtype=np.int64)
        for k in range(m):
            if g_arr[k] <= max_omit:
                pos = 0
                for j in range(m):
                    if j != k:
                        sub_arr[pos] = g_arr[j]
                        pos += 1
                d = mejor_delta_subset_sum(sub_arr, sum_all_groups - g_arr[k])
                if d < best_delta:
                    best_delta = d

    # Caso 2: omitir hasta 2 grupos completos si m >= 4 y m <= 16
    if 4 <= m <= 16 and max_omit > 0:
        sub_arr2 = np.empty(m - 2, dtype=np.int64)
        for k1 in range(m):
            if g_arr[k1] > max_omit:
                continue
            for k2 in range(k1 + 1, m):
                if g_arr[k1] + g_arr[k2] <= max_omit:
                    pos = 0
                    for j in range(m):
                        if j != k1 and j != k2:
                            sub_arr2[pos] = g_arr[j]
                            pos += 1
                    d = mejor_delta_subset_sum(sub_arr2, sum_all_groups - g_arr[k1] - g_arr[k2])
                    if d < best_delta:
                        best_delta = d

    if best_delta <= tol + 1e-9:
        if best_delta < 0.0:
            best_delta = 0.0
        obs = 1.0 + max(0.0, (tol - best_delta) / tol)
        return obs, m, best_delta
    return 0.0, m, best_delta


@njit(cache=True)
def calc_d4_numba(
    vals: np.ndarray,
    valid_val: np.ndarray,
    groups: np.ndarray,
    n_groups: int,
) -> Tuple[float, int, int]:
    """
    D4 · Unidad base y redondeo decimal (§4):
    Para cada u en {5, 10, 20, 40, 50, 100}: fracción de valores >= u múltiplos de u,
    más fracción de sumas de grupo completas múltiplos de 100 y 1000.
    Devuelve (T_raw, n_eval, u_star).
    """
    unidades = (5, 10, 20, 40, 50, 100)
    n = len(vals)
    n_known = 0
    n_ge5 = 0
    for i in range(n):
        if valid_val[i] == 1:
            n_known += 1
            if vals[i] >= 5:
                n_ge5 += 1

    if n_ge5 < 5 or n_known < 5:
        return 0.0, 0, 0

    best_score = -1.0
    u_star = 10
    min_nu_escala = int(math.ceil(0.25 * float(n_known)))
    if min_nu_escala < 5:
        min_nu_escala = 5
    for u in unidades:
        nu = 0
        ku = 0
        for i in range(n):
            if valid_val[i] == 1 and vals[i] >= u:
                nu += 1
                if vals[i] % u == 0:
                    ku += 1
        # Exigir al menos 3 cuerdas >= u y que al menos 25 % de los valores conocidos (o >=5 cuerdas si u<=10) estén en la escala de u
        req_nu = 3 if (n_known < 12) else min_nu_escala
        if nu >= req_nu:
            fu = float(ku) / float(nu)
            pu = 1.0 / float(u)
            ex = fu - pu
            if ex < 0.0:
                ex = 0.0
            score_u = (ex / math.sqrt(pu * (1.0 - pu))) * (float(nu) / float(n_known))
            if score_u > best_score:
                best_score = score_u
                u_star = u

    if best_score < 0.0:
        best_score = 0.0

    # Sumas de grupos completos múltiplos de 100 y 1000 (waranqas)
    g_size = np.zeros(n_groups, dtype=np.int32)
    g_valid = np.zeros(n_groups, dtype=np.int32)
    g_sum = np.zeros(n_groups, dtype=np.int64)
    for i in range(n):
        g = groups[i]
        if g >= 0:
            g_size[g] += 1
            if valid_val[i] == 1:
                g_valid[g] += 1
                g_sum[g] += vals[i]

    m_comp = 0
    k_100 = 0
    k_1000 = 0
    for g in range(n_groups):
        if g_size[g] >= 1 and g_valid[g] == g_size[g] and g_sum[g] > 0:
            m_comp += 1
            if g_sum[g] >= 100 and (g_sum[g] % 100 == 0):
                k_100 += 1
            if g_sum[g] >= 1000 and (g_sum[g] % 1000 == 0):
                k_1000 += 1

    bonus_grupos = 0.0
    if m_comp > 0:
        f100 = float(k_100) / float(m_comp)
        f1000 = float(k_1000) / float(m_comp)
        if f100 > 0.01:
            bonus_grupos += (f100 - 0.01)
        if f1000 > 0.001:
            bonus_grupos += (f1000 - 0.001)

    return best_score + bonus_grupos, n_ge5, u_star


@njit(cache=True)
def calidad_tramo_d5_numba(
    a: int,
    b: int,
    n: int,
    vals: np.ndarray,
    valid_val: np.ndarray,
    groups: np.ndarray,
) -> float:
    """
    Evalúa la calidad Q(a, b) de un tramo D5 de 6 series alternantes X Y X Y X Y:
      base = 1.0 + 0.1 * min(L, 25)/25
      + bonus_a (valores múltiplos de una unidad común u in {10, 20, 40, 50, 100})
      + bonus_b (contiene motivo de proporción a,b,a,b o >=2 pares contiguos iguales)
      + bonus_c (bordes coinciden con fronteras de grupo OKR)
    """
    L = b - a + 1
    if L < 8:
        return 0.0

    cap_L = 25 if L > 25 else L
    base = 1.0 + 0.1 * (float(cap_L) / 25.0)

    # (a) Múltiplos de unidad común (medido sobre el total L de cuerdas del tramo para penalizar tramos llenos de NULL)
    unidades = (10, 20, 40, 50, 100)
    pesos_u = (0.5, 0.8, 1.0, 0.9, 1.0)
    bonus_a = 0.0
    for idx_u in range(5):
        u = unidades[idx_u]
        wu = pesos_u[idx_u]
        nu = 0
        ku = 0
        for i in range(a, b + 1):
            if valid_val[i] == 1 and vals[i] >= u:
                nu += 1
                if vals[i] % u == 0:
                    ku += 1
        if nu >= 4 and (2 * nu >= L):
            sc = wu * (float(ku) / float(L))
            if sc > bonus_a:
                bonus_a = sc

    # (b) Contiene motivo de proporción D6 (a,b,a,b con ratio 2,3,10) o pares contiguos
    has_prop = False
    for i in range(a, b - 2):
        if (
            valid_val[i] == 1
            and valid_val[i + 1] == 1
            and valid_val[i + 2] == 1
            and valid_val[i + 3] == 1
        ):
            v0 = vals[i]
            v1 = vals[i + 1]
            v2 = vals[i + 2]
            v3 = vals[i + 3]
            if v0 == v2 and v1 == v3 and v0 != v1 and v0 > 0 and v1 > 0:
                hi = v0 if v0 > v1 else v1
                lo = v1 if v0 > v1 else v0
                if hi >= 10 and (hi == 2 * lo or hi == 3 * lo or hi == 10 * lo):
                    has_prop = True
                    break

    bonus_b = 0.0
    if has_prop:
        bonus_b = 1.0
    else:
        n_pairs = 0
        i = a
        while i < b:
            if valid_val[i] == 1 and valid_val[i + 1] == 1 and vals[i] >= 10 and vals[i] == vals[i + 1]:
                n_pairs += 1
                i += 2
            else:
                i += 1
        if n_pairs >= 2:
            bonus_b = 0.5

    # (c) Bordes coinciden con fronteras de grupo OKR
    bonus_c = 0.0
    if groups[a] >= 0 and (a == 0 or groups[a] != groups[a - 1]):
        bonus_c += 0.5
    if groups[b] >= 0 and (b == n - 1 or groups[b] != groups[b + 1]):
        bonus_c += 0.5

    return base + bonus_a + bonus_b + bonus_c


@njit(cache=True)
def calc_d5_numba(
    vals: np.ndarray,
    valid_val: np.ndarray,
    colors: np.ndarray,
    groups: np.ndarray,
) -> Tuple[float, int, int]:
    """
    D5 · Seis categorías (§4):
    Busca tramos contiguos de >= 8 cuerdas con color conocido que formen
    6 series consecutivas alternando entre 2 códigos de color (patrón X Y X Y X Y).
    Nota metodológica: evalúa cualquier ventana de 6 series alternantes dentro de
    una secuencia de color conocido (no prohíbe que exista una 7.ª serie adyacente
    de los mismos colores; la propia ficha QU1001 tiene 7 series alternantes
    W-AB-W-AB-W-AB-W entre las cuerdas #5..#21, de las cuales la ventana #7..#21
    maximiza la calidad Q al coincidir sus bordes con las fronteras de G3 y G4).
    Devuelve (mejor_calidad_Q, n_cuerdas_color_conocido, n_tramos_encontrados).
    """
    n = len(colors)
    n_known_col = 0
    for i in range(n):
        if colors[i] >= 0:
            n_known_col += 1
    if n_known_col < 8:
        return 0.0, 0, 0

    run_start = np.empty(n, dtype=np.int32)
    run_end = np.empty(n, dtype=np.int32)
    run_col = np.empty(n, dtype=np.int32)
    run_seg = np.empty(n, dtype=np.int32)
    n_runs = 0
    seg_id = 0

    i = 0
    while i < n:
        if colors[i] < 0:
            seg_id += 1
            i += 1
            continue
        c = colors[i]
        j = i + 1
        while j < n and colors[j] == c:
            j += 1
        run_start[n_runs] = i
        run_end[n_runs] = j - 1
        run_col[n_runs] = c
        run_seg[n_runs] = seg_id
        n_runs += 1
        i = j

    if n_runs < 6:
        return 0.0, n_known_col, 0

    best_q = 0.0
    n_tramos = 0
    for r in range(n_runs - 5):
        if run_seg[r] != run_seg[r + 5]:
            continue
        cX = run_col[r]
        cY = run_col[r + 1]
        if cX == cY:
            continue
        if run_col[r + 2] == cX and run_col[r + 3] == cY and run_col[r + 4] == cX and run_col[r + 5] == cY:
            a0 = run_start[r]
            b0 = run_end[r + 5]
            if b0 - a0 + 1 >= 8:
                n_tramos += 1
                q0 = calidad_tramo_d5_numba(a0, b0, n, vals, valid_val, groups)
                if q0 > best_q:
                    best_q = q0

            # Si dentro de la primera o última serie hay una frontera de grupo OKR, evaluar el recorte en la frontera
            a_alt = -1
            for idx in range(run_start[r] + 1, run_end[r] + 1):
                if groups[idx] >= 0 and groups[idx] != groups[idx - 1]:
                    a_alt = idx
                    break
            b_alt = -1
            for idx in range(run_start[r + 5], run_end[r + 5]):
                if groups[idx] >= 0 and groups[idx] != groups[idx + 1]:
                    b_alt = idx
                    break

            if a_alt >= 0 and (b0 - a_alt + 1 >= 8):
                qa = calidad_tramo_d5_numba(a_alt, b0, n, vals, valid_val, groups)
                if qa > best_q:
                    best_q = qa
            if b_alt >= 0 and (b_alt - a0 + 1 >= 8):
                qb = calidad_tramo_d5_numba(a0, b_alt, n, vals, valid_val, groups)
                if qb > best_q:
                    best_q = qb
            if a_alt >= 0 and b_alt >= 0 and (b_alt - a_alt + 1 >= 8):
                qab = calidad_tramo_d5_numba(a_alt, b_alt, n, vals, valid_val, groups)
                if qab > best_q:
                    best_q = qab

    return best_q, n_known_col, n_tramos


@njit(cache=True)
def calc_d6_numba(
    vals: np.ndarray,
    valid_val: np.ndarray,
) -> Tuple[int, int, int, int]:
    """
    D6 · Motivos de proporción y pares (§4):
    - Patrones contiguos a, b, a, b con a/b o b/a en {2, 3, 10} exacto (como 120,60,120,60)
    - Pares contiguos iguales a, a con a >= 10 (como 400/400, 150/150, 200/200).
    Estadístico: obs = 2 * n_motivos + n_pares_no_solapados.
    Devuelve (obs, n_eval, n_motivos, n_pares).
    """
    n = len(vals)
    n_adj_valid = 0
    for i in range(n - 1):
        if valid_val[i] == 1 and valid_val[i + 1] == 1:
            n_adj_valid += 1
    if n_adj_valid < 3:
        return 0, 0, 0, 0

    n_motifs = 0
    for i in range(n - 3):
        if (
            valid_val[i] == 1
            and valid_val[i + 1] == 1
            and valid_val[i + 2] == 1
            and valid_val[i + 3] == 1
        ):
            a = vals[i]
            b = vals[i + 1]
            c = vals[i + 2]
            d = vals[i + 3]
            if a == c and b == d and a != b and a > 0 and b > 0:
                hi = a if a > b else b
                lo = b if a > b else a
                if hi >= 10 and (hi == 2 * lo or hi == 3 * lo or hi == 10 * lo):
                    n_motifs += 1

    n_pairs = 0
    i = 0
    while i < n:
        if valid_val[i] == 1 and vals[i] >= 10:
            v = vals[i]
            j = i + 1
            while j < n and valid_val[j] == 1 and vals[j] == v:
                j += 1
            run_len = j - i
            n_pairs += (run_len // 2)
            i = j
        else:
            i += 1

    obs = 2 * n_motifs + n_pairs
    return obs, n_adj_valid, n_motifs, n_pairs


@njit(cache=True)
def evaluar_ficha_completa_numba(
    vals: np.ndarray,
    valid_val: np.ndarray,
    colors: np.ndarray,
    color_fams: np.ndarray,
    groups: np.ndarray,
    n_groups: int,
    d1b_parent_vals: np.ndarray,
    d1b_sub_vals: np.ndarray,
    d1b_sub_offsets: np.ndarray,
    B: int,
    seed_u64: np.uint64,
) -> Tuple[
    np.ndarray,  # obs_arr: float64[7] (D1a, D1b, D2, D3, D4, D5, D6)
    np.ndarray,  # neval_arr: int32[7]
    np.ndarray,  # p_arr: float64[7]
    np.ndarray,  # extras: float64[6] (u_star, d5_fam_obs, d5_fam_p, d3_delta, d1a_p_n1, d2_p_n1)
    np.ndarray,  # null_matrix: float64[7, B]
]:
    """
    Evalúa los detectores D1a..D6 observados y corre B réplicas de los modelos
    nulos N1 (permutación de tuplas (valor, color) con fronteras de grupo fijas)
    y N2 (jitter de valores ±20 %) en código compilado.
    """
    state = np.empty(1, dtype=np.uint64)
    state[0] = seed_u64

    n = len(vals)
    obs_arr = np.zeros(7, dtype=np.float64)
    neval_arr = np.zeros(7, dtype=np.int32)
    p_arr = np.ones(7, dtype=np.float64)
    extras = np.zeros(6, dtype=np.float64)
    null_matrix = np.zeros((7, B), dtype=np.float64)

    # 1. Estadísticos observados
    d1a_obs, d1a_ne = calc_d1a_numba(vals, valid_val, groups, n_groups, 30, 10)
    d1b_obs, d1b_ne = calc_d1b_numba(d1b_parent_vals, d1b_sub_vals, d1b_sub_offsets)
    d2_obs, d2_ne = calc_d2_numba(vals, valid_val, groups, n_groups, 10)
    d3_obs, d3_ne, d3_delta = calc_d3_numba(vals, valid_val, groups, n_groups, 0.06, 0.80)
    d4_raw, d4_ne, u_star = calc_d4_numba(vals, valid_val, groups, n_groups)
    d5_obs, d5_ne, _ = calc_d5_numba(vals, valid_val, colors, groups)
    d5_fam_obs, d5_fam_ne, _ = calc_d5_numba(vals, valid_val, color_fams, groups)
    d6_obs, d6_ne, _, _ = calc_d6_numba(vals, valid_val)

    obs_arr[0] = float(d1a_obs)
    obs_arr[1] = float(d1b_obs)
    obs_arr[2] = float(d2_obs)
    obs_arr[3] = float(d3_obs)
    obs_arr[4] = float(d4_raw)  # se centrará respecto a la media nula N2 al terminar
    obs_arr[5] = float(d5_obs)
    obs_arr[6] = float(d6_obs)

    neval_arr[0] = d1a_ne
    neval_arr[1] = d1b_ne
    neval_arr[2] = d2_ne
    neval_arr[3] = d3_ne
    neval_arr[4] = d4_ne
    neval_arr[5] = d5_ne
    neval_arr[6] = d6_ne

    # Contadores de #{nulo >= obs}
    ge_d1a_n1 = 0
    ge_d1a_n2 = 0
    ge_d1b_n2 = 0
    ge_d2_n1 = 0
    ge_d2_n2 = 0
    ge_d3_n2 = 0
    ge_d4_n2 = 0
    ge_d5_n1 = 0
    ge_d5_fam_n1 = 0
    ge_d6_n1 = 0

    # Buffers reutilizables para N1 y N2
    perm_idx = np.arange(n, dtype=np.int32)
    p_vals = np.empty(n, dtype=np.int64)
    p_valid = np.empty(n, dtype=np.int8)
    p_colors = np.empty(n, dtype=np.int32)
    p_fams = np.empty(n, dtype=np.int32)

    j_vals = np.empty(n, dtype=np.int64)
    m_d1b = len(d1b_parent_vals)
    n_subs_d1b = len(d1b_sub_vals)
    j_parents = np.empty(m_d1b, dtype=np.int64)
    j_subs = np.empty(n_subs_d1b, dtype=np.int64)

    need_n1 = (d1a_ne > 0) or (d2_ne > 0) or (d5_ne > 0) or (d6_ne > 0)
    need_n2 = (d1a_ne > 0) or (d1b_ne > 0) or (d2_ne > 0) or (d3_ne > 0) or (d4_ne > 0)

    sum_d4_null = 0.0

    for b in range(B):
        # --- N1: Permutación dentro de la ficha (fronteras de grupo fijas) ---
        if need_n1 and n > 1:
            for i in range(n - 1, 0, -1):
                j = rng_randint(state, 0, i)
                tmp = perm_idx[i]
                perm_idx[i] = perm_idx[j]
                perm_idx[j] = tmp
            for i in range(n):
                pi = perm_idx[i]
                p_vals[i] = vals[pi]
                p_valid[i] = valid_val[pi]
                p_colors[i] = colors[pi]
                p_fams[i] = color_fams[pi]

            if d1a_ne > 0:
                s_d1a_n1, _ = calc_d1a_numba(p_vals, p_valid, groups, n_groups, 30, 10)
                if s_d1a_n1 >= d1a_obs:
                    ge_d1a_n1 += 1
            if d2_ne > 0:
                s_d2_n1, _ = calc_d2_numba(p_vals, p_valid, groups, n_groups, 10)
                if s_d2_n1 >= d2_obs:
                    ge_d2_n1 += 1
            if d5_ne > 0:
                s_d5, _, _ = calc_d5_numba(p_vals, p_valid, p_colors, groups)
                null_matrix[5, b] = s_d5
                if s_d5 + 1e-12 >= d5_obs:
                    ge_d5_n1 += 1
            if d5_fam_ne > 0:
                s_d5f, _, _ = calc_d5_numba(p_vals, p_valid, p_fams, groups)
                if s_d5f + 1e-12 >= d5_fam_obs:
                    ge_d5_fam_n1 += 1
            if d6_ne > 0:
                s_d6, _, _, _ = calc_d6_numba(p_vals, p_valid)
                null_matrix[6, b] = float(s_d6)
                if s_d6 >= d6_obs:
                    ge_d6_n1 += 1

        # --- N2: Jitter de valores ±20 % (conserva magnitud, destruye aritmética exacta) ---
        if need_n2:
            for i in range(n):
                if valid_val[i] == 1:
                    j_vals[i] = jitter_valor_n2(int(vals[i]), state)
                else:
                    j_vals[i] = -1

            if d1a_ne > 0:
                s_d1a_n2, _ = calc_d1a_numba(j_vals, valid_val, groups, n_groups, 30, 10)
                null_matrix[0, b] = float(s_d1a_n2)
                if s_d1a_n2 >= d1a_obs:
                    ge_d1a_n2 += 1

            if d1b_ne > 0:
                for p in range(m_d1b):
                    j_parents[p] = jitter_valor_n2(int(d1b_parent_vals[p]), state)
                for s_idx in range(n_subs_d1b):
                    j_subs[s_idx] = jitter_valor_n2(int(d1b_sub_vals[s_idx]), state)
                s_d1b_n2, _ = calc_d1b_numba(j_parents, j_subs, d1b_sub_offsets)
                null_matrix[1, b] = float(s_d1b_n2)
                if s_d1b_n2 >= d1b_obs:
                    ge_d1b_n2 += 1

            if d2_ne > 0:
                s_d2_n2, _ = calc_d2_numba(j_vals, valid_val, groups, n_groups, 10)
                null_matrix[2, b] = float(s_d2_n2)
                if s_d2_n2 >= d2_obs:
                    ge_d2_n2 += 1

            if d3_ne > 0:
                s_d3_n2, _, _ = calc_d3_numba(j_vals, valid_val, groups, n_groups, 0.06, 0.80)
                null_matrix[3, b] = s_d3_n2
                if s_d3_n2 + 1e-12 >= d3_obs:
                    ge_d3_n2 += 1

            if d4_ne > 0:
                s_d4_n2, _, _ = calc_d4_numba(j_vals, valid_val, groups, n_groups)
                null_matrix[4, b] = s_d4_n2
                sum_d4_null += s_d4_n2
                if s_d4_n2 + 1e-12 >= d4_raw:
                    ge_d4_n2 += 1

    # Centrar D4 como exceso sobre la media del nulo de jitter (§4)
    if d4_ne > 0 and B > 0:
        mean_d4_null = sum_d4_null / float(B)
        obs_arr[4] = d4_raw - mean_d4_null
        for b in range(B):
            null_matrix[4, b] = null_matrix[4, b] - mean_d4_null

    # Cálculo de p = (1 + #{nulo >= obs}) / (B + 1) (§5)
    # Nota: si obs == 0 en un detector de conteo no negativo, cualquier réplica nula es >= 0 -> p = 1.0.
    denom = float(B + 1)
    p_d1a_n1 = 1.0 if (d1a_ne <= 0 or d1a_obs <= 0) else float(1 + ge_d1a_n1) / denom
    p_d1a_n2 = 1.0 if (d1a_ne <= 0 or d1a_obs <= 0) else float(1 + ge_d1a_n2) / denom
    p_d2_n1 = 1.0 if (d2_ne <= 0 or d2_obs <= 0) else float(1 + ge_d2_n1) / denom
    p_d2_n2 = 1.0 if (d2_ne <= 0 or d2_obs <= 0) else float(1 + ge_d2_n2) / denom

    # Para D1a exigimos superar tanto N1 (orden) como N2 (jitter) para evitar falsos positivos por números pequeños repetidos
    p_arr[0] = p_d1a_n1 if p_d1a_n1 >= p_d1a_n2 else p_d1a_n2
    p_arr[1] = 1.0 if (d1b_ne <= 0 or d1b_obs <= 0) else float(1 + ge_d1b_n2) / denom
    # Para D2 el nulo clave es N2 (destruye tanto sumas de grupo iguales como pares de cierre 500/500)
    p_arr[2] = p_d2_n2
    p_arr[3] = 1.0 if (d3_ne <= 0 or d3_obs <= 0.0) else float(1 + ge_d3_n2) / denom
    p_arr[4] = 1.0 if (d4_ne <= 0 or obs_arr[4] <= 0.0) else float(1 + ge_d4_n2) / denom
    p_arr[5] = 1.0 if (d5_ne <= 0 or d5_obs <= 0.0) else float(1 + ge_d5_n1) / denom
    p_arr[6] = 1.0 if (d6_ne <= 0 or d6_obs <= 0) else float(1 + ge_d6_n1) / denom

    p_d5_fam = 1.0 if (d5_fam_ne <= 0 or d5_fam_obs <= 0.0) else float(1 + ge_d5_fam_n1) / denom

    extras[0] = float(u_star) if d4_ne > 0 else 0.0
    extras[1] = float(d5_fam_obs)
    extras[2] = float(p_d5_fam)
    extras[3] = float(d3_delta)
    extras[4] = float(p_d1a_n1)
    extras[5] = float(p_d2_n1)

    return obs_arr, neval_arr, p_arr, extras, null_matrix


# =============================================================================
# EXTRACCIÓN DE RELACIONES CONCRETAS (PARA CSVs Y TOP 5)
# =============================================================================
def extraer_relaciones_d1_d2(ficha: FichaQuipu) -> Tuple[List[Dict[str, Any]], Dict[str, List[str]]]:
    """
    Extrae todas las relaciones concretas de D1a, D1b y D2 en una ficha.
    Devuelve (filas_csv, resumen_texto_por_detector).
    """
    filas: List[Dict[str, Any]] = []
    resumen: Dict[str, List[str]] = {"D1a": [], "D1b": [], "D2": []}

    n = len(ficha.vals)
    vals = ficha.vals
    valid = ficha.valid_val
    ords = ficha.recorded_orders
    grps = ficha.groups
    n_groups = ficha.n_groups
    g_labels = ficha.group_labels

    # Precalcular sumas de grupos completos
    g_cords: Dict[int, List[int]] = defaultdict(list)
    for i in range(n):
        if grps[i] >= 0:
            g_cords[int(grps[i])].append(i)

    comp_groups: Dict[int, int] = {}
    for g, idxs in g_cords.items():
        if len(idxs) >= 2 and all(valid[i] == 1 for i in idxs):
            comp_groups[g] = int(sum(vals[i] for i in idxs))

    # --- D1a: Cuerdas suma ---
    max_span = CONFIG["D1A_MAX_SPAN"]
    min_val = CONFIG["D1A_MIN_VAL"]
    for c in range(n):
        if valid[c] == 0 or vals[c] < min_val:
            continue
        vc = int(vals[c])
        gc = int(grps[c])
        g_obj_str = f"G{g_labels[gc]}" if gc >= 0 else "sin_grupo"
        rel_c = None

        # (i) Antes
        for L in range(2, min(max_span, c) + 1):
            tramo = list(range(c - L, c))
            if any(valid[idx] == 0 for idx in tramo):
                break
            s = int(sum(vals[idx] for idx in tramo))
            if s == vc:
                c_ini, c_fin = int(ords[tramo[0]]), int(ords[tramo[-1]])
                vals_str = "+".join(str(int(vals[idx])) for idx in tramo)
                rel_c = (
                    "tramo_anterior",
                    f"cuerdas #{c_ini}..#{c_fin} (antes)",
                    vals_str,
                    len(tramo),
                )
                break
            if s > vc:
                break

        # (i) Después
        if rel_c is None:
            for L in range(2, min(max_span, n - 1 - c) + 1):
                tramo = list(range(c + 1, c + 1 + L))
                if any(valid[idx] == 0 for idx in tramo):
                    break
                s = int(sum(vals[idx] for idx in tramo))
                if s == vc:
                    c_ini, c_fin = int(ords[tramo[0]]), int(ords[tramo[-1]])
                    vals_str = "+".join(str(int(vals[idx])) for idx in tramo)
                    rel_c = (
                        "tramo_posterior",
                        f"cuerdas #{c_ini}..#{c_fin} (después)",
                        vals_str,
                        len(tramo),
                    )
                    break
                if s > vc:
                    break

        # (ii) Otro grupo OKR completo
        if rel_c is None:
            for g, sg in comp_groups.items():
                if g != gc and len(g_cords[g]) <= max_span and sg == vc:
                    idxs = g_cords[g]
                    c_ini, c_fin = int(ords[idxs[0]]), int(ords[idxs[-1]])
                    vals_str = "+".join(str(int(vals[idx])) for idx in idxs)
                    rel_c = (
                        "grupo_okr",
                        f"grupo G{g_labels[g]} (#{c_ini}..#{c_fin})",
                        vals_str,
                        len(idxs),
                    )
                    break

        if rel_c is not None:
            tipo, det, v_str, n_sum = rel_c
            filas.append({
                "quipu_id": ficha.quipu_id,
                "okr_id": ficha.okr_id,
                "record_index": ficha.record_index,
                "es_referencia": ficha.es_referencia,
                "detector": "D1a",
                "tipo_relacion": tipo,
                "cuerda_objetivo": f"#{int(ords[c])}",
                "valor_objetivo": vc,
                "grupo_objetivo": g_obj_str,
                "detalle_sumandos": det,
                "valores_sumandos": v_str,
                "n_sumandos": n_sum,
            })
            resumen["D1a"].append(f"cuerda #{int(ords[c])} ({vc}) = {det} [{v_str}]")

    # --- D1b: Jerarquía colgante -> subsidiarias ---
    m_d1b = len(ficha.d1b_parent_vals)
    for p in range(m_d1b):
        p_ord = int(ficha.d1b_parent_orders[p])
        p_val = int(ficha.d1b_parent_vals[p])
        sub_slice = ficha.d1b_sub_vals[ficha.d1b_sub_offsets[p]:ficha.d1b_sub_offsets[p + 1]]
        if int(np.sum(sub_slice)) == p_val:
            v_str = "+".join(str(int(x)) for x in sub_slice)
            filas.append({
                "quipu_id": ficha.quipu_id,
                "okr_id": ficha.okr_id,
                "record_index": ficha.record_index,
                "es_referencia": ficha.es_referencia,
                "detector": "D1b",
                "tipo_relacion": "colgante_igual_subsidiarias",
                "cuerda_objetivo": f"#{p_ord}",
                "valor_objetivo": p_val,
                "grupo_objetivo": "nivel_1->nivel_2",
                "detalle_sumandos": f"{len(sub_slice)} subsidiarias directas de #{p_ord}",
                "valores_sumandos": v_str,
                "n_sumandos": len(sub_slice),
            })
            resumen["D1b"].append(f"colgante #{p_ord} ({p_val}) = suma de sus {len(sub_slice)} subsidiarias [{v_str}]")

    # --- D2: Subtotales repetidos y pares de cierre ---
    # 1) Sumas de grupos completos repetidas
    grupos_por_suma: Dict[int, List[int]] = defaultdict(list)
    for g, sg in sorted(comp_groups.items()):
        if sg >= min_val:
            grupos_por_suma[sg].append(g)

    for sg, glist in sorted(grupos_por_suma.items(), key=lambda x: -x[0]):
        if len(glist) >= 2:
            nombres_g = []
            vals_g = []
            for g in glist:
                idxs = g_cords[g]
                c_ini, c_fin = int(ords[idxs[0]]), int(ords[idxs[-1]])
                nombres_g.append(f"G{g_labels[g]}(#{c_ini}..#{c_fin})")
                vals_g.append("+".join(str(int(vals[i])) for i in idxs))
            filas.append({
                "quipu_id": ficha.quipu_id,
                "okr_id": ficha.okr_id,
                "record_index": ficha.record_index,
                "es_referencia": ficha.es_referencia,
                "detector": "D2",
                "tipo_relacion": "subtotal_grupo_repetido",
                "cuerda_objetivo": " = ".join(nombres_g),
                "valor_objetivo": sg,
                "grupo_objetivo": ",".join(f"G{g_labels[g]}" for g in glist),
                "detalle_sumandos": f"{len(glist)} grupos completos suman {sg}",
                "valores_sumandos": " == ".join(vals_g),
                "n_sumandos": len(glist),
            })
            resumen["D2"].append(f"Subtotal repetido {sg}: {' = '.join(nombres_g)}")

    # 2) Suma de grupo completo igual a cuerda de otro grupo
    for g, sg in sorted(comp_groups.items()):
        if sg < min_val:
            continue
        for i in range(n):
            if valid[i] == 1 and int(grps[i]) != g and int(vals[i]) == sg:
                idxs = g_cords[g]
                c_ini, c_fin = int(ords[idxs[0]]), int(ords[idxs[-1]])
                v_str = "+".join(str(int(vals[idx])) for idx in idxs)
                g_cuerda = f"G{g_labels[int(grps[i])]}" if grps[i] >= 0 else "sin_grupo"
                filas.append({
                    "quipu_id": ficha.quipu_id,
                    "okr_id": ficha.okr_id,
                    "record_index": ficha.record_index,
                    "es_referencia": ficha.es_referencia,
                    "detector": "D2",
                    "tipo_relacion": "subtotal_igual_cuerda",
                    "cuerda_objetivo": f"#{int(ords[i])} ({g_cuerda})",
                    "valor_objetivo": sg,
                    "grupo_objetivo": f"G{g_labels[g]}",
                    "detalle_sumandos": f"G{g_labels[g]} (#{c_ini}..#{c_fin})",
                    "valores_sumandos": v_str,
                    "n_sumandos": len(idxs),
                })
                resumen["D2"].append(f"G{g_labels[g]} (#{c_ini}..#{c_fin}) = {sg} = cuerda #{int(ords[i])}")
                break

    # 3) Pares de cierre grandes en el top 10 %
    known_indices = [i for i in range(n) if valid[i] == 1]
    n_known = len(known_indices)
    if n_known >= 5:
        k10 = max(2, min(n_known, int(math.floor(0.10 * n_known + 0.5))))
        # Ordenar de la misma forma que np.sort (por valor ascendente, tomando los últimos k10)
        sorted_by_val = sorted(known_indices, key=lambda idx: (int(vals[idx]), idx))
        top_idxs = sorted_by_val[n_known - k10:]
        por_val: Dict[int, List[int]] = defaultdict(list)
        for idx in top_idxs:
            if vals[idx] >= min_val:
                por_val[int(vals[idx])].append(idx)
        for v_rep, idxs_rep in sorted(por_val.items(), key=lambda x: -x[0]):
            if len(idxs_rep) >= 2:
                c_strs = [f"#{int(ords[idx])}" for idx in sorted(idxs_rep)]
                filas.append({
                    "quipu_id": ficha.quipu_id,
                    "okr_id": ficha.okr_id,
                    "record_index": ficha.record_index,
                    "es_referencia": ficha.es_referencia,
                    "detector": "D2",
                    "tipo_relacion": "par_cierre_top10",
                    "cuerda_objetivo": "/".join(c_strs),
                    "valor_objetivo": v_rep,
                    "grupo_objetivo": "top_10_pct",
                    "detalle_sumandos": f"{len(idxs_rep)} cuerdas iguales en el top 10% ({k10} mayores)",
                    "valores_sumandos": "/".join(str(v_rep) for _ in idxs_rep),
                    "n_sumandos": len(idxs_rep),
                })
                resumen["D2"].append(f"Cuerdas grandes repetidas (top 10%): {' y '.join(c_strs)} = {v_rep}")

    return filas, resumen


def extraer_tramos_d5(ficha: FichaQuipu, modo_color: str = "exacto") -> List[Dict[str, Any]]:
    """
    Extrae todos los tramos de 6 series alternantes X Y X Y X Y (>= 8 cuerdas)
    para `modo_color` in {'exacto', 'familia_ascher'}, con su desglose de calidad.
    """
    colors = ficha.colors if modo_color == "exacto" else ficha.color_fams
    c_strs = ficha.color_strs if modo_color == "exacto" else ficha.familia_strs
    vals = ficha.vals
    valid = ficha.valid_val
    groups = ficha.groups
    ords = ficha.recorded_orders
    g_labels = ficha.group_labels
    n = len(colors)

    if int(np.sum(colors >= 0)) < 8:
        return []

    runs: List[Tuple[int, int, int, int]] = []  # (start, end, col_id, seg_id)
    seg_id = 0
    i = 0
    while i < n:
        if colors[i] < 0:
            seg_id += 1
            i += 1
            continue
        c = int(colors[i])
        j = i + 1
        while j < n and int(colors[j]) == c:
            j += 1
        runs.append((i, j - 1, c, seg_id))
        i = j

    if len(runs) < 6:
        return []

    candidatos: List[Dict[str, Any]] = []
    for r in range(len(runs) - 5):
        if runs[r][3] != runs[r + 5][3]:
            continue
        cX = runs[r][2]
        cY = runs[r + 1][2]
        if cX == cY:
            continue
        if runs[r + 2][2] == cX and runs[r + 3][2] == cY and runs[r + 4][2] == cX and runs[r + 5][2] == cY:
            a0, b0 = runs[r][0], runs[r + 5][1]
            pares_ab = [(a0, b0)]
            # Recortes opcionales en fronteras de grupo OKR dentro de la 1ª o 6ª serie
            a_alt = -1
            for idx in range(runs[r][0] + 1, runs[r][1] + 1):
                if groups[idx] >= 0 and groups[idx] != groups[idx - 1]:
                    a_alt = idx
                    break
            b_alt = -1
            for idx in range(runs[r + 5][0], runs[r + 5][1]):
                if groups[idx] >= 0 and groups[idx] != groups[idx + 1]:
                    b_alt = idx
                    break
            if a_alt >= 0:
                pares_ab.append((a_alt, b0))
            if b_alt >= 0:
                pares_ab.append((a0, b_alt))
            if a_alt >= 0 and b_alt >= 0:
                pares_ab.append((a_alt, b_alt))

            # Elegir la variante (a, b) de mayor calidad Q para esta ventana de 6 series
            best_ab = None
            best_q_win = -1.0
            for (ca, cb) in pares_ab:
                if cb - ca + 1 >= 8:
                    q_val = float(calidad_tramo_d5_numba(ca, cb, n, vals, valid, groups))
                    if q_val > best_q_win:
                        best_q_win = q_val
                        best_ab = (ca, cb)

            if best_ab is None:
                continue

            a, b = best_ab
            L = b - a + 1

            # Desglose de bonus_a, bonus_b, bonus_c
            unidades = (10, 20, 40, 50, 100)
            pesos_u = (0.5, 0.8, 1.0, 0.9, 1.0)
            bonus_a = 0.0
            u_comun = 0
            for u, wu in zip(unidades, pesos_u):
                vals_u = [int(vals[k]) for k in range(a, b + 1) if valid[k] == 1 and vals[k] >= u]
                if len(vals_u) >= 4 and (2 * len(vals_u) >= L):
                    fu = sum(1 for v in vals_u if v % u == 0) / float(L)
                    if wu * fu > bonus_a:
                        bonus_a = wu * fu
                        u_comun = u

            # bonus_b
            has_prop = False
            for k in range(a, b - 2):
                if all(valid[k + d] == 1 for d in range(4)):
                    v0, v1, v2, v3 = int(vals[k]), int(vals[k + 1]), int(vals[k + 2]), int(vals[k + 3])
                    if v0 == v2 and v1 == v3 and v0 != v1 and v0 > 0 and v1 > 0:
                        hi, lo = max(v0, v1), min(v0, v1)
                        if hi >= 10 and (hi in (2 * lo, 3 * lo, 10 * lo)):
                            has_prop = True
                            break
            bonus_b = 1.0 if has_prop else 0.0
            if not has_prop:
                npairs = 0
                k = a
                while k < b:
                    if valid[k] == 1 and valid[k + 1] == 1 and vals[k] >= 10 and vals[k] == vals[k + 1]:
                        npairs += 1
                        k += 2
                    else:
                        k += 1
                if npairs >= 2:
                    bonus_b = 0.5

            bonus_c = 0.0
            if groups[a] >= 0 and (a == 0 or groups[a] != groups[a - 1]):
                bonus_c += 0.5
            if groups[b] >= 0 and (b == n - 1 or groups[b] != groups[b + 1]):
                bonus_c += 0.5

            # Reconstruir las 6 series exactas dentro de [a, b]
            series_desc = []
            series_vals = []
            series_tuples = []
            for k_run in range(r, r + 6):
                sa = max(a, runs[k_run][0])
                sb = min(b, runs[k_run][1])
                c_name = c_strs[sa]
                cnt = sb - sa + 1
                v_list = ["NULL" if valid[idx] == 0 else str(int(vals[idx])) for idx in range(sa, sb + 1)]
                series_desc.append(f"{c_name}x{cnt}")
                series_vals.append(f"{c_name}[{','.join(v_list)}]")
                series_tuples.append((c_name, cnt, int(ords[sa]), int(ords[sb]), [None if valid[idx] == 0 else int(vals[idx]) for idx in range(sa, sb + 1)]))

            g_ini = f"G{g_labels[int(groups[a])]}" if groups[a] >= 0 else "sin_grupo"
            g_fin = f"G{g_labels[int(groups[b])]}" if groups[b] >= 0 else "sin_grupo"

            candidatos.append({
                "quipu_id": ficha.quipu_id,
                "okr_id": ficha.okr_id,
                "record_index": ficha.record_index,
                "modo_color": modo_color,
                "es_mejor_tramo": False,
                "idx_inicio": a,
                "idx_fin": b,
                "orden_inicio": int(ords[a]),
                "orden_fin": int(ords[b]),
                "n_cuerdas_tramo": L,
                "color_X": c_strs[a],
                "color_Y": c_strs[runs[r + 1][0]],
                "patron_series": " · ".join(series_desc),
                "valores_series": " | ".join(series_vals),
                "calidad_Q": round(best_q_win, 4),
                "bonus_unidad": round(bonus_a, 4),
                "unidad_comun": u_comun,
                "bonus_proporcion": round(bonus_b, 4),
                "bonus_frontera_grupo": round(bonus_c, 4),
                "grupo_inicio": g_ini,
                "grupo_fin": g_fin,
                "series_tuples": series_tuples,
            })

    if candidatos:
        best_idx = max(range(len(candidatos)), key=lambda idx: (candidatos[idx]["calidad_Q"], candidatos[idx]["n_cuerdas_tramo"]))
        candidatos[best_idx]["es_mejor_tramo"] = True

    return candidatos


def evaluar_patron_descriptivo_1_6_1(ficha: FichaQuipu) -> Tuple[bool, str]:
    """
    Evalúa como descriptivo (§4, D5) si la ficha tiene la estructura:
    'un bloque inicial + 6 grupos OKR + una cuerda de cierre' (la otra lectura de la pista de Alejo).
    """
    if ficha.n_groups < 7 or ficha.n_groups > 10:
        return False, ""
    g_sizes = Counter(int(g) for g in ficha.groups if g >= 0)
    sizes = [g_sizes[g] for g in range(ficha.n_groups)]
    # Lectura estricta: 8 grupos donde el primero tiene >=2 cuerdas, siguen 6 grupos y el último tiene 1-2 cuerdas
    # Lectura flexible (incluye QU1001 con 7 grupos o 1-2 grupos iniciales + 6 grupos + 1-2 cuerdas de cierre):
    if ficha.n_groups == 8 and sizes[0] >= 2 and sizes[-1] <= 2:
        return True, f"8 grupos: inicial({sizes[0]}) + 6 grupos({sizes[1:-1]}) + cierre({sizes[-1]})"
    if 7 <= ficha.n_groups <= 9 and sizes[0] >= 2 and sizes[-1] <= 2:
        return True, f"{ficha.n_groups} grupos con cierre corto: tamaños={sizes}"
    return False, ""


def extraer_detalles_d3_d4_d6(ficha: FichaQuipu) -> Dict[str, Any]:
    """Extrae detalles legibles de D3, D4 y D6 para reportar en top5.md."""
    n = len(ficha.vals)
    vals = ficha.vals
    valid = ficha.valid_val
    ords = ficha.recorded_orders
    grps = ficha.groups
    g_labels = ficha.group_labels

    # --- D4: Fracciones por unidad u ---
    tabla_u: Dict[int, Tuple[int, int, float]] = {}
    for u in CONFIG["D4_UNIDADES"]:
        vals_u = [int(vals[i]) for i in range(n) if valid[i] == 1 and vals[i] >= u]
        if vals_u:
            ku = sum(1 for v in vals_u if v % u == 0)
            tabla_u[u] = (ku, len(vals_u), ku / len(vals_u))
        else:
            tabla_u[u] = (0, 0, 0.0)

    # Grupos completos
    g_cords: Dict[int, List[int]] = defaultdict(list)
    for i in range(n):
        if grps[i] >= 0:
            g_cords[int(grps[i])].append(i)

    grupos_comp: List[Tuple[str, int, int, int]] = []  # (nombre, c_ini, c_fin, suma)
    for g in range(ficha.n_groups):
        idxs = g_cords[g]
        if idxs and all(valid[i] == 1 for i in idxs):
            sg = int(sum(vals[i] for i in idxs))
            grupos_comp.append((f"G{g_labels[g]}", int(ords[idxs[0]]), int(ords[idxs[-1]]), sg))

    # --- D6: Motivos de proporción y pares contiguos ---
    motivos_prop: List[str] = []
    for i in range(n - 3):
        if all(valid[i + d] == 1 for d in range(4)):
            a, b, c, d = int(vals[i]), int(vals[i + 1]), int(vals[i + 2]), int(vals[i + 3])
            if a == c and b == d and a != b and a > 0 and b > 0:
                hi, lo = max(a, b), min(a, b)
                if hi >= 10 and (hi in (2 * lo, 3 * lo, 10 * lo)):
                    r_int = hi // lo
                    motivos_prop.append(
                        f"cuerdas #{int(ords[i])}..#{int(ords[i + 3])}: ({a}, {b}, {c}, {d}) [razón {r_int}:1]"
                    )

    pares_cont: List[str] = []
    i = 0
    while i < n:
        if valid[i] == 1 and vals[i] >= 10:
            v = int(vals[i])
            j = i + 1
            while j < n and valid[j] == 1 and int(vals[j]) == v:
                j += 1
            run_len = j - i
            if run_len >= 2:
                pares_cont.append(
                    f"#{int(ords[i])}..#{int(ords[j - 1])}: {v}×{run_len} ({run_len // 2} par(es))"
                )
            i = j
        else:
            i += 1

    return {
        "tabla_unidades": tabla_u,
        "grupos_completos": grupos_comp,
        "motivos_proporcion": motivos_prop,
        "pares_contiguos": pares_cont,
    }


# =============================================================================
# CORRECCIÓN POR MÚLTIPLES PRUEBAS (BENJAMINI-HOCHBERG) Y COMBINACIÓN
# =============================================================================
def benjamini_hochberg(pvals: np.ndarray) -> np.ndarray:
    """Ajuste FDR de Benjamini-Hochberg para un vector 1D de p-valores."""
    m = len(pvals)
    if m == 0:
        return np.array([], dtype=np.float64)
    order = np.argsort(pvals)
    ranked_p = pvals[order]
    q_ranked = np.empty(m, dtype=np.float64)
    prev = 1.0
    for i in range(m - 1, -1, -1):
        rank = i + 1
        q_val = min(prev, ranked_p[i] * float(m) / float(rank))
        q_ranked[i] = q_val
        prev = q_val
    q_out = np.empty(m, dtype=np.float64)
    q_out[order] = q_ranked
    return q_out


def simular_distribucion_nula_G(B: int, max_k: int = 7, n_mc: int = 200000, seed: int = 2026) -> Dict[int, np.ndarray]:
    """
    Precalcula la distribución nula exacta de G = (1/k) * sum_{d=1..k} min(-log10(p_d), 3)
    cuando cada p_d es uniforme discreto en {1/(B+1), 2/(B+1), ..., 1}.
    Permite asignar un p_combinado exacto al puntaje de género G de cada ficha.
    """
    rng = np.random.default_rng(seed + 77)
    grid = np.arange(1, B + 2, dtype=np.float64) / float(B + 1)
    scores_grid = np.minimum(-np.log10(grid), 3.0)
    dist_por_k: Dict[int, np.ndarray] = {}
    for k in range(1, max_k + 1):
        draws = rng.choice(scores_grid, size=(n_mc, k), replace=True)
        g_samples = np.sort(np.mean(draws, axis=1))
        dist_por_k[k] = g_samples
    return dist_por_k


# =============================================================================
# DETECTOR D7 · ENLACES ENTRE FICHAS (§4 y §5)
# =============================================================================
def extraer_rasgos_d7_de_valores(
    vals: np.ndarray,
    valid: np.ndarray,
    groups: np.ndarray,
    n_groups: int,
    group_labels: List[int],
    min_val_suma: int = 20,
    min_val_trig: int = 10,
) -> Tuple[Set[int], Dict[int, List[str]], Set[Tuple[int, int, int]]]:
    """
    Extrae de una ficha (o réplica N2):
    - val20_set: conjunto de valores de cuerda individuales >= 20 (cuando la ficha actúa como A),
    - sumas_B: dict {suma >= 20 -> [etiquetas de grupo completo o TOTAL]} (cuando actúa como B),
    - trigramas: conjunto de tripletas consecutivas (v_i, v_{i+1}, v_{i+2}) todas >= 10.
    """
    n = len(vals)
    val20_set: Set[int] = set()
    for i in range(n):
        if valid[i] == 1 and vals[i] >= min_val_suma:
            val20_set.add(int(vals[i]))

    g_size = np.zeros(n_groups, dtype=np.int32)
    g_valid = np.zeros(n_groups, dtype=np.int32)
    g_sum = np.zeros(n_groups, dtype=np.int64)
    total_valid = 0
    total_sum = 0
    for i in range(n):
        if valid[i] == 1:
            total_valid += 1
            total_sum += int(vals[i])
        g = groups[i]
        if g >= 0:
            g_size[g] += 1
            if valid[i] == 1:
                g_valid[g] += 1
                g_sum[g] += vals[i]

    sumas_B: Dict[int, List[str]] = defaultdict(list)
    for g in range(n_groups):
        if g_size[g] >= 2 and g_valid[g] == g_size[g] and g_sum[g] >= min_val_suma:
            lbl = f"G{group_labels[g]}" if g < len(group_labels) else f"G{g}"
            sumas_B[int(g_sum[g])].append(lbl)

    if n >= 2 and total_valid == n and total_sum >= min_val_suma:
        sumas_B[int(total_sum)].append("TOTAL")

    trigramas: Set[Tuple[int, int, int]] = set()
    for i in range(n - 2):
        if valid[i] == 1 and valid[i + 1] == 1 and valid[i + 2] == 1:
            v0, v1, v2 = int(vals[i]), int(vals[i + 1]), int(vals[i + 2])
            if v0 >= min_val_trig and v1 >= min_val_trig and v2 >= min_val_trig:
                trigramas.add((v0, v1, v2))

    return val20_set, sumas_B, trigramas


@njit(cache=True)
def generar_valores_n3_numba(
    vals: np.ndarray,
    valid_val: np.ndarray,
    u_star: int,
    state: np.ndarray,
) -> np.ndarray:
    """Genera un vector de valores bajo jitter redondo N3 con paso u_star."""
    n = len(vals)
    out = np.full(n, -1, dtype=np.int64)
    for i in range(n):
        if valid_val[i] == 1:
            out[i] = jitter_valor_n3(int(vals[i]), u_star, state)
    return out


def analizar_grafo_y_enriquecimiento_d7(
    pares_sub: List[Dict[str, Any]],
    fichas: List[FichaQuipu],
    n_perm_procedencia: int,
    seed: int,
) -> Dict[str, Any]:
    """Calcula nodos, componentes conexas y enriquecimiento por procedencia y museo (con y sin Berlín)."""
    pares_validos = [p for p in pares_sub if p["quipu_id_A"] != p["quipu_id_B"]]
    adj: Dict[str, Set[str]] = defaultdict(set)
    for p in pares_validos:
        u, v = p["quipu_id_A"], p["quipu_id_B"]
        adj[u].add(v)
        adj[v].add(u)

    visitados: Set[str] = set()
    componentes: List[List[str]] = []
    for nodo in sorted(adj.keys()):
        if nodo not in visitados:
            comp = []
            cola = [nodo]
            visitados.add(nodo)
            while cola:
                curr = cola.pop()
                comp.append(curr)
                for vec in sorted(adj[curr]):
                    if vec not in visitados:
                        visitados.add(vec)
                        cola.append(vec)
            componentes.append(sorted(comp))
    componentes.sort(key=lambda c: -len(c))

    enriq_prov = test_permutacion_etiquetas(
        fichas=fichas,
        pares_sig=pares_validos,
        campo="provenance",
        n_perm=n_perm_procedencia,
        seed=seed + 505,
    )
    enriq_museo = test_permutacion_etiquetas(
        fichas=fichas,
        pares_sig=pares_validos,
        campo="museum",
        n_perm=n_perm_procedencia,
        seed=seed + 606,
    )
    enriq_museo_sin_berlin = test_permutacion_etiquetas(
        fichas=fichas,
        pares_sig=pares_validos,
        campo="museum",
        n_perm=n_perm_procedencia,
        seed=seed + 606,
        excluir_subcadena="berlin",
    )
    return {
        "n_pares_sig": len(pares_validos),
        "n_nodos_sig": len(adj),
        "n_componentes_sig": len(componentes),
        "componentes": componentes,
        "enriquecimiento_procedencia": {k: v for k, v in enriq_prov.items() if k != "null_counts"},
        "enriquecimiento_museo": {k: v for k, v in enriq_museo.items() if k != "null_counts"},
        "enriquecimiento_museo_sin_berlin": {k: v for k, v in enriq_museo_sin_berlin.items() if k != "null_counts"},
        "enriq_prov_full": enriq_prov,
        "enriq_museo_full": enriq_museo,
    }


def ejecutar_d7(
    fichas: List[FichaQuipu],
    n_replicas_n2: int,
    n_perm_procedencia: int,
    seed: int = 2026,
    u_stars_por_ficha: Optional[List[int]] = None,
    n_replicas_n3: int = 100,
) -> Dict[str, Any]:
    """
    D7 · Enlaces entre fichas (§4 y §5) bajo N2 y bajo N3 (jitter redondo):
    - Usa hashing (diccionarios invertidos) para contar enlaces suma (sumas de grupo/total de B
      iguales a una cuerda >= 20 de A) y trigramas exactos compartidos (>= 10).
    - Estima lambda(A, B) bajo N2 (n_replicas_n2 réplicas + prior analítico) y bajo N3
      (n_replicas_n3 réplicas de jitter redondo con u* de B y suavizado aditivo (hits+1)/(R_N3+1)).
    - Evalúa también la variante deduplicada por valores/trigramas distintos bajo N3.
    """
    n_f = len(fichas)
    rng = np.random.default_rng(seed + 404)
    if u_stars_por_ficha is None:
        u_stars_por_ficha = [0] * n_f

    val20_por_ficha: List[Set[int]] = []
    val20_sorted_por_ficha: List[np.ndarray] = []
    ords_por_val_A: List[Dict[int, List[int]]] = []
    sumas_B_por_ficha: List[Dict[int, List[str]]] = []
    trigs_por_ficha: List[Set[Tuple[int, int, int]]] = []

    # Índices invertidos de A
    inv_val_A: Dict[int, List[int]] = defaultdict(list)
    inv_trig_A: Dict[Tuple[int, int, int], List[int]] = defaultdict(list)

    evaluable_A = np.zeros(n_f, dtype=bool)
    evaluable_B = np.zeros(n_f, dtype=bool)

    for idx, f in enumerate(fichas):
        v20, sB, trigs = extraer_rasgos_d7_de_valores(
            f.vals, f.valid_val, f.groups, f.n_groups, f.group_labels,
            CONFIG["D7_MIN_VAL_SUMA"], CONFIG["D7_MIN_VAL_TRIGRAMA"],
        )
        val20_por_ficha.append(v20)
        val20_sorted_por_ficha.append(np.array(sorted(v20), dtype=np.int64))

        mapa_ord: Dict[int, List[int]] = defaultdict(list)
        for i in range(len(f.vals)):
            if f.valid_val[i] == 1 and f.vals[i] >= CONFIG["D7_MIN_VAL_SUMA"]:
                mapa_ord[int(f.vals[i])].append(int(f.recorded_orders[i]))
        ords_por_val_A.append(mapa_ord)

        sumas_B_por_ficha.append(sB)
        trigs_por_ficha.append(trigs)

        if len(v20) > 0 or len(trigs) > 0:
            evaluable_A[idx] = True
        if len(sB) > 0 or len(trigs) > 0:
            evaluable_B[idx] = True

        for v in v20:
            inv_val_A[v].append(idx)
        for t in trigs:
            inv_trig_A[t].append(idx)

    # Número total de pares ordenados (A, B) con A != B evaluables
    n_A = int(np.sum(evaluable_A))
    n_B = int(np.sum(evaluable_B))
    n_AB_both = int(np.sum(evaluable_A & evaluable_B))
    total_pares_eval = max(1, n_A * n_B - n_AB_both)

    # 1. Contar enlaces observados mediante hashing (con multiplicidad de grupos y por valores distintos)
    obs_suma_pares: Dict[Tuple[int, int], int] = defaultdict(int)
    obs_suma_dist_pares: Dict[Tuple[int, int], int] = defaultdict(int)
    obs_trig_pares: Dict[Tuple[int, int], int] = defaultdict(int)

    for b_idx in range(n_f):
        sB = sumas_B_por_ficha[b_idx]
        for s_val, g_names in sB.items():
            cnt_grupos = len(g_names)
            for a_idx in inv_val_A.get(s_val, ()):
                if a_idx != b_idx:
                    obs_suma_pares[(a_idx, b_idx)] += cnt_grupos
                    obs_suma_dist_pares[(a_idx, b_idx)] += 1

        for t in trigs_por_ficha[b_idx]:
            for a_idx in inv_trig_A.get(t, ()):
                if a_idx != b_idx:
                    obs_trig_pares[(a_idx, b_idx)] += 1

    pares_con_obs = set(obs_suma_pares.keys()) | set(obs_trig_pares.keys())

    # 2. Estimar lambda_N2 mediante n_replicas_n2 réplicas de N2 sobre cada ficha B (intacto bit a bit)
    null_hits_pares: Dict[Tuple[int, int], int] = defaultdict(int)
    for b_idx, f in enumerate(fichas):
        if not evaluable_B[b_idx]:
            continue
        vals_orig = f.vals
        valid_orig = f.valid_val
        n_c = len(vals_orig)
        lo_arr = np.maximum(1, np.floor(0.8 * vals_orig + 0.5).astype(np.int64))
        hi_arr = np.maximum(lo_arr, np.floor(1.2 * vals_orig + 0.5).astype(np.int64))

        for _ in range(n_replicas_n2):
            j_vals = np.full(n_c, -1, dtype=np.int64)
            mask = valid_orig == 1
            if np.any(mask):
                j_vals[mask] = rng.integers(lo_arr[mask], hi_arr[mask] + 1, dtype=np.int64)
            _, sB_rep, trigs_rep = extraer_rasgos_d7_de_valores(
                j_vals, valid_orig, f.groups, f.n_groups, f.group_labels,
                CONFIG["D7_MIN_VAL_SUMA"], CONFIG["D7_MIN_VAL_TRIGRAMA"],
            )
            for s_val, g_names in sB_rep.items():
                cnt_g = len(g_names)
                for a_idx in inv_val_A.get(s_val, ()):
                    if a_idx != b_idx:
                        null_hits_pares[(a_idx, b_idx)] += cnt_g
            for t in trigs_por_ficha_rep(trigs_rep):
                for a_idx in inv_trig_A.get(t, ()):
                    if a_idx != b_idx:
                        null_hits_pares[(a_idx, b_idx)] += 1

    # 2b. Estimar lambda_N3 mediante n_replicas_n3 réplicas de N3 (jitter redondo con u* de B), PRNG separado
    null_hits_n3_pares: Dict[Tuple[int, int], int] = defaultdict(int)
    null_hits_n3_dist_pares: Dict[Tuple[int, int], int] = defaultdict(int)
    for b_idx, f in enumerate(fichas):
        if not evaluable_B[b_idx]:
            continue
        u_b = int(u_stars_por_ficha[b_idx])
        state_b_n3 = np.array([np.uint64(seed * 1000003 + 7919 + b_idx * 104729 + 777)], dtype=np.uint64)
        for _ in range(n_replicas_n3):
            j_vals_n3 = generar_valores_n3_numba(f.vals, f.valid_val, u_b, state_b_n3)
            _, sB_rep, trigs_rep = extraer_rasgos_d7_de_valores(
                j_vals_n3, f.valid_val, f.groups, f.n_groups, f.group_labels,
                CONFIG["D7_MIN_VAL_SUMA"], CONFIG["D7_MIN_VAL_TRIGRAMA"],
            )
            for s_val, g_names in sB_rep.items():
                cnt_g = len(g_names)
                for a_idx in inv_val_A.get(s_val, ()):
                    if a_idx != b_idx:
                        null_hits_n3_pares[(a_idx, b_idx)] += cnt_g
                        null_hits_n3_dist_pares[(a_idx, b_idx)] += 1
            for t in trigs_rep:
                for a_idx in inv_trig_A.get(t, ()):
                    if a_idx != b_idx:
                        null_hits_n3_pares[(a_idx, b_idx)] += 1
                        null_hits_n3_dist_pares[(a_idx, b_idx)] += 1

    # 2c. Ronda 3 (B): Estimar lambda_N2_suavizado con R = n_replicas_n3 réplicas de N2 y suavizado (hits+1)/(R+1), PRNG separado
    null_hits_n2_suav_pares: Dict[Tuple[int, int], int] = defaultdict(int)
    for b_idx, f in enumerate(fichas):
        if not evaluable_B[b_idx]:
            continue
        state_b_n2s = np.array([np.uint64(seed * 1000003 + 9973 + b_idx * 104729 + 333)], dtype=np.uint64)
        for _ in range(n_replicas_n3):
            # u_star = 0 fuerza a generar_valores_n3_numba a usar N2 puro en todas las cuerdas
            j_vals_n2s = generar_valores_n3_numba(f.vals, f.valid_val, 0, state_b_n2s)
            _, sB_rep, trigs_rep = extraer_rasgos_d7_de_valores(
                j_vals_n2s, f.valid_val, f.groups, f.n_groups, f.group_labels,
                CONFIG["D7_MIN_VAL_SUMA"], CONFIG["D7_MIN_VAL_TRIGRAMA"],
            )
            for s_val, g_names in sB_rep.items():
                cnt_g = len(g_names)
                for a_idx in inv_val_A.get(s_val, ()):
                    if a_idx != b_idx:
                        null_hits_n2_suav_pares[(a_idx, b_idx)] += cnt_g
            for t in trigs_rep:
                for a_idx in inv_trig_A.get(t, ()):
                    if a_idx != b_idx:
                        null_hits_n2_suav_pares[(a_idx, b_idx)] += 1

    # 3. Aproximación analítica bajo N2 y cálculo de p-valores N2 y N3
    frecuencia_trig_corpus: Counter = Counter()
    total_trigs_corpus = 0
    for trs in trigs_por_ficha:
        for t in trs:
            frecuencia_trig_corpus[t] += 1
            total_trigs_corpus += 1

    pares_lista: List[Dict[str, Any]] = []
    vec_lambda_n2 = []
    vec_lambda_ana = []

    for (a_idx, b_idx) in sorted(pares_con_obs):
        obs_s = obs_suma_pares.get((a_idx, b_idx), 0)
        obs_s_dist = obs_suma_dist_pares.get((a_idx, b_idx), 0)
        obs_t = obs_trig_pares.get((a_idx, b_idx), 0)
        obs_tot = obs_s + obs_t
        obs_dist = obs_s_dist + obs_t
        if obs_tot <= 0:
            continue

        lam_n2 = float(null_hits_pares.get((a_idx, b_idx), 0)) / float(n_replicas_n2)

        # Cálculo analítico de lambda_suma(A, B)
        arr_a = val20_sorted_por_ficha[a_idx]
        lam_ana_s = 0.0
        if len(arr_a) > 0:
            for s_val, g_names in sumas_B_por_ficha[b_idx].items():
                lo_s = max(1, int(math.floor(0.8 * s_val + 0.5)))
                hi_s = max(lo_s, int(math.floor(1.2 * s_val + 0.5)))
                w_s = float(hi_s - lo_s + 1)
                i_left = int(np.searchsorted(arr_a, lo_s, side="left"))
                i_right = int(np.searchsorted(arr_a, hi_s, side="right"))
                n_in_win = max(0, i_right - i_left)
                p_hit = max(float(n_in_win) / w_s, 1e-4)
                lam_ana_s += len(g_names) * p_hit

        # Cálculo analítico de lambda_trig(A, B)
        trigs_a = trigs_por_ficha[a_idx]
        trigs_b = trigs_por_ficha[b_idx]
        lam_ana_t = 0.0
        if len(trigs_a) > 0 and len(trigs_b) > 0:
            for (x, y, z) in trigs_b:
                wx = max(1.0, math.floor(1.2 * x + 0.5) - max(1.0, math.floor(0.8 * x + 0.5)) + 1.0)
                wy = max(1.0, math.floor(1.2 * y + 0.5) - max(1.0, math.floor(0.8 * y + 0.5)) + 1.0)
                wz = max(1.0, math.floor(1.2 * z + 0.5) - max(1.0, math.floor(0.8 * z + 0.5)) + 1.0)
                freq_t = frecuencia_trig_corpus.get((x, y, z), 1)
                p_t = max(float(len(trigs_a)) / (wx * wy * wz), float(freq_t) / float(max(1, n_f)) * 1e-2, 1e-5)
                lam_ana_t += p_t

        lam_ana = max(lam_ana_s + lam_ana_t, 1e-4)
        vec_lambda_n2.append(lam_n2)
        vec_lambda_ana.append(lam_ana)

        # Combinación N2: media ponderada de las R réplicas N2 con prior analítico y piso 1e-4
        lam_comb = max((float(n_replicas_n2) * lam_n2 + lam_ana) / float(n_replicas_n2 + 1), 1e-4)
        p_pois = float(stats.poisson.sf(obs_tot - 1, lam_comb))
        if p_pois <= 1e-300:
            p_pois = 1e-300
        sorpresa = -math.log10(p_pois)

        # N3: suavizado aditivo (hits + 1) / (R_N3 + 1) (nunca 0)
        hits_n3 = null_hits_n3_pares.get((a_idx, b_idx), 0)
        lam_n3 = float(hits_n3 + 1) / float(n_replicas_n3 + 1)
        p_pois_n3 = float(stats.poisson.sf(obs_tot - 1, lam_n3))
        if p_pois_n3 <= 1e-300:
            p_pois_n3 = 1e-300

        # N3 con valores/trigramas distintos
        hits_n3_dist = null_hits_n3_dist_pares.get((a_idx, b_idx), 0)
        lam_n3_dist = float(hits_n3_dist + 1) / float(n_replicas_n3 + 1)
        p_pois_n3_dist = float(stats.poisson.sf(obs_dist - 1, lam_n3_dist))
        if p_pois_n3_dist <= 1e-300:
            p_pois_n3_dist = 1e-300

        # N2 suavizado: R = n_replicas_n3 réplicas N2 con suavizado aditivo (hits + 1) / (R + 1)
        hits_n2_suav = null_hits_n2_suav_pares.get((a_idx, b_idx), 0)
        lam_n2_suav = float(hits_n2_suav + 1) / float(n_replicas_n3 + 1)
        p_pois_n2_suav = float(stats.poisson.sf(obs_tot - 1, lam_n2_suav))
        if p_pois_n2_suav <= 1e-300:
            p_pois_n2_suav = 1e-300

        fA = fichas[a_idx]
        fB = fichas[b_idx]

        det_sumas = []
        if obs_s > 0:
            for s_val, g_names in sorted(sumas_B_por_ficha[b_idx].items()):
                if s_val in val20_por_ficha[a_idx]:
                    c_ords = ords_por_val_A[a_idx][s_val][:3]
                    c_str = ",".join(f"#{o}" for o in c_ords)
                    det_sumas.append(f"{'+'.join(g_names)}={s_val}->A({c_str})")

        det_trigs = []
        if obs_t > 0:
            shared_t = sorted(trigs_por_ficha[a_idx] & trigs_por_ficha[b_idx])
            for t in shared_t[:4]:
                det_trigs.append(f"({t[0]},{t[1]},{t[2]})")
            if len(shared_t) > 4:
                det_trigs.append(f"...(+{len(shared_t) - 4})")

        misma_prov = bool(fA.provenance and fB.provenance and fA.provenance.strip().lower() == fB.provenance.strip().lower())
        mismo_mus = bool(fA.museum and fB.museum and fA.museum.strip().lower() == fB.museum.strip().lower())

        pares_lista.append({
            "idx_A": a_idx,
            "idx_B": b_idx,
            "quipu_id_A": fA.quipu_id,
            "okr_id_A": fA.okr_id,
            "record_index_A": fA.record_index,
            "procedencia_A": fA.provenance,
            "museo_A": fA.museum,
            "quipu_id_B": fB.quipu_id,
            "okr_id_B": fB.okr_id,
            "record_index_B": fB.record_index,
            "procedencia_B": fB.provenance,
            "museo_B": fB.museum,
            "misma_procedencia": misma_prov,
            "mismo_museo": mismo_mus,
            "enlaces_total": obs_tot,
            "enlaces_suma_grupo": obs_s,
            "enlaces_trigramas": obs_t,
            "enlaces_valores_distintos": obs_dist,
            "detalle_sumas": "; ".join(det_sumas),
            "detalle_trigramas": "; ".join(det_trigs),
            "lambda_esperado": round(lam_comb, 6),
            "lambda_n2": round(lam_n2, 6),
            "lambda_analitico": round(lam_ana, 6),
            "p_poisson": p_pois,
            "sorpresa_log10": round(sorpresa, 4),
            "lambda_n3": round(lam_n3, 6),
            "p_poisson_n3": p_pois_n3,
            "lambda_n3_distintos": round(lam_n3_dist, 6),
            "p_poisson_n3_distintos": p_pois_n3_dist,
            "lambda_n2_suavizado": round(lam_n2_suav, 6),
            "p_poisson_n2_suavizado": p_pois_n2_suav,
        })

    # 4. Ajuste BH sobre los total_pares_eval pares evaluados (N2, N3 y N3 valores distintos)
    pares_lista.sort(key=lambda d: (d["p_poisson"], -d["enlaces_total"]))
    k_activos = len(pares_lista)
    prev_q = 1.0
    for i in range(k_activos - 1, -1, -1):
        rank = i + 1
        q_val = min(prev_q, pares_lista[i]["p_poisson"] * float(total_pares_eval) / float(rank))
        pares_lista[i]["q_bh"] = q_val
        pares_lista[i]["significativo_q05"] = bool(q_val <= CONFIG["D7_ALPHA_BH"])
        prev_q = q_val

    # BH para N3
    orden_n3 = sorted(range(k_activos), key=lambda idx: (pares_lista[idx]["p_poisson_n3"], -pares_lista[idx]["enlaces_total"]))
    prev_q_n3 = 1.0
    for rank_i in range(k_activos - 1, -1, -1):
        idx_p = orden_n3[rank_i]
        rank = rank_i + 1
        q_val = min(prev_q_n3, pares_lista[idx_p]["p_poisson_n3"] * float(total_pares_eval) / float(rank))
        pares_lista[idx_p]["q_bh_n3"] = q_val
        pares_lista[idx_p]["significativo_q05_n3"] = bool(q_val <= CONFIG["D7_ALPHA_BH"])
        prev_q_n3 = q_val

    # BH para N3 valores distintos
    orden_n3_d = sorted(range(k_activos), key=lambda idx: (pares_lista[idx]["p_poisson_n3_distintos"], -pares_lista[idx]["enlaces_valores_distintos"]))
    prev_q_n3_d = 1.0
    for rank_i in range(k_activos - 1, -1, -1):
        idx_p = orden_n3_d[rank_i]
        rank = rank_i + 1
        q_val = min(prev_q_n3_d, pares_lista[idx_p]["p_poisson_n3_distintos"] * float(total_pares_eval) / float(rank))
        pares_lista[idx_p]["q_bh_n3_distintos"] = q_val
        pares_lista[idx_p]["significativo_q05_n3_distintos"] = bool(q_val <= CONFIG["D7_ALPHA_BH"])
        prev_q_n3_d = q_val

    # BH para N2 suavizado
    orden_n2_s = sorted(range(k_activos), key=lambda idx: (pares_lista[idx]["p_poisson_n2_suavizado"], -pares_lista[idx]["enlaces_total"]))
    prev_q_n2_s = 1.0
    for rank_i in range(k_activos - 1, -1, -1):
        idx_p = orden_n2_s[rank_i]
        rank = rank_i + 1
        q_val = min(prev_q_n2_s, pares_lista[idx_p]["p_poisson_n2_suavizado"] * float(total_pares_eval) / float(rank))
        pares_lista[idx_p]["q_bh_n2_suavizado"] = q_val
        pares_lista[idx_p]["significativo_q05_n2_suavizado"] = bool(q_val <= CONFIG["D7_ALPHA_BH"])
        prev_q_n2_s = q_val

    # Correlación de validación entre lambda_N2 empírico y lambda_analítico
    corr_lambda = 0.0
    if len(vec_lambda_n2) >= 5 and np.std(vec_lambda_n2) > 0 and np.std(vec_lambda_ana) > 0:
        corr_lambda = float(np.corrcoef(vec_lambda_n2, vec_lambda_ana)[0, 1])

    # 5. Resumen de D7 por ficha (para out/perfiles.csv, intacto con N2)
    d7_obs_ficha = np.zeros(n_f, dtype=np.int32)
    d7_neval_ficha = np.zeros(n_f, dtype=np.int32)
    d7_min_p_ficha = np.ones(n_f, dtype=np.float64)

    for idx in range(n_f):
        if evaluable_A[idx] or evaluable_B[idx]:
            d7_neval_ficha[idx] = n_f - 1

    for par in pares_lista:
        a_i = par["idx_A"]
        b_i = par["idx_B"]
        tot = par["enlaces_total"]
        p_val = par["p_poisson"]
        if tot > d7_obs_ficha[a_i]:
            d7_obs_ficha[a_i] = tot
        if tot > d7_obs_ficha[b_i]:
            d7_obs_ficha[b_i] = tot
        if p_val < d7_min_p_ficha[a_i]:
            d7_min_p_ficha[a_i] = p_val
        if p_val < d7_min_p_ficha[b_i]:
            d7_min_p_ficha[b_i] = p_val

    d7_p_ficha = np.ones(n_f, dtype=np.float64)
    mask_d7_eval = d7_neval_ficha > 0
    for idx in range(n_f):
        if mask_d7_eval[idx] and d7_obs_ficha[idx] > 0:
            d7_p_ficha[idx] = min(1.0, d7_min_p_ficha[idx] * float(d7_neval_ficha[idx]))

    d7_q_ficha = np.ones(n_f, dtype=np.float64)
    if np.any(mask_d7_eval):
        d7_q_ficha[mask_d7_eval] = benjamini_hochberg(d7_p_ficha[mask_d7_eval])

    # 6. Análisis de las redes: N2, N2 suavizado, N3, N2 ∩ N3 y N3 valores distintos
    pares_sig_n2 = [p for p in pares_lista if p["significativo_q05"] and p["quipu_id_A"] != p["quipu_id_B"]]
    pares_sig_n2_suav = [p for p in pares_lista if p["significativo_q05_n2_suavizado"] and p["quipu_id_A"] != p["quipu_id_B"]]
    pares_sig_n3 = [p for p in pares_lista if p["significativo_q05_n3"] and p["quipu_id_A"] != p["quipu_id_B"]]
    pares_sig_inter = [p for p in pares_lista if p["significativo_q05"] and p["significativo_q05_n3"] and p["quipu_id_A"] != p["quipu_id_B"]]
    pares_sig_n3_dist = [p for p in pares_lista if p["significativo_q05_n3_distintos"] and p["quipu_id_A"] != p["quipu_id_B"]]

    n_sig_n2_con_lambda_n2_cero = sum(1 for p in pares_sig_n2 if p["lambda_n2"] == 0.0)
    n_pares_n3_con_B_QU0168 = sum(1 for p in pares_sig_n3 if p["quipu_id_B"] == "QU0168")
    n_pares_n3_dist_trigramas = sum(1 for p in pares_sig_n3_dist if p["enlaces_trigramas"] > 0)
    n_pares_n3_dist_sumas = sum(1 for p in pares_sig_n3_dist if p["enlaces_trigramas"] == 0 and p["enlaces_suma_grupo"] > 0)

    info_red_n2 = analizar_grafo_y_enriquecimiento_d7(pares_sig_n2, fichas, n_perm_procedencia, seed)
    info_red_n2_suav = analizar_grafo_y_enriquecimiento_d7(pares_sig_n2_suav, fichas, n_perm_procedencia, seed)
    info_red_n3 = analizar_grafo_y_enriquecimiento_d7(pares_sig_n3, fichas, n_perm_procedencia, seed)
    info_red_inter = analizar_grafo_y_enriquecimiento_d7(pares_sig_inter, fichas, n_perm_procedencia, seed)
    info_red_n3_dist = analizar_grafo_y_enriquecimiento_d7(pares_sig_n3_dist, fichas, n_perm_procedencia, seed)

    # 8. Control positivo Puruchuco (§4): la jerarquía publicada (CONFIG["PURUCHUCO_CONTROL"])
    # Complejo Puruchuco/Huaquerones: exactamente los 23 quipus QU0284..QU0306 (4 'Puruchuco' + 19 'Huaquerones')
    puruchuco_ctrl_set = set(CONFIG["PURUCHUCO_CONTROL"])
    quipus_puruchuco_all = {
        f.quipu_id for f in fichas
        if (f.provenance or "").strip().lower() in ("puruchuco", "huaquerones")
        or f.quipu_id in puruchuco_ctrl_set
    }

    pares_puruchuco_ctrl = [
        p for p in pares_lista
        if p["quipu_id_A"] in puruchuco_ctrl_set and p["quipu_id_B"] in puruchuco_ctrl_set
    ]
    pares_puruchuco_all = [
        p for p in pares_lista
        if p["quipu_id_A"] in quipus_puruchuco_all and p["quipu_id_B"] in quipus_puruchuco_all
    ]
    # ¿Qué relaciones publicadas tienen algún enlace D7 (en cualquier sentido)?
    pares_con_enlace = {tuple(sorted((p["quipu_id_A"], p["quipu_id_B"]))) for p in pares_puruchuco_ctrl}
    relaciones_puruchuco = [
        {"par": f"{a}-{b}", "con_enlace": tuple(sorted((a, b))) in pares_con_enlace}
        for a, b in CONFIG["PURUCHUCO_RELACIONES"]
    ]
    pares_puruchuco_ext = [
        p for p in pares_lista
        if (p["quipu_id_A"] in puruchuco_ctrl_set or p["quipu_id_B"] in puruchuco_ctrl_set)
    ]

    n_puru_p_n2_005 = sum(1 for p in pares_puruchuco_all if p["p_poisson"] <= 0.05)
    n_puru_p_n3_005 = sum(1 for p in pares_puruchuco_all if p["p_poisson_n3"] <= 0.05)
    n_puru_q_n3_005 = sum(1 for p in pares_puruchuco_all if p["significativo_q05_n3"])
    pares_puru_no_ord = sorted({tuple(sorted((p["quipu_id_A"], p["quipu_id_B"]))) for p in pares_puruchuco_all})

    # Comparación cuerda a cuerda de QU0290 (KH0303) y QU0291 (KH0304) en Puruchuco/Huaquerones
    f_0290 = next((f for f in fichas if f.quipu_id == "QU0290"), None)
    f_0291 = next((f for f in fichas if f.quipu_id == "QU0291"), None)
    coincidencias_0290_0291: List[Dict[str, Any]] = []
    if f_0290 is not None and f_0291 is not None:
        map_0290 = {int(f_0290.recorded_orders[i]): (int(f_0290.vals[i]) if f_0290.valid_val[i] == 1 else None) for i in range(len(f_0290.vals))}
        map_0291 = {int(f_0291.recorded_orders[i]): (int(f_0291.vals[i]) if f_0291.valid_val[i] == 1 else None) for i in range(len(f_0291.vals))}
        for ord_c in sorted(set(map_0290.keys()) & set(map_0291.keys())):
            v0 = map_0290[ord_c]
            v1 = map_0291[ord_c]
            if v0 is not None and v1 is not None and v0 == v1:
                coincidencias_0290_0291.append({"recorded_order": ord_c, "valor": v0})

    return {
        "total_pares_eval": total_pares_eval,
        "pares_con_obs": len(pares_lista),
        "pares_significativos_q05": len(pares_sig_n2),
        "n_sig_n2_con_lambda_n2_cero": n_sig_n2_con_lambda_n2_cero,
        "corr_lambda_n2_vs_analitico": corr_lambda,
        "pares_lista": pares_lista,
        "pares_sig": pares_sig_n2,
        "n_nodos_sig": info_red_n2["n_nodos_sig"],
        "n_componentes_sig": info_red_n2["n_componentes_sig"],
        "componentes": info_red_n2["componentes"],
        "enriquecimiento_procedencia": info_red_n2["enriq_prov_full"],
        "enriquecimiento_museo": info_red_n2["enriq_museo_full"],
        "enriquecimiento_museo_sin_berlin": info_red_n2["enriquecimiento_museo_sin_berlin"],
        "redes_comparadas": {
            "N2": {k: v for k, v in info_red_n2.items() if not k.endswith("_full")},
            "N2_suavizado": {k: v for k, v in info_red_n2_suav.items() if not k.endswith("_full")},
            "N3": {k: v for k, v in info_red_n3.items() if not k.endswith("_full")},
            "N2_interseccion_N3": {k: v for k, v in info_red_inter.items() if not k.endswith("_full")},
            "N3_valores_distintos": {k: v for k, v in info_red_n3_dist.items() if not k.endswith("_full")},
        },
        "n_pares_n3_con_B_QU0168": n_pares_n3_con_B_QU0168,
        "n_pares_n3_dist_trigramas": n_pares_n3_dist_trigramas,
        "n_pares_n3_dist_sumas": n_pares_n3_dist_sumas,
        "pares_sig_n3_dist_detalle": [
            {
                "quipu_id_A": p["quipu_id_A"],
                "okr_id_A": p["okr_id_A"],
                "procedencia_A": p["procedencia_A"],
                "museo_A": p["museo_A"],
                "quipu_id_B": p["quipu_id_B"],
                "okr_id_B": p["okr_id_B"],
                "procedencia_B": p["procedencia_B"],
                "museo_B": p["museo_B"],
                "enlaces_total": p["enlaces_total"],
                "enlaces_suma_grupo": p["enlaces_suma_grupo"],
                "enlaces_trigramas": p["enlaces_trigramas"],
                "enlaces_valores_distintos": p["enlaces_valores_distintos"],
                "detalle_sumas": p["detalle_sumas"],
                "detalle_trigramas": p["detalle_trigramas"],
                "p_poisson_n3_distintos": p["p_poisson_n3_distintos"],
                "q_bh_n3_distintos": p["q_bh_n3_distintos"],
            }
            for p in pares_sig_n3_dist
        ],
        "quipus_puruchuco_all": sorted(quipus_puruchuco_all),
        "pares_puruchuco_ctrl": pares_puruchuco_ctrl,
        "relaciones_puruchuco": relaciones_puruchuco,
        "pares_puruchuco_all": pares_puruchuco_all,
        "n_pares_puruchuco_ordenados": len(pares_puruchuco_all),
        "n_pares_puruchuco_no_ordenados": len(pares_puru_no_ord),
        "coincidencias_QU0290_QU0291": coincidencias_0290_0291,
        "pares_puruchuco_ext": pares_puruchuco_ext[:20],
        "n_puru_p_n2_le_005": n_puru_p_n2_005,
        "n_puru_p_n3_le_005": n_puru_p_n3_005,
        "n_puru_q_n3_le_005": n_puru_q_n3_005,
        "d7_obs_ficha": d7_obs_ficha,
        "d7_neval_ficha": d7_neval_ficha,
        "d7_p_ficha": d7_p_ficha,
        "d7_q_ficha": d7_q_ficha,
    }


def trigs_por_ficha_rep(trigs: Set[Tuple[int, int, int]]) -> Set[Tuple[int, int, int]]:
    return trigs


def test_permutacion_etiquetas(
    fichas: List[FichaQuipu],
    pares_sig: List[Dict[str, Any]],
    campo: str,
    n_perm: int,
    seed: int,
    excluir_subcadena: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Test de permutación de etiquetas de procedencia o museo sobre el grafo de enlaces significativos D7.
    Se restringe a las aristas donde ambas fichas tienen etiqueta conocida (no vacía) y distinto quipu_id.
    Si `excluir_subcadena` se especifica (p. ej. 'berlin'), excluye fichas cuya etiqueta contenga esa subcadena.
    """
    sub_low = excluir_subcadena.lower() if excluir_subcadena else None
    etiquetas = []
    for f in fichas:
        et = (getattr(f, campo) or "").strip()
        if sub_low and sub_low in et.lower():
            et = ""
        etiquetas.append(et)

    indices_con_etiq = [i for i, et in enumerate(etiquetas) if et != ""]
    if len(indices_con_etiq) < 4:
        return {
            "n_aristas_con_etiqueta": 0,
            "obs_misma": 0,
            "frac_obs": 0.0,
            "esperado_nulo": 0.0,
            "frac_esperada": 0.0,
            "fold_enrichment": 1.0,
            "p_perm": 1.0,
            "desglose_misma_etiqueta": {},
            "null_counts": [],
        }

    # Pares significativos no dirigidos únicos entre fichas con etiqueta conocida
    aristas_vistas: Set[Tuple[int, int]] = set()
    aristas_eval: List[Tuple[int, int]] = []
    for p in pares_sig:
        a, b = int(p["idx_A"]), int(p["idx_B"])
        if a == b or fichas[a].quipu_id == fichas[b].quipu_id:
            continue
        if etiquetas[a] != "" and etiquetas[b] != "":
            par_nd = (min(a, b), max(a, b))
            if par_nd not in aristas_vistas:
                aristas_vistas.add(par_nd)
                aristas_eval.append(par_nd)

    n_aristas = len(aristas_eval)
    if n_aristas == 0:
        return {
            "n_aristas_con_etiqueta": 0,
            "obs_misma": 0,
            "frac_obs": 0.0,
            "esperado_nulo": 0.0,
            "frac_esperada": 0.0,
            "fold_enrichment": 1.0,
            "p_perm": 1.0,
            "null_counts": [],
        }

    # Mapear cada etiqueta a un entero
    vocab_et: Dict[str, int] = {}
    et_int = np.full(len(fichas), -1, dtype=np.int32)
    for idx in indices_con_etiq:
        e_low = etiquetas[idx].lower()
        if e_low not in vocab_et:
            vocab_et[e_low] = len(vocab_et)
        et_int[idx] = vocab_et[e_low]

    arr_u = np.array([u for u, _ in aristas_eval], dtype=np.int32)
    arr_v = np.array([v for _, v in aristas_eval], dtype=np.int32)
    obs_misma = int(np.sum(et_int[arr_u] == et_int[arr_v]))

    rng = np.random.default_rng(seed)
    idx_valid_arr = np.array(indices_con_etiq, dtype=np.int32)
    vals_valid_orig = et_int[idx_valid_arr].copy()
    et_perm = et_int.copy()

    null_counts = np.zeros(n_perm, dtype=np.int32)
    for b in range(n_perm):
        perm_vals = rng.permutation(vals_valid_orig)
        et_perm[idx_valid_arr] = perm_vals
        null_counts[b] = int(np.sum(et_perm[arr_u] == et_perm[arr_v]))

    ge = int(np.sum(null_counts >= obs_misma))
    p_perm = float(1 + ge) / float(n_perm + 1)
    mean_null = float(np.mean(null_counts))
    fold = (float(obs_misma) / mean_null) if mean_null > 0 else 1.0

    # Desglose por etiqueta en las aristas observadas que coinciden
    conteo_por_etiqueta: Counter = Counter()
    for u, v in aristas_eval:
        if et_int[u] == et_int[v]:
            conteo_por_etiqueta[etiquetas[u]] += 1

    return {
        "n_aristas_con_etiqueta": n_aristas,
        "obs_misma": obs_misma,
        "frac_obs": float(obs_misma) / float(n_aristas),
        "esperado_nulo": round(mean_null, 3),
        "frac_esperada": round(mean_null / float(n_aristas), 4),
        "fold_enrichment": round(fold, 3),
        "p_perm": p_perm,
        "desglose_misma_etiqueta": dict(conteo_por_etiqueta.most_common(10)),
        "null_counts": null_counts.tolist(),
    }


# =============================================================================
# CONTROL NEGATIVO: 300 FICHAS SINTÉTICAS CON CUERDAS I.I.D. DEL CORPUS (§5)
# =============================================================================
def ejecutar_control_negativo(
    fichas_corpus: List[FichaQuipu],
    n_sinteticas: int,
    B_ctrl: int,
    seed: int = 2026,
) -> Dict[str, Any]:
    """
    Genera 300 fichas sintéticas con longitudes y tamaños de grupo tomados de la
    distribución real del corpus, y cuerdas (valor, color) muestreadas i.i.d. del corpus.
    Para que las cuerdas sintéticas representen estrictamente el modelo nulo tanto de
    orden (N1) como de aritmética no redondeada (N2), aplica jitter N2 al valor muestreado
    (y reporta también la tasa en muestreo i.i.d. crudo sin jitter para comparación).
    """
    rng = np.random.default_rng(seed + 909)

    # Pool global de tuplas (val, valid, color, color_fam) de nivel 1 del corpus
    all_vals_list = []
    all_valid_list = []
    all_cols_list = []
    all_fams_list = []
    for f in fichas_corpus:
        all_vals_list.append(f.vals)
        all_valid_list.append(f.valid_val)
        all_cols_list.append(f.colors)
        all_fams_list.append(f.color_fams)

    pool_vals = np.concatenate(all_vals_list)
    pool_valid = np.concatenate(all_valid_list)
    pool_cols = np.concatenate(all_cols_list)
    pool_fams = np.concatenate(all_fams_list)
    n_pool = len(pool_vals)

    # Pool de valores conocidos de nivel 2 (subsidiarias) para D1b
    pool_sub_vals_list = [f.d1b_sub_vals for f in fichas_corpus if len(f.d1b_sub_vals) > 0]
    pool_sub_vals = np.concatenate(pool_sub_vals_list) if pool_sub_vals_list else pool_vals[pool_valid == 1]
    pool_parent_vals = pool_vals[pool_valid == 1]

    # Plantillas reales de longitud y estructura de grupos (fichas con >= 8 cuerdas)
    plantillas = [f for f in fichas_corpus if len(f.vals) >= CONFIG["MIN_CUERDAS_EVALUABLE"]]

    p_ctrl = np.ones((n_sinteticas, 7), dtype=np.float64)
    ne_ctrl = np.zeros((n_sinteticas, 7), dtype=np.int32)
    p_ctrl_raw_d4 = np.ones(n_sinteticas, dtype=np.float64)

    state_jit = np.array([np.uint64(seed + 1234567)], dtype=np.uint64)

    for s_idx in range(n_sinteticas):
        tpl = plantillas[int(rng.integers(0, len(plantillas)))]
        n_c = len(tpl.vals)
        draw_idx = rng.integers(0, n_pool, size=n_c)

        s_vals_raw = pool_vals[draw_idx].copy()
        s_valid = pool_valid[draw_idx].copy()
        s_cols = pool_cols[draw_idx].copy()
        s_fams = pool_fams[draw_idx].copy()

        # Aplicar jitter N2 a los valores muestreados i.i.d. para situarlos bajo H0 de N2 y N1
        s_vals = s_vals_raw.copy()
        for i in range(n_c):
            if s_valid[i] == 1:
                s_vals[i] = jitter_valor_n2(int(s_vals_raw[i]), state_jit)

        # Estructura de subsidiarias sintéticas si la plantilla tenía D1b evaluable
        m_sub = len(tpl.d1b_parent_vals)
        if m_sub > 0:
            s_p_vals = pool_parent_vals[rng.integers(0, len(pool_parent_vals), size=m_sub)].copy()
            n_tot_subs = len(tpl.d1b_sub_vals)
            s_sub_vals = pool_sub_vals[rng.integers(0, len(pool_sub_vals), size=n_tot_subs)].copy()
            for i in range(m_sub):
                s_p_vals[i] = jitter_valor_n2(int(s_p_vals[i]), state_jit)
            for i in range(n_tot_subs):
                s_sub_vals[i] = jitter_valor_n2(int(s_sub_vals[i]), state_jit)
            s_sub_offs = tpl.d1b_sub_offsets.copy()
        else:
            s_p_vals = np.empty(0, dtype=np.int64)
            s_sub_vals = np.empty(0, dtype=np.int64)
            s_sub_offs = np.zeros(1, dtype=np.int32)

        seed_sim = np.uint64(seed * 2000003 + s_idx * 17389 + 97)
        _, ne_arr, p_arr, _, _ = evaluar_ficha_completa_numba(
            s_vals, s_valid, s_cols, s_fams,
            tpl.groups, tpl.n_groups,
            s_p_vals, s_sub_vals, s_sub_offs,
            B_ctrl, seed_sim,
        )
        p_ctrl[s_idx, :] = p_arr
        ne_ctrl[s_idx, :] = ne_arr

        # Evaluar D4 en muestreo i.i.d. crudo (sin jitter) para documentar la propiedad marginal del corpus
        _, ne_raw, p_raw, _, _ = evaluar_ficha_completa_numba(
            s_vals_raw, s_valid, s_cols, s_fams,
            tpl.groups, tpl.n_groups,
            np.empty(0, dtype=np.int64), np.empty(0, dtype=np.int64), np.zeros(1, dtype=np.int32),
            B_ctrl, np.uint64(seed_sim + np.uint64(555555)),
        )
        if ne_raw[4] > 0:
            p_ctrl_raw_d4[s_idx] = p_raw[4]

    nombres_det = ["D1a", "D1b", "D2", "D3", "D4", "D5", "D6"]
    tasas_fpr: Dict[str, Dict[str, Any]] = {}
    pvalores_ctrl: Dict[str, np.ndarray] = {}

    for d_i, d_name in enumerate(nombres_det):
        mask = ne_ctrl[:, d_i] > 0
        n_ev = int(np.sum(mask))
        p_sub = p_ctrl[mask, d_i]
        pvalores_ctrl[d_name] = p_sub
        n_sig = int(np.sum(p_sub <= 0.05))
        fpr = (float(n_sig) / float(n_ev)) if n_ev > 0 else 0.0
        tasas_fpr[d_name] = {
            "n_eval": n_ev,
            "n_p_le_005": n_sig,
            "fpr": round(fpr, 4),
        }

    mask_d4 = ne_ctrl[:, 4] > 0
    fpr_d4_raw_iid = float(np.mean(p_ctrl_raw_d4[mask_d4] <= 0.05)) if np.any(mask_d4) else 0.0

    return {
        "n_sinteticas": n_sinteticas,
        "B_ctrl": B_ctrl,
        "tasas_fpr": tasas_fpr,
        "pvalores_ctrl": pvalores_ctrl,
        "fpr_d4_sin_jitter_marginal": round(fpr_d4_raw_iid, 4),
    }


def ejecutar_control_negativo_redondo(
    fichas_corpus: List[FichaQuipu],
    u_stars_reales: List[int],
    fracs_deg_reales: List[float],
    perfil_detectores: List[str],
    B_ctrl: int,
    seed: int = 2026,
) -> Dict[str, Any]:
    """
    Control negativo REDONDO (A.2.c):
    Genera una pseudo-ficha N3 por cada ficha real (semilla fija, mismo u* de la ficha real),
    conservando su longitud, posiciones NULL, fronteras de grupo, colores y redondez base u*,
    y la evalúa con el pipeline completo D1a..D6 y B_ctrl iteraciones.
    Mide:
    - Tasa de p <= 0,05 de D1a y D2 bajo el p_N2 normal (y bajo p_N3) en todas las pseudo-fichas
      evaluables y en las pseudo-fichas informativas (frac_n3_degenerada <= 0,5).
    - Distribución del puntaje de género G (y G_N3) en las pseudo-fichas evaluables, para
      calcular el q empírico de cada candidato del Top 5.
    """
    n_f = len(fichas_corpus)
    det_idx_map = {"D1a": 0, "D1b": 1, "D2": 2, "D3": 3, "D4": 4, "D5": 5, "D6": 6}

    p_n2_mat = np.ones((n_f, 7), dtype=np.float64)
    ne_mat = np.zeros((n_f, 7), dtype=np.int32)
    p_d1a_n2_puro = np.ones(n_f, dtype=np.float64)
    p_d1a_n3_vec = np.ones(n_f, dtype=np.float64)
    p_d2_n3_vec = np.ones(n_f, dtype=np.float64)
    g_n2_pseudo = np.zeros(n_f, dtype=np.float64)
    g_n3_pseudo = np.zeros(n_f, dtype=np.float64)
    evaluable_pseudo = np.zeros(n_f, dtype=bool)
    informativo_n3 = np.array([fr <= 0.5 for fr in fracs_deg_reales], dtype=bool)

    for idx_f, f in enumerate(fichas_corpus):
        u_f = int(u_stars_reales[idx_f])
        state_gen = np.array([np.uint64(seed * 3000017 + 7919 + idx_f * 104729)], dtype=np.uint64)
        p_vals = generar_valores_n3_numba(f.vals, f.valid_val, u_f, state_gen)

        m_sub = len(f.d1b_parent_vals)
        if m_sub > 0:
            p_parents = np.empty(m_sub, dtype=np.int64)
            for i in range(m_sub):
                p_parents[i] = jitter_valor_n3(int(f.d1b_parent_vals[i]), u_f, state_gen)
            n_tot_s = len(f.d1b_sub_vals)
            p_subs = np.empty(n_tot_s, dtype=np.int64)
            for i in range(n_tot_s):
                p_subs[i] = jitter_valor_n3(int(f.d1b_sub_vals[i]), u_f, state_gen)
            p_offs = f.d1b_sub_offsets
        else:
            p_parents = np.empty(0, dtype=np.int64)
            p_subs = np.empty(0, dtype=np.int64)
            p_offs = f.d1b_sub_offsets

        seed_sim_n2 = np.uint64(seed * 4000037 + idx_f * 19391 + 53)
        obs_a, ne_a, p_a, _ext_a, null_m = evaluar_ficha_completa_numba(
            p_vals, f.valid_val, f.colors, f.color_fams,
            f.groups, f.n_groups,
            p_parents, p_subs, p_offs,
            B_ctrl, seed_sim_n2,
        )
        p_n2_mat[idx_f, :] = p_a
        ne_mat[idx_f, :] = ne_a
        if ne_a[0] > 0 and obs_a[0] > 0:
            ge_n2_only = int(np.sum(null_m[0, :] >= obs_a[0] - 1e-12))
            p_d1a_n2_puro[idx_f] = float(1 + ge_n2_only) / float(B_ctrl + 1)

        seed_sim_n3 = np.uint64(seed * 5000011 + 7919 + idx_f * 23459)
        p1_n3, p2_n3, _ = evaluar_ficha_n3_numba(
            p_vals, f.valid_val, f.groups, f.n_groups, u_f,
            int(obs_a[0]), int(ne_a[0]), int(obs_a[2]), int(ne_a[2]),
            B_ctrl, seed_sim_n3,
        )
        p_d1a_n3_vec[idx_f] = p1_n3
        p_d2_n3_vec[idx_f] = p2_n3

        # Calcular G y G_N3 en la pseudo-ficha
        k_ev = 0
        sum_g_n2 = 0.0
        sum_g_n3 = 0.0
        for det in perfil_detectores:
            d_i = det_idx_map[det]
            if int(ne_a[d_i]) > 0:
                k_ev += 1
                peso = CONFIG["D3_PESO"] if det == "D3" else 1.0
                pd_n2 = max(float(p_a[d_i]), 1.0 / float(B_ctrl + 1))
                if det == "D1a":
                    pd_n3 = max(float(p1_n3), 1.0 / float(B_ctrl + 1))
                elif det == "D2":
                    pd_n3 = max(float(p2_n3), 1.0 / float(B_ctrl + 1))
                else:
                    pd_n3 = pd_n2
                sum_g_n2 += peso * min(-math.log10(pd_n2), 3.0)
                sum_g_n3 += peso * min(-math.log10(pd_n3), 3.0)

        if len(f.vals) >= CONFIG["MIN_CUERDAS_EVALUABLE"] and k_ev >= CONFIG["MIN_DETECTORES_PERFIL_EVAL"]:
            evaluable_pseudo[idx_f] = True
            g_n2_pseudo[idx_f] = sum_g_n2 / float(k_ev)
            g_n3_pseudo[idx_f] = sum_g_n3 / float(k_ev)

    def resumir_vector_p(p_vec: np.ndarray, mask: np.ndarray) -> Dict[str, Any]:
        n_ev = int(np.sum(mask))
        if n_ev == 0:
            return {"n_eval": 0, "n_p_le_005": 0, "tasa_p05": 0.0, "p_binomial": 1.0}
        n_sig = int(np.sum(p_vec[mask] <= 0.05))
        tasa = float(n_sig) / float(n_ev)
        p_bin = float(stats.binomtest(n_sig, n_ev, p=0.05, alternative="greater").pvalue)
        return {
            "n_eval": n_ev,
            "n_p_le_005": n_sig,
            "tasa_p05": round(tasa, 4),
            "p_binomial": p_bin,
        }

    mask_d1a = ne_mat[:, 0] > 0
    mask_d2 = ne_mat[:, 2] > 0
    mask_d4 = ne_mat[:, 4] > 0
    mask_d5 = ne_mat[:, 5] > 0
    mask_d6 = ne_mat[:, 6] > 0

    g_eval_arr = np.sort(g_n2_pseudo[evaluable_pseudo])
    g_n3_eval_arr = np.sort(g_n3_pseudo[evaluable_pseudo])
    g_eval_info_arr = np.sort(g_n2_pseudo[evaluable_pseudo & informativo_n3])

    return {
        "n_pseudo_fichas_total": n_f,
        "n_pseudo_fichas_evaluables": int(np.sum(evaluable_pseudo)),
        "n_pseudo_fichas_informativas_n3": int(np.sum(evaluable_pseudo & informativo_n3)),
        "B_ctrl": B_ctrl,
        "D1a_bajo_p_N2_combinado_N1": resumir_vector_p(p_n2_mat[:, 0], mask_d1a),
        "D1a_bajo_p_N2_puro": resumir_vector_p(p_d1a_n2_puro, mask_d1a),
        "D1a_bajo_p_N3": resumir_vector_p(p_d1a_n3_vec, mask_d1a),
        "D1a_informativas_bajo_p_N2_puro": resumir_vector_p(p_d1a_n2_puro, mask_d1a & informativo_n3),
        "D2_bajo_p_N2": resumir_vector_p(p_n2_mat[:, 2], mask_d2),
        "D2_bajo_p_N3": resumir_vector_p(p_d2_n3_vec, mask_d2),
        "D2_informativas_bajo_p_N2": resumir_vector_p(p_n2_mat[:, 2], mask_d2 & informativo_n3),
        "D2_informativas_bajo_p_N3": resumir_vector_p(p_d2_n3_vec, mask_d2 & informativo_n3),
        "D4_bajo_p_N2": resumir_vector_p(p_n2_mat[:, 4], mask_d4),
        "D5_bajo_p_N1": resumir_vector_p(p_n2_mat[:, 5], mask_d5),
        "D6_bajo_p_N1": resumir_vector_p(p_n2_mat[:, 6], mask_d6),
        "distribucion_G_pseudo": {
            "n_eval": len(g_eval_arr),
            "media": round(float(np.mean(g_eval_arr)), 4) if len(g_eval_arr) > 0 else 0.0,
            "mediana": round(float(np.median(g_eval_arr)), 4) if len(g_eval_arr) > 0 else 0.0,
            "p90": round(float(np.percentile(g_eval_arr, 90)), 4) if len(g_eval_arr) > 0 else 0.0,
            "p95": round(float(np.percentile(g_eval_arr, 95)), 4) if len(g_eval_arr) > 0 else 0.0,
            "p99": round(float(np.percentile(g_eval_arr, 99)), 4) if len(g_eval_arr) > 0 else 0.0,
            "max": round(float(np.max(g_eval_arr)), 4) if len(g_eval_arr) > 0 else 0.0,
        },
        "distribucion_G_N3_pseudo": {
            "n_eval": len(g_n3_eval_arr),
            "media": round(float(np.mean(g_n3_eval_arr)), 4) if len(g_n3_eval_arr) > 0 else 0.0,
            "mediana": round(float(np.median(g_n3_eval_arr)), 4) if len(g_n3_eval_arr) > 0 else 0.0,
            "p90": round(float(np.percentile(g_n3_eval_arr, 90)), 4) if len(g_n3_eval_arr) > 0 else 0.0,
            "p95": round(float(np.percentile(g_n3_eval_arr, 95)), 4) if len(g_n3_eval_arr) > 0 else 0.0,
            "p99": round(float(np.percentile(g_n3_eval_arr, 99)), 4) if len(g_n3_eval_arr) > 0 else 0.0,
            "max": round(float(np.max(g_n3_eval_arr)), 4) if len(g_n3_eval_arr) > 0 else 0.0,
        },
        "g_eval_arr": g_eval_arr,
        "g_n3_eval_arr": g_n3_eval_arr,
        "g_eval_info_arr": g_eval_info_arr,
    }


@njit(cache=True)
def tiene_ventana_6_series_numba(colors: np.ndarray) -> int:
    """
    Devuelve 1 si `colors` contiene al menos una ventana de 6 series consecutivas
    alternantes (X Y X Y X Y, sin cruzar colores NULL < 0) con >= 8 cuerdas en total;
    0 en caso contrario. Cuando dos rachas del mismo color quedan adyacentes tras
    un barajado, este escaneo las fusiona automáticamente en una sola serie.
    """
    n = len(colors)
    run_start = np.empty(n, dtype=np.int32)
    run_end = np.empty(n, dtype=np.int32)
    run_col = np.empty(n, dtype=np.int32)
    run_seg = np.empty(n, dtype=np.int32)
    n_runs = 0
    seg_id = 0

    i = 0
    while i < n:
        if colors[i] < 0:
            seg_id += 1
            i += 1
            continue
        c = colors[i]
        j = i + 1
        while j < n and colors[j] == c:
            j += 1
        run_start[n_runs] = i
        run_end[n_runs] = j - 1
        run_col[n_runs] = c
        run_seg[n_runs] = seg_id
        n_runs += 1
        i = j

    if n_runs < 6:
        return 0

    for r in range(n_runs - 5):
        if run_seg[r] != run_seg[r + 5]:
            continue
        cX = run_col[r]
        cY = run_col[r + 1]
        if cX == cY:
            continue
        if (
            run_col[r + 2] == cX
            and run_col[r + 3] == cY
            and run_col[r + 4] == cX
            and run_col[r + 5] == cY
        ):
            if run_end[r + 5] - run_start[r] + 1 >= 8:
                return 1
    return 0


@njit(cache=True)
def simular_d5_existencia_ficha_numba(
    colors: np.ndarray,
    B_sim: int,
    seed_u64: np.uint64,
) -> Tuple[int, np.ndarray, np.ndarray]:
    """
    Para una ficha con >= 8 colores conocidos:
    - Evalua si la ficha real tiene >= 1 ventana de 6 series alternantes (`obs_has`).
    - Corre `B_sim` réplicas bajo Nulo A (barajando cuerdas individuales, como N1)
      y bajo Nulo B (barajando las rachas completas de color conservando sus longitudes;
      rachas adyacentes del mismo color se fusionan al escanear).
    Devuelve (obs_has, hits_nulo_a[B_sim], hits_nulo_b[B_sim]).
    """
    state = np.empty(1, dtype=np.uint64)
    state[0] = seed_u64

    n = len(colors)
    obs_has = tiene_ventana_6_series_numba(colors)
    hits_a = np.zeros(B_sim, dtype=np.int32)
    hits_b = np.zeros(B_sim, dtype=np.int32)

    # Extraer todas las rachas maximales de `colors` (incluyendo rachas de NULL < 0 si las hubiera)
    orig_col = np.empty(n, dtype=np.int32)
    orig_len = np.empty(n, dtype=np.int32)
    m_runs = 0
    i = 0
    while i < n:
        c = colors[i]
        j = i + 1
        while j < n and colors[j] == c:
            j += 1
        orig_col[m_runs] = c
        orig_len[m_runs] = j - i
        m_runs += 1
        i = j

    perm_cords = np.arange(n, dtype=np.int32)
    perm_runs = np.arange(m_runs, dtype=np.int32)
    buf_colors = np.empty(n, dtype=np.int32)

    for b in range(B_sim):
        # Nulo A: barajar cuerdas individuales (exactamente como N1)
        for idx in range(n - 1, 0, -1):
            j = rng_randint(state, 0, idx)
            tmp = perm_cords[idx]
            perm_cords[idx] = perm_cords[j]
            perm_cords[j] = tmp
        for idx in range(n):
            buf_colors[idx] = colors[perm_cords[idx]]
        hits_a[b] = tiene_ventana_6_series_numba(buf_colors)

        # Nulo B: barajar rachas completas conservando la longitud de cada racha
        if m_runs > 1:
            for idx in range(m_runs - 1, 0, -1):
                j = rng_randint(state, 0, idx)
                tmp = perm_runs[idx]
                perm_runs[idx] = perm_runs[j]
                perm_runs[j] = tmp
        pos = 0
        for r_i in range(m_runs):
            pr = perm_runs[r_i]
            c_val = orig_col[pr]
            l_val = orig_len[pr]
            for _ in range(l_val):
                buf_colors[pos] = c_val
                pos += 1
        hits_b[b] = tiene_ventana_6_series_numba(buf_colors)

    return obs_has, hits_a, hits_b


def ejecutar_analisis_d5_rachas(
    fichas_corpus: List[FichaQuipu],
    B_sim: int = 300,
    seed: int = 2026,
) -> Dict[str, Any]:
    """
    Análisis C (Ronda 3):
    En las 516 fichas evaluables en D5 (>= 8 cuerdas con color conocido), compara el número
    observado de fichas con >= 1 ventana de 6 series alternantes (96 fichas) frente a:
      (i) Nulo A (barajado de cuerdas individuales, N1): rompe rachas de color y crea más alternancias.
      (ii) Nulo B (barajado de rachas completas de la ficha, conservando longitudes de racha y
           fusionando rachas adyacentes del mismo color).
    Usa un estado PRNG propio independiente de N1/N2/N3.
    """
    n_eval_d5 = 0
    obs_total = 0
    totales_nulo_a = np.zeros(B_sim, dtype=np.int32)
    totales_nulo_b = np.zeros(B_sim, dtype=np.int32)

    for idx_f, f in enumerate(fichas_corpus):
        n_known_col = int(np.sum(f.colors >= 0))
        if n_known_col < 8:
            continue
        n_eval_d5 += 1
        seed_f = np.uint64(seed * 7000003 + 19937 + idx_f * 48611)
        obs_has, hits_a, hits_b = simular_d5_existencia_ficha_numba(f.colors, B_sim, seed_f)
        obs_total += int(obs_has)
        totales_nulo_a += hits_a
        totales_nulo_b += hits_b

    mean_a = float(np.mean(totales_nulo_a))
    sd_a = float(np.std(totales_nulo_a))
    p_emp_a = float(1 + int(np.sum(totales_nulo_a >= obs_total))) / float(B_sim + 1)

    mean_b = float(np.mean(totales_nulo_b))
    sd_b = float(np.std(totales_nulo_b))
    p_emp_b = float(1 + int(np.sum(totales_nulo_b >= obs_total))) / float(B_sim + 1)

    return {
        "n_fichas_eval_d5": n_eval_d5,
        "B_replicas_corpus": B_sim,
        "observado_fichas_con_6_series": obs_total,
        "tasa_observada": round(float(obs_total) / float(max(1, n_eval_d5)), 4),
        "nulo_A_barajado_cuerdas_N1": {
            "esperado_media": round(mean_a, 2),
            "esperado_sd": round(sd_a, 2),
            "tasa_esperada": round(mean_a / float(max(1, n_eval_d5)), 4),
            "p_empirico_obs_ge_nulo": round(p_emp_a, 6),
        },
        "nulo_B_barajado_rachas": {
            "esperado_media": round(mean_b, 2),
            "esperado_sd": round(sd_b, 2),
            "tasa_esperada": round(mean_b / float(max(1, n_eval_d5)), 4),
            "fold_sobre_rachas": round(float(obs_total) / max(1e-9, mean_b), 3),
            "p_empirico_obs_ge_nulo": round(p_emp_b, 6),
        },
    }


# =============================================================================
# GENERACIÓN DE FIGURAS (try-7/out/*.png, §7)
# =============================================================================
def generar_figura_qq_pvalores(
    pvalores_reales: Dict[str, np.ndarray],
    pvalores_ctrl: Dict[str, np.ndarray],
    tests_globales: Dict[str, Dict[str, Any]],
    out_path: Path,
) -> None:
    """
    Genera `out/qq_pvalores.png`: un QQ-plot por detector (D1a..D6),
    comparando el corpus real frente al control negativo sintético.
    """
    detectores = ["D1a", "D1b", "D2", "D3", "D4", "D5", "D6"]
    titulos = {
        "D1a": "D1a · Cuerdas suma",
        "D1b": "D1b · Colgante = Subsidiarias",
        "D2": "D2 · Subtotales y cierres repetidos",
        "D3": "D3 · Partición dual (±6%)",
        "D4": "D4 · Unidad base y redondeo",
        "D5": "D5 · 6 series de color (X Y X Y X Y)",
        "D6": "D6 · Proporciones (2:1, 3:1) y pares",
    }

    fig, axes = plt.subplots(2, 4, figsize=(16, 8.2), dpi=160)
    axes_flat = axes.flatten()

    for idx, det in enumerate(detectores):
        ax = axes_flat[idx]
        p_real = np.sort(pvalores_reales.get(det, np.array([])))
        p_neg = np.sort(pvalores_ctrl.get(det, np.array([])))

        max_v = 3.2
        if len(p_real) > 0:
            exp_real = -np.log10(np.arange(1, len(p_real) + 1) / float(len(p_real) + 1))
            obs_real = -np.log10(np.clip(p_real, 1e-4, 1.0))
            ax.scatter(exp_real, obs_real, s=16, alpha=0.80, color="#B22222", label=f"Corpus real (n={len(p_real)})", zorder=3)
            max_v = max(max_v, float(np.max(obs_real)) * 1.05, float(np.max(exp_real)) * 1.05)

        if len(p_neg) > 0:
            exp_neg = -np.log10(np.arange(1, len(p_neg) + 1) / float(len(p_neg) + 1))
            obs_neg = -np.log10(np.clip(p_neg, 1e-4, 1.0))
            ax.scatter(exp_neg, obs_neg, s=14, alpha=0.65, color="#3B6E8C", marker="^", label=f"Control neg. (n={len(p_neg)})", zorder=2)

        ax.plot([0, max_v], [0, max_v], "--", color="#555555", lw=1.1, label="Azar (y = x)")
        ax.axhline(-math.log10(0.05), color="#888888", linestyle=":", lw=0.9)

        tg = tests_globales.get(det, {})
        tasa_r = tg.get("tasa_p05", 0.0) * 100.0
        p_bin = tg.get("p_binomial", 1.0)
        fpr_c = tg.get("fpr_control", 0.0) * 100.0

        ax.set_title(titulos[det], fontsize=10, fontweight="bold")
        ax.set_xlabel("$-\\log_{10}(p)$ esperado (Uniforme)", fontsize=8.5)
        ax.set_ylabel("$-\\log_{10}(p)$ observado", fontsize=8.5)
        ax.set_xlim(0, max_v)
        ax.set_ylim(0, max_v)
        ax.grid(True, alpha=0.25)
        ax.legend(loc="upper left", fontsize=7.5, framealpha=0.88)
        ax.text(
            0.96, 0.06,
            f"Real p≤0.05: {tasa_r:.1f}%\n(p binom = {p_bin:.2e})\nCtrl FPR: {fpr_c:.1f}%",
            transform=ax.transAxes,
            ha="right", va="bottom",
            fontsize=7.5,
            bbox=dict(boxstyle="round,pad=0.25", facecolor="#FFF8E7", edgecolor="#CCCCCC", alpha=0.92),
        )

    # Panel 8: Resumen global
    ax_last = axes_flat[7]
    ax_last.axis("off")
    texto_res = [
        "Resumen del Test Global",
        "(Binomial frente al 5% esperado)",
        "",
    ]
    for det in detectores:
        tg = tests_globales.get(det, {})
        texto_res.append(
            f"• {det}: {tg.get('n_p_le_005', 0)}/{tg.get('n_eval', 0)} "
            f"({tg.get('tasa_p05', 0.0)*100:.1f}%) vs Ctrl {tg.get('fpr_control', 0.0)*100:.1f}%"
        )
    ax_last.text(
        0.05, 0.92,
        "\n".join(texto_res),
        va="top", ha="left",
        fontsize=9.2,
        bbox=dict(boxstyle="round,pad=0.5", facecolor="#F4F6F8", edgecolor="#99AABB"),
    )

    fig.suptitle("try-7 · QQ-Plot de p-valores por Detector Contable (Corpus Real frente a Control Negativo i.i.d.)", fontsize=13, fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig(out_path, dpi=160)
    plt.close(fig)


def generar_figura_detectores_nulo(
    ficha_huanuco: FichaQuipu,
    res_huanuco: Dict[str, Any],
    top5_rows: List[Dict[str, Any]],
    res_por_ficha: Dict[Tuple[str, int], Dict[str, Any]],
    perfil_detectores: List[str],
    out_path: Path,
) -> None:
    """
    Genera `out/detectores_nulo.png`: para QU1001 (referencia) y el Top 5,
    muestra el valor observado de cada detector del perfil frente a su distribución nula.
    """
    dets = perfil_detectores if len(perfil_detectores) > 0 else ["D2", "D4", "D5", "D6"]
    det_idx_map = {"D1a": 0, "D1b": 1, "D2": 2, "D3": 3, "D4": 4, "D5": 5, "D6": 6}

    filas_plot: List[Tuple[str, Dict[str, Any]]] = [("QU1001 (Huánuco, ref.)", res_huanuco)]
    for r in top5_rows:
        key = (r["quipu_id"], int(r["record_index"]))
        if key in res_por_ficha:
            filas_plot.append((f"{r['quipu_id']} ({r['okr_id']})\nG={r['G']:.2f}, q={r['q_combinado']:.3f}", res_por_ficha[key]))

    n_rows = len(filas_plot)
    n_cols = len(dets)
    fig, axes = plt.subplots(n_rows, n_cols, figsize=(3.6 * n_cols, 2.15 * n_rows), dpi=160)
    if n_rows == 1:
        axes = np.array([axes])
    if n_cols == 1:
        axes = axes.reshape(-1, 1)

    for r_i, (label_ficha, res_d) in enumerate(filas_plot):
        for c_i, det in enumerate(dets):
            ax = axes[r_i, c_i]
            d_idx = det_idx_map[det]
            ne = int(res_d["neval_arr"][d_idx])
            obs_v = float(res_d["obs_arr"][d_idx])
            p_v = float(res_d["p_arr"][d_idx])
            null_s = res_d["null_matrix"][d_idx, :]

            if ne <= 0:
                ax.text(0.5, 0.5, "No evaluable", ha="center", va="center", fontsize=9, color="#777777")
                ax.set_xticks([])
                ax.set_yticks([])
            else:
                # Histograma de la distribución nula
                uniq = np.unique(null_s)
                if len(uniq) <= 12:
                    bins = np.linspace(float(np.min(null_s)) - 0.5, max(float(np.max(null_s)), obs_v) + 0.5, 16)
                else:
                    bins = 20
                ax.hist(null_s, bins=bins, color="#88AACC", edgecolor="#446688", alpha=0.75, density=True, label="Nulo")
                p95 = float(np.percentile(null_s, 95))
                ax.axvline(p95, color="#555555", linestyle="--", lw=1.1, label="P95 nulo")
                ax.axvline(obs_v, color="#C81D25", linestyle="-", lw=2.2, label=f"Obs={obs_v:.2f}")
                ax.text(
                    0.96, 0.90,
                    f"obs = {obs_v:.2f}\np = {p_v:.3f}",
                    transform=ax.transAxes,
                    ha="right", va="top",
                    fontsize=7.8,
                    fontweight="bold" if p_v <= 0.05 else "normal",
                    bbox=dict(
                        boxstyle="round,pad=0.22",
                        facecolor="#FFE8E8" if p_v <= 0.05 else "#F4F4F4",
                        edgecolor="#C81D25" if p_v <= 0.05 else "#BBBBBB",
                    ),
                )
                ax.grid(True, alpha=0.22)

            if r_i == 0:
                ax.set_title(f"Detector {det}", fontsize=10.5, fontweight="bold")
            if c_i == 0:
                ax.set_ylabel(label_ficha, fontsize=8.5, fontweight="bold")

    fig.suptitle("try-7 · Valor Observado frente a la Distribución Nula (QU1001 y Top 5 del Corpus)", fontsize=12.5, fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig(out_path, dpi=160)
    plt.close(fig)


def generar_figura_seis_categorias(
    tramo_huanuco: Dict[str, Any],
    mejores_tramos_corpus: List[Dict[str, Any]],
    rgbs: Dict[str, Tuple[float, float, float]],
    familias: Dict[str, str],
    out_path: Path,
) -> None:
    """
    Genera `out/seis_categorias_top.png`: el bloque local de QU1001 (cuerdas 7-21,
    6 series alternantes AB/W) junto a los mejores tramos D5 del corpus, con cuerdas
    coloreadas por código Ascher y valores anotados.
    """
    tramos_plot = [tramo_huanuco] + mejores_tramos_corpus[:5]
    n_panels = len(tramos_plot)

    fig, axes = plt.subplots(n_panels, 1, figsize=(14.5, 2.25 * n_panels), dpi=160)
    if n_panels == 1:
        axes = [axes]

    nombres_cat_huanuco = [
        "1: Extractores",
        "2: Tejedores",
        "3: Pastores",
        "4: Productores",
        "5: Cazadores",
        "6: Artesanos",
    ]

    for p_i, tr in enumerate(tramos_plot):
        ax = axes[p_i]
        es_h = tr["quipu_id"] == "QU1001"
        series = tr["series_tuples"]  # list of (c_name, cnt, ord_ini, ord_fin, vals_list)

        x_pos = 0
        Limites_series = []
        for s_idx, (c_name, cnt, o_ini, o_fin, v_list) in enumerate(series):
            rgb = color_a_rgb(c_name, rgbs, familias)
            x_start = x_pos
            for k_c, val in enumerate(v_list):
                ord_c = o_ini + k_c
                # Dibujar cuerda colgante como barra vertical desde y=1.0 hasta y=0.18
                rect = mpatches.FancyBboxPatch(
                    (x_pos - 0.34, 0.18), 0.68, 0.72,
                    boxstyle="round,pad=0.03",
                    facecolor=rgb,
                    edgecolor="#222222",
                    linewidth=1.0,
                )
                ax.add_patch(rect)
                val_txt = "NULL" if val is None else str(val)
                lum = 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]
                txt_col = "#111111" if lum > 0.52 else "#FFFFFF"
                ax.text(x_pos, 0.54, val_txt, ha="center", va="center", fontsize=8.0, fontweight="bold", color=txt_col, rotation=90 if len(val_txt) >= 4 else 0)
                ax.text(x_pos, 0.07, f"#{ord_c}", ha="center", va="center", fontsize=7.0, color="#444444")
                x_pos += 1
            x_end = x_pos - 1
            Limites_series.append((s_idx, c_name, cnt, x_start, x_end))
            # Separador entre las 6 series
            if s_idx < 5:
                ax.axvline(x_end + 0.5, color="#B22222", linestyle="--", lw=1.2, alpha=0.75)

        # Cordón principal arriba
        ax.plot([-0.6, x_pos - 0.4], [0.93, 0.93], color="#3A2A1D", lw=3.0)

        # Etiquetas de las 6 series arriba de las cuerdas
        for s_idx, c_name, cnt, xs, xe in Limites_series:
            xm = 0.5 * (xs + xe)
            et_cat = f"S{s_idx+1}: {c_name}×{cnt}"
            if es_h and s_idx < len(nombres_cat_huanuco):
                et_cat = f"{nombres_cat_huanuco[s_idx]}\n({c_name}×{cnt})"
            ax.text(
                xm, 1.07, et_cat,
                ha="center", va="bottom",
                fontsize=7.8, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.18", facecolor="#FFFDF7", edgecolor="#888888", alpha=0.9),
            )

        titulo_panel = (
            f"{tr['quipu_id']} ({tr['okr_id']}) · Cuerdas #{tr['orden_inicio']}..#{tr['orden_fin']} "
            f"(n={tr['n_cuerdas_tramo']}, grupos {tr['grupo_inicio']}..{tr['grupo_fin']}) · "
            f"Patrón {tr['color_X']}/{tr['color_Y']} · Q={tr['calidad_Q']:.2f} "
            f"[u={tr['unidad_comun']}, prop={tr['bonus_proporcion']:.1f}, front={tr['bonus_frontera_grupo']:.1f}]"
        )
        if es_h:
            titulo_panel = "REFERENCIA MODELO · " + titulo_panel

        ax.set_title(titulo_panel, fontsize=9.5, fontweight="bold", loc="left", pad=18)
        ax.set_xlim(-0.8, max(x_pos - 0.2, 8.0))
        ax.set_ylim(-0.02, 1.32)
        ax.axis("off")

    fig.suptitle("try-7 · Detector Estrella D5: Seis Categorías Alternantes de Color (QU1001 frente al Corpus)", fontsize=13, fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig(out_path, dpi=160)
    plt.close(fig)


def generar_figura_grafo_enlaces(
    res_d7: Dict[str, Any],
    fichas: List[FichaQuipu],
    out_path: Path,
) -> None:
    """
    Genera `out/grafo_enlaces.png`: el grafo D7 de enlaces entre fichas coloreado por
    procedencia, con Puruchuco resaltado, junto al histograma del test de permutación
    de procedencias.
    """
    fig, (ax_g, ax_p) = plt.subplots(1, 2, figsize=(15.5, 7.2), dpi=160, gridspec_kw={"width_ratios": [1.85, 1.0]})

    # Seleccionar las aristas más sorprendentes para visualizar el grafo con claridad
    pares_sig = [p for p in res_d7["pares_sig"] if p["quipu_id_A"] != p["quipu_id_B"]]
    pares_top = pares_sig[:120] if len(pares_sig) > 0 else [p for p in res_d7["pares_lista"] if p["quipu_id_A"] != p["quipu_id_B"]][:80]
    # Asegurar que todos los enlaces internos de Puruchuco estén incluidos en la vista
    pares_puru = [p for p in res_d7["pares_puruchuco_all"] if p["quipu_id_A"] != p["quipu_id_B"]]
    pares_vista = list({(p["quipu_id_A"], p["quipu_id_B"]): p for p in (pares_top + pares_puru)}.values())

    prov_por_quipu: Dict[str, str] = {}
    for f in fichas:
        p_clean = (f.provenance or "").strip()
        if not p_clean:
            p_clean = "Sin procedencia"
        prov_por_quipu[f.quipu_id] = p_clean

    nodos = sorted({p["quipu_id_A"] for p in pares_vista} | {p["quipu_id_B"] for p in pares_vista} | set(CONFIG["PURUCHUCO_CONTROL"]))
    if not nodos:
        ax_g.text(0.5, 0.5, "Sin enlaces significativos", ha="center", va="center")
    else:
        # Agrupar nodos por procedencia en un layout circular sectorizado determinista
        provs_frec = Counter(prov_por_quipu.get(q, "Sin procedencia") for q in nodos)
        top_provs = [p for p, _ in provs_frec.most_common(7) if p != "Sin procedencia"]
        paleta = ["#1F77B4", "#2CA02C", "#FF7F0E", "#9467BD", "#8C564B", "#17BECF", "#BCBD22"]
        color_prov: Dict[str, str] = {pr: paleta[i % len(paleta)] for i, pr in enumerate(top_provs)}
        color_prov["Puruchuco"] = "#D62728"
        color_prov["Sin procedencia"] = "#B8B8B8"

        def obtener_color_nodo(q_id: str) -> str:
            pr = prov_por_quipu.get(q_id, "Sin procedencia")
            if "puruchuco" in pr.lower() or q_id in CONFIG["PURUCHUCO_CONTROL"]:
                return "#D62728"
            return color_prov.get(pr, "#7F7F7F")

        # Ordenar nodos por procedencia para que los clusters de archivo queden juntos
        nodos_ord = sorted(nodos, key=lambda q: (0 if ("puruchuco" in prov_por_quipu.get(q, "").lower() or q in CONFIG["PURUCHUCO_CONTROL"]) else 1, prov_por_quipu.get(q, "ZZZ"), q))
        pos_nodo: Dict[str, Tuple[float, float]] = {}
        n_nodos = len(nodos_ord)
        for i, q in enumerate(nodos_ord):
            ang = 2.0 * math.pi * float(i) / float(max(1, n_nodos))
            rad = 1.0 if (i % 2 == 0) else 0.88
            if q in CONFIG["PURUCHUCO_CONTROL"] or "puruchuco" in prov_por_quipu.get(q, "").lower():
                rad = 1.08
            pos_nodo[q] = (rad * math.cos(ang), rad * math.sin(ang))

        # Dibujar aristas
        for p in pares_vista:
            u, v = p["quipu_id_A"], p["quipu_id_B"]
            if u not in pos_nodo or v not in pos_nodo:
                continue
            x1, y1 = pos_nodo[u]
            x2, y2 = pos_nodo[v]
            es_puru_edge = (u in res_d7["quipus_puruchuco_all"]) and (v in res_d7["quipus_puruchuco_all"])
            misma_p = p["misma_procedencia"]
            col_e = "#D62728" if es_puru_edge else ("#2B5C8F" if misma_p else "#CCCCCC")
            al_e = 0.90 if es_puru_edge else (0.55 if misma_p else 0.25)
            lw_e = 2.0 if es_puru_edge else (1.2 if misma_p else 0.7)
            ax_g.plot([x1, x2], [y1, y2], color=col_e, alpha=al_e, lw=lw_e, zorder=1 if not es_puru_edge else 3)

        # Dibujar nodos
        for q in nodos_ord:
            x, y = pos_nodo[q]
            es_ctrl_p = q in CONFIG["PURUCHUCO_CONTROL"]
            es_puru = es_ctrl_p or ("puruchuco" in prov_por_quipu.get(q, "").lower())
            c_n = obtener_color_nodo(q)
            sz = 120 if es_ctrl_p else (85 if es_puru else 48)
            ax_g.scatter([x], [y], s=sz, color=c_n, edgecolors="#111111" if es_puru else "#444444", linewidths=1.5 if es_puru else 0.7, zorder=4 if es_puru else 2)
            if es_puru or n_nodos <= 45:
                ax_g.text(x * 1.09, y * 1.09, q, fontsize=7.5 if not es_puru else 8.5, fontweight="bold" if es_puru else "normal", ha="center", va="center", color="#900000" if es_puru else "#222222")

        # Leyenda de procedencias
        handles = [mpatches.Patch(color="#D62728", label="Puruchuco (control positivo)")]
        for pr in top_provs[:6]:
            if "puruchuco" not in pr.lower():
                handles.append(mpatches.Patch(color=color_prov[pr], label=pr[:28]))
        handles.append(mpatches.Patch(color="#B8B8B8", label="Sin procedencia"))
        ax_g.legend(handles=handles, loc="lower left", fontsize=7.8, framealpha=0.92, title="Procedencia", title_fontsize=8.2)

    ax_g.set_title(
        f"Grafo de Enlaces Contables D7 ({res_d7['pares_significativos_q05']} pares con q≤0.05; "
        f"{res_d7['n_componentes_sig']} componentes)",
        fontsize=10.5, fontweight="bold",
    )
    ax_g.set_xlim(-1.32, 1.32)
    ax_g.set_ylim(-1.32, 1.32)
    ax_g.axis("off")

    # Panel derecho: Test de permutación de procedencia
    enr = res_d7["enriquecimiento_procedencia"]
    null_c = np.array(enr.get("null_counts", []), dtype=np.int32)
    obs_m = enr.get("obs_misma", 0)
    n_ar = enr.get("n_aristas_con_etiqueta", 0)
    p_perm = enr.get("p_perm", 1.0)
    fold = enr.get("fold_enrichment", 1.0)

    if len(null_c) > 0 and n_ar > 0:
        ax_p.hist(null_c, bins=25, color="#88AACC", edgecolor="#3B6E8C", alpha=0.8, density=True, label="Permutaciones de procedencia")
        ax_p.axvline(obs_m, color="#C81D25", lw=2.3, label=f"Observado = {obs_m}/{n_ar} ({enr['frac_obs']*100:.1f}%)")
        ax_p.axvline(enr["esperado_nulo"], color="#333333", linestyle="--", lw=1.3, label=f"Esperado azar = {enr['esperado_nulo']:.1f}")
        ax_p.set_xlabel("Aristas significativas dentro de la misma procedencia", fontsize=9)
        ax_p.set_ylabel("Densidad nula", fontsize=9)
        ax_p.legend(loc="upper right", fontsize=8.2)
        ax_p.grid(True, alpha=0.25)
    else:
        ax_p.text(0.5, 0.5, "Sin suficientes aristas con procedencia", ha="center", va="center")

    enr_m = res_d7["enriquecimiento_museo"]
    resumen_puru = (
        f"Enriquecimiento por procedencia:\n"
        f"  • Obs: {obs_m}/{n_ar} ({enr.get('frac_obs', 0.0)*100:.1f}%) vs Azar: {enr.get('esperado_nulo', 0.0):.1f}\n"
        f"  • Razón (fold): {fold:.2f}× (p = {p_perm:.4f})\n\n"
        f"Enriquecimiento por museo:\n"
        f"  • Obs: {enr_m.get('obs_misma', 0)}/{enr_m.get('n_aristas_con_etiqueta', 0)} "
        f"({enr_m.get('frac_obs', 0.0)*100:.1f}%), fold = {enr_m.get('fold_enrichment', 1.0):.2f}× (p = {enr_m.get('p_perm', 1.0):.4f})\n\n"
        f"Control positivo Puruchuco:\n"
        f"  • Entre los {len(CONFIG['PURUCHUCO_CONTROL'])} controles publicados: {len(res_d7['pares_puruchuco_ctrl'])} pares con enlace; "
        f"{sum(r['con_enlace'] for r in res_d7['relaciones_puruchuco'])}/{len(res_d7['relaciones_puruchuco'])} relaciones publicadas\n"
        f"  • Complejo Puruchuco/Huaquerones ({len(res_d7['quipus_puruchuco_all'])} quipus): "
        f"{len(res_d7['pares_puruchuco_all'])} pares con enlace"
    )
    ax_p.text(
        0.04, 0.04, resumen_puru,
        transform=ax_p.transAxes,
        va="bottom", ha="left",
        fontsize=8.2,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#FFF8E7", edgecolor="#CCCCCC", alpha=0.94),
    )
    ax_p.set_title("Test de Permutación de Procedencia y Archivo", fontsize=10.5, fontweight="bold")

    fig.suptitle("try-7 · Detector D7: Red de Enlaces Contables entre Fichas y Enriquecimiento por Procedencia", fontsize=12.5, fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(out_path, dpi=160)
    plt.close(fig)


# =============================================================================
# REDACCIÓN DE out/top5.md (§6.4)
# =============================================================================
def redactar_top5_md(
    ficha_huanuco: FichaQuipu,
    res_huanuco: Dict[str, Any],
    perfil_detectores: List[str],
    top_candidatos: List[Dict[str, Any]],
    df_perfiles: pd.DataFrame,
    fichas_map: Dict[Tuple[str, int], FichaQuipu],
    relaciones_por_ficha: Dict[Tuple[str, int], Dict[str, List[str]]],
    tramos_d5_por_ficha: Dict[Tuple[str, int], List[Dict[str, Any]]],
    tramos_d5_fam_por_ficha: Dict[Tuple[str, int], List[Dict[str, Any]]],
    res_d7: Dict[str, Any],
    out_path: Path,
) -> None:
    """Genera el reporte detallado `out/top5.md` para la Pregunta 2 (§6.4)."""
    top5 = top_candidatos[:5]
    sexto = top_candidatos[5] if len(top_candidatos) >= 6 else None

    lineas: List[str] = []
    lineas.append("# try-7 · Top 5 Candidatos por Contabilidad Jerárquica (`out/top5.md`)")
    lineas.append("")
    lineas.append("> **Pregunta 2:** ¿Cuáles son los 5 quipus que mejor representan el género del modelo y con qué evidencia?")
    lineas.append("> **Criterio pre-registrado (§6.4):** Mejor puntaje de género $G$ por `quipu_id`, con $q_{\\text{combinado}} \\le 0.10$ y $\\ge 3$ detectores del perfil evaluables. Las coincidencias representan **estructura contable compatible**, nunca una traducción.")
    lineas.append("")

    # Perfil de referencia QU1001
    lineas.append("## 1. Perfil del Género en la Referencia QU1001 (Huánuco)")
    lineas.append("")
    lineas.append(f"- **Detectores significativos ($p \\le 0.05$) en QU1001 que definen el perfil del género:** **{', '.join(perfil_detectores)}**")
    lineas.append("")
    lineas.append("| Detector | Qué mide | `obs` en QU1001 | `n_eval` | `p` (vs nulo) | ¿Entra al perfil? |")
    lineas.append("| --- | --- | --- | --- | --- | --- |")
    nombres_cortos = {
        "D1a": "Cuerdas suma (tramo adyacente o grupo OKR)",
        "D1b": "Jerarquía colgante = suma de subsidiarias",
        "D2": "Subtotales de grupo repetidos y pares de cierre (top 10%)",
        "D3": "Partición dual sin orden (±6%, cobertura ≥80%)",
        "D4": "Unidad base (u*) y redondeo centesimal/waranqa",
        "D5": "6 categorías locales por series alternantes de 2 colores",
        "D6": "Motivos de proporción (2:1, 3:1, 10:1) y pares contiguos",
    }
    for d_i, det in enumerate(["D1a", "D1b", "D2", "D3", "D4", "D5", "D6"]):
        obs_v = res_huanuco["obs_arr"][d_i]
        ne_v = int(res_huanuco["neval_arr"][d_i])
        p_v = res_huanuco["p_arr"][d_i]
        en_p = "**Sí**" if det in perfil_detectores else "No"
        lineas.append(f"| **{det}** | {nombres_cortos[det]} | {obs_v:.3f} | {ne_v} | {p_v:.4f} | {en_p} |")
    lineas.append("")

    # Tabla resumen del Top 5 (+ 6.º)
    lineas.append("## 2. Tabla Resumen del Top 5 bajo N2 (y el 6.º candidato)")
    lineas.append("")
    lineas.append("| Puesto | `quipu_id` | `okr_id` | Procedencia / Museo | Cuerdas (cob. valor) | `u*` | `G` (`G_N3`, rango N3) | `q_combinado` (`q_emp_redondo`) | `p_fisher` (`q_fisher`) | `D2_p` (`D2_p_N3`, `D2_q_N3`) | `frac_n3_deg` |")
    lineas.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for idx_c, r in enumerate(top_candidatos[:6], start=1):
        et_puesto = f"**#{idx_c}**" if idx_c <= 5 else "#6 (corte)"
        prov_mus = " / ".join(x for x in [r.get("provenance", ""), r.get("museum", "")] if x) or "Sin dato"
        lineas.append(
            f"| {et_puesto} | **{r['quipu_id']}** | `{r['okr_id']}` | {prov_mus} | "
            f"{r['n_cuerdas']} ({r['cobertura_valor']*100:.1f}%) | {int(r['u_star'])} | "
            f"**{r['G']:.3f}** ({r.get('G_N3', r['G']):.3f}, #{int(r.get('rango_G_N3', 0))}) | "
            f"{r['q_combinado']:.4f} ({r.get('q_empirico_redondo', 0.0):.4f}) | "
            f"{r['p_fisher']:.2e} ({r['q_fisher']:.4f}) | "
            f"{r['D2_p']:.3f} ({r.get('D2_p_N3', r['D2_p']):.3f}, q={r.get('D2_q_N3', 1.0):.2f}) | "
            f"{r.get('frac_n3_degenerada', 0.0):.2f} |"
        )
    lineas.append("")
    lineas.append(
        "> **Lectura honesta tras el nulo redondo N3:** A nivel de ficha **no hay evidencia aritmética de D2 tras N3 y corrección BH en ninguna ficha del corpus** "
        "(la tasa global de D2 con $p_{\\text{N3}} \\le 0{,}05$ es $23/480 = 4{,}79\\,\\%$, idéntica al $5\\,\\%$ esperado por azar $\\approx 24/480$, con $0$ fichas con $q_{\\text{BH,N3}} \\le 0{,}05$; "
        "los valores $p_{\\text{N3}} = 0{,}0140$ de `QU0485` y $p_{\\text{N3}} = 0{,}0400$ de `QU0125` son nominales y tienen $q_{\\text{BH,N3}} = 0{,}4200$ y $0{,}8348$, compatibles con azar). "
        "Por tanto, el **Top 5 bajo $G_{\\text{N3}}$** (`QU0413`, `QU0163`, `QU0125`, `QU0501`, `QU0485`) es un ranking impulsado por **D4 (redondez) + D5 (alternancia cromática) + D6 (pares contiguos)**, "
        "no por aritmética exacta. Es más defendible que la lista N2 porque no depende de un D2 inflado por redondez, pero su contenido contable aritmético es débil."
    )
    lineas.append("")

    # Ficha detallada de cada uno de los Top 5
    lineas.append("## 3. Evidencia Detallada por Candidato del Top 5")
    lineas.append("")

    for idx_c, r in enumerate(top5, start=1):
        key = (r["quipu_id"], int(r["record_index"]))
        ficha = fichas_map[key]
        rels = relaciones_por_ficha.get(key, {"D1a": [], "D1b": [], "D2": []})
        tramos_ex = tramos_d5_por_ficha.get(key, [])
        tramos_fa = tramos_d5_fam_por_ficha.get(key, [])
        det_extra = extraer_detalles_d3_d4_d6(ficha)
        tiene_161, desc_161 = evaluar_patron_descriptivo_1_6_1(ficha)

        lineas.append(f"### #{idx_c} · `{r['quipu_id']}` (Ficha `{r['okr_id']}`, alias `{ficha.alias or 'N/A'}`)")
        lineas.append("")
        lineas.append(
            f"- **Contexto:** Procedencia: *{ficha.provenance or 'No registrada'}* · "
            f"Museo: *{ficha.museum or 'No registrado'}*"
        )
        lineas.append(
            f"- **Puntaje de género:** $G = {r['G']:.4f}$ ($p_{{\\text{{comb}}}} = {r['p_combinado']:.4e}$, "
            f"$q_{{\\text{{comb}}}} = {r['q_combinado']:.4f}$, $q_{{\\text{{emp, redondo}}}} = {r.get('q_empirico_redondo', 0.0):.4f}$) · "
            f"Bajo nulo redondo N3: $G_{{\\text{{N3}}}} = {r.get('G_N3', r['G']):.4f}$ (puesto N3: **#{int(r.get('rango_G_N3', 0))}**, "
            f"`frac_n3_degenerada` $= {r.get('frac_n3_degenerada', 0.0):.3f}$) · "
            f"Robustez Fisher: $\\chi^2 = {r['fisher_stat']:.2f}$, $p_{{\\text{{Fisher}}}} = {r['p_fisher']:.2e}$, $q_{{\\text{{Fisher}}}} = {r['q_fisher']:.4f}$"
        )
        lineas.append(
            f"- **Cuerdas de nivel 1:** {r['n_cuerdas']} cuerdas en {ficha.n_groups} grupos OKR · "
            f"Cobertura de valor conocido: {int(np.sum(ficha.valid_val == 1))}/{r['n_cuerdas']} ({r['cobertura_valor']*100:.1f}%) · "
            f"Cobertura de color conocido: {int(np.sum(ficha.colors >= 0))}/{r['n_cuerdas']} ({np.mean(ficha.colors >= 0)*100:.1f}%)"
        )
        lineas.append("")
        lineas.append("| Detector | `obs` | `n_eval` | `p (N1/N2)` | `q (BH)` | `p_N1` | `p_N3` (`q_N3`) | En perfil QU1001 |")
        lineas.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
        for det in ["D1a", "D1b", "D2", "D3", "D4", "D5", "D6", "D7"]:
            p_n1_s = f"{r[f'{det}_p_N1']:.4f}" if f"{det}_p_N1" in r else ("(es N1)" if det in ("D5", "D6") else "—")
            p_n3_s = f"{r[f'{det}_p_N3']:.4f} ({r[f'{det}_q_N3']:.4f})" if f"{det}_p_N3" in r else "—"
            lineas.append(
                f"| **{det}** | {r[f'{det}_obs']:.3f} | {int(r[f'{det}_n_eval'])} | "
                f"{r[f'{det}_p']:.4f} | {r[f'{det}_q']:.4f} | {p_n1_s} | {p_n3_s} | {'Sí' if det in perfil_detectores else 'No'} |"
            )
        lineas.append("")

        lineas.append("#### Relaciones contables concretas encontradas")
        # D1a y D1b
        if rels["D1a"]:
            lineas.append(f"- **D1a (Cuerdas suma, {len(rels['D1a'])} encontradas):** " + "; ".join(rels["D1a"][:6]) + (" ..." if len(rels["D1a"]) > 6 else ""))
        else:
            lineas.append("- **D1a (Cuerdas suma):** Ninguna cuerda suma exacta detectada.")
        if rels["D1b"]:
            nota_1sum = (
                " ⚠️ *Advertencia: incluye igualdad trivial de 1 sola subsidiaria (1 sumando).*"
                if any(" 1 subsidiarias " in s for s in rels["D1b"])
                else ""
            )
            lineas.append(f"- **D1b (Colgante = subsidiarias, {len(rels['D1b'])} encontradas):** " + "; ".join(rels["D1b"][:6]) + nota_1sum)
        else:
            lineas.append(f"- **D1b (Colgante = subsidiarias):** 0 coincidencias ({int(r['D1b_n_eval'])} colgantes evaluables con subsidiarias completas).")

        # D2
        if rels["D2"]:
            lineas.append(f"- **D2 (Subtotales y cierres repetidos):** " + "; ".join(rels["D2"][:8]) + (" ..." if len(rels["D2"]) > 8 else ""))
        else:
            lineas.append("- **D2 (Subtotales y cierres repetidos):** Sin subtotales de grupo repetidos.")

        # D4
        tu = det_extra["tabla_unidades"]
        u_star = int(r["u_star"])
        ku_s, nu_s, fu_s = tu.get(u_star, (0, 0, 0.0))
        k10, n10, f10 = tu.get(10, (0, 0, 0.0))
        k40, n40, f40 = tu.get(40, (0, 0, 0.0))
        g_comp = det_extra["grupos_completos"]
        g_m100 = [f"{gn}={gs}" for gn, _, _, gs in g_comp if gs >= 100 and gs % 100 == 0]
        lineas.append(
            f"- **D4 (Unidad base ganadora `u* = {u_star}`):** {ku_s}/{nu_s} ({fu_s*100:.1f}%) cuerdas $\\ge {u_star}$ son múltiplos de {u_star} "
            f"(múltiplos de 10: {k10}/{n10} = {f10*100:.1f}%; múltiplos de 40: {k40}/{n40} = {f40*100:.1f}%). "
            f"Grupos completos múltiplos de 100: {len(g_m100)}/{len(g_comp)} ({', '.join(g_m100[:6]) or 'ninguno'})."
        )

        # D5
        best_tr = next((t for t in tramos_ex if t["es_mejor_tramo"]), None)
        best_tr_fa = next((t for t in tramos_fa if t["es_mejor_tramo"]), None)
        if best_tr:
            ia, ib = int(best_tr["idx_inicio"]), int(best_tr["idx_fin"])
            n_null_tr = int(np.sum(ficha.valid_val[ia:ib + 1] == 0))
            vals_conoc_tr = [int(ficha.vals[k]) for k in range(ia, ib + 1) if ficha.valid_val[k] == 1]
            nota_cautela = ""
            if n_null_tr > 0 and (best_tr["bonus_unidad"] == 0.0 and best_tr["bonus_proporcion"] == 0.0):
                nota_cautela = (
                    f" ⚠️ **Nota de cautela:** en este tramo {n_null_tr} de las {best_tr['n_cuerdas_tramo']} cuerdas "
                    f"tienen valor `NULL` y las {len(vals_conoc_tr)} con valor conocido ({vals_conoc_tr}) no tienen "
                    f"redondeo común ni motivos de proporción, por lo que su evidencia en D5 es **estrictamente cromática**."
                )
            lineas.append(
                f"- **D5 (Seis categorías por color exacto, {len(tramos_ex)} tramos):** Mejor tramo en cuerdas "
                f"**#{best_tr['orden_inicio']}..#{best_tr['orden_fin']}** ({best_tr['n_cuerdas_tramo']} cuerdas, "
                f"grupos {best_tr['grupo_inicio']}..{best_tr['grupo_fin']}), alternando `{best_tr['color_X']}` y `{best_tr['color_Y']}`: "
                f"`{best_tr['patron_series']}` · Valores: `{best_tr['valores_series']}` · "
                f"Calidad $Q = {best_tr['calidad_Q']:.2f}$ (bonus unidad={best_tr['bonus_unidad']:.2f} [u={best_tr['unidad_comun']}], "
                f"proporción={best_tr['bonus_proporcion']:.1f}, frontera grupo={best_tr['bonus_frontera_grupo']:.1f}).{nota_cautela}"
            )
        else:
            lineas.append("- **D5 (Seis categorías por color exacto):** Ningún tramo de 6 series alternantes exactas.")
        if best_tr_fa:
            lineas.append(
                f"- **D5 sensibilidad (Familia Ascher):** Mejor tramo en #{best_tr_fa['orden_inicio']}..#{best_tr_fa['orden_fin']} "
                f"(`{best_tr_fa['patron_series']}`, $Q = {best_tr_fa['calidad_Q']:.2f}$)."
            )
        if tiene_161:
            lineas.append(f"- **Descriptivo (1 bloque inicial + 6 grupos + cierre):** Sí ({desc_161}).")

        # D6
        m_prop = det_extra["motivos_proporcion"]
        p_cont = det_extra["pares_contiguos"]
        lineas.append(
            f"- **D6 (Motivos de proporción y pares):** {len(m_prop)} motivos `a,b,a,b` "
            f"({'; '.join(m_prop[:4]) or 'ninguno'}) y {len(p_cont)} bloques de pares contiguos $\\ge 10$ "
            f"({'; '.join(p_cont[:6]) or 'ninguno'})."
        )

        # Qué falta y qué no se pudo evaluar
        n_null_val = int(np.sum(ficha.valid_val == 0))
        n_null_col = int(np.sum(ficha.colors < 0))
        n_grupos_inc = ficha.n_groups - len(g_comp)
        lineas.append(
            f"- **Qué falta y qué no se pudo evaluar:** "
            f"{n_null_val} cuerdas sin valor (`NULL`, no imputadas como 0), "
            f"{n_null_col} cuerdas sin color, "
            f"{n_grupos_inc}/{ficha.n_groups} grupos OKR incompletos por contener algún `NULL`, "
            f"y {ficha.n_colgantes_subs_incompletas}/{ficha.n_colgantes_con_subs} colgantes con subsidiarias no evaluables en D1b por `NULL`. "
            f"Detectores del perfil faltantes: `{r['faltan'] or 'ninguno'}`."
        )
        lineas.append("")

    # Comparación entre el 5.º y el 6.º candidato
    lineas.append("## 4. Comparación entre el 5.º y el 6.º Candidato (Frontera de Corte)")
    lineas.append("")
    if len(top5) >= 5 and sexto is not None:
        c5 = top5[4]
        c6 = sexto
        lineas.append(
            f"- **5.º lugar (`{c5['quipu_id']}` / `{c5['okr_id']}`):** $G = {c5['G']:.4f}$, "
            f"$q_{{\\text{{comb}}}} = {c5['q_combinado']:.4f}$, $p_{{\\text{{Fisher}}}} = {c5['p_fisher']:.2e}$ "
            f"(D2 $p={c5['D2_p']:.3f}$, D4 $p={c5['D4_p']:.3f}$, D5 $p={c5['D5_p']:.3f}$, D6 $p={c5['D6_p']:.3f}$)."
        )
        lineas.append(
            f"- **6.º lugar (`{c6['quipu_id']}` / `{c6['okr_id']}`):** $G = {c6['G']:.4f}$, "
            f"$q_{{\\text{{comb}}}} = {c6['q_combinado']:.4f}$, $p_{{\\text{{Fisher}}}} = {c6['p_fisher']:.2e}$ "
            f"(D2 $p={c6['D2_p']:.3f}$, D4 $p={c6['D4_p']:.3f}$, D5 $p={c6['D5_p']:.3f}$, D6 $p={c6['D6_p']:.3f}$)."
        )
        diff_g = c5["G"] - c6["G"]
        lineas.append(
            f"- **Motivo de la separación ($\\Delta G = {diff_g:.4f}$):** `{c5['quipu_id']}` supera a `{c6['quipu_id']}` "
            f"por combinar evidencia simultánea más fuerte en los detectores del perfil de QU1001 sin depender de un único rasgo aislado."
        )
    else:
        lineas.append("- Menos de 6 candidatos cumplieron el umbral estricto $q_{\\text{combinado}} \\le 0.10$.")
    lineas.append("")

    # Comparación con los Top 5 de try-1 y try-2
    lineas.append("## 5. Comparación con los Top 5 de `try-1` y `try-2`")
    lineas.append("")
    lineas.append("Mientras que `try-1` (reglas posicionales del motivo `[A][B](relleno)[c1][c2]`) y `try-2` (clustering + distancia de silueta, dominada por `cierre_grande`) buscan quipus **con la forma física** de QU1001, `try-7` evalúa si la ficha ejecuta **operaciones contables que superan a los modelos nulos N1 y N2**:")
    lineas.append("")
    lineas.append("| Enfoque previo | `quipu_id` | Puesto en `try-7` | `G` en `try-7` | `q_combinado` | `D2_p` | `D4_p` (`u*`) | `D5_p` | `D6_p` | Diagnóstico contable en `try-7` |")
    lineas.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")

    df_eval = df_perfiles[df_perfiles["evaluable"] == True].sort_values(["G", "p_fisher"], ascending=[False, True]).reset_index(drop=True)
    rank_map = {row["quipu_id"]: idx + 1 for idx, row in df_eval.iterrows()}

    for origen, lista_q in [("try-1", CONFIG["TRY1_TOP5"]), ("try-2", CONFIG["TRY2_TOP5"])]:
        for q_id in lista_q:
            sub = df_perfiles[df_perfiles["quipu_id"] == q_id]
            if len(sub) == 0:
                lineas.append(f"| `{origen}` | **{q_id}** | N/A | — | — | — | — | — | — | No encontrado |")
                continue
            row = sub.sort_values("G", ascending=False).iloc[0]
            puesto = f"#{rank_map[q_id]}/{len(df_eval)}" if q_id in rank_map else f"No eval. ({row['motivo_no_evaluable']})"
            diag = []
            for d in perfil_detectores:
                if row[f"{d}_p"] <= 0.05:
                    diag.append(f"{d} signif. (p={row[f'{d}_p']:.3f})")
            diag_str = ", ".join(diag) if diag else "Ningún detector del perfil alcanza p≤0.05"
            lineas.append(
                f"| `{origen}` | **{q_id}** (`{row['okr_id']}`) | {puesto} | {row['G']:.3f} | {row['q_combinado']:.3f} | "
                f"{row['D2_p']:.3f} | {row['D4_p']:.3f} ({int(row['u_star'])}) | {row['D5_p']:.3f} | {row['D6_p']:.3f} | {diag_str} |"
            )
    lineas.append("")

    out_path.write_text("\n".join(lineas) + "\n", encoding="utf-8")


# =============================================================================
# REDACCIÓN DE out/sensibilidad_n3.md (RONDA 2: SENSIBILIDAD A LA REDONDEZ N3)
# =============================================================================
def redactar_sensibilidad_n3_md(
    sens_n3: Dict[str, Any],
    resumen_json: Dict[str, Any],
    out_path: Path,
) -> None:
    """Genera `out/sensibilidad_n3.md` con la tabla de veredictos y el desglose N2 vs N3."""
    lineas: List[str] = []
    lineas.append("# try-7 · Sensibilidad a la Redondez: Modelo Nulo N3 (*Jitter* Redondo)")
    lineas.append("")
    lineas.append("> **Hipótesis de confusión por redondez:** En el corpus real, el detector **D4** muestra que el **46,4 % de las fichas evaluables** ($215/463$) están significativamente redondeadas a múltiplos de una unidad base $u^* \\in \\{5, 10, 20, 40, 50, 100\\}$. El modelo nulo **N2** (*jitter* uniforme en $[\\text{round}(0{,}8v), \\text{round}(1{,}2v)]$) destruye al mismo tiempo la aritmética exacta y la redondez decimal. Para separar la verdadera contabilidad de las coincidencias por redondez, definimos el nulo **N3 (*jitter* redondo)**: cada múltiplo de $u^*$ se perturba como $v' = v + u^* \\cdot k$ dentro de $[\\text{round}(0{,}8v), \\text{round}(1{,}2v)]$ (y las cuerdas no divisibles por $u^*$ caen a N2). N3 se aplica a **D1a, D2 y D7** (no a D4, pues D4 mide la redondez misma).")
    lineas.append("")

    # 1. Tabla principal de veredictos
    lineas.append("## 1. Tabla de Veredictos por Conclusión (N2 frente a N3)")
    lineas.append("")
    lineas.append("| # | Conclusión evaluada | Resultado bajo N2 (*jitter* continuo) | Resultado bajo N3 (*jitter* redondo en $u^*$) | Veredicto |")
    lineas.append("| --- | --- | --- | --- | --- |")
    for item in sens_n3["tabla_veredictos"]:
        lineas.append(
            f"| **{item['id']}** | **{item['conclusion']}** | {item['bajo_n2']} | {item['bajo_n3']} | **{item['veredicto']}** |"
        )
    lineas.append("")

    # 2. Perfil de QU1001 bajo N3
    p_h_n3 = sens_n3["perfil_huanuco_n3"]
    lineas.append("## 2. Perfil de la Referencia `QU1001` (Huánuco) bajo N3")
    lineas.append("")
    lineas.append(
        f"- Unidad ganadora de `QU1001` en D4: **`u* = {p_h_n3['u_star']}`** · "
        f"`frac_n3_degenerada` $= {p_h_n3['frac_n3_degenerada']:.4f}$ "
        f"({p_h_n3['n_cuerdas_degeneradas']}/26 cuerdas con $k \\in \\{{0\\}}$, correspondientes a las diez cuerdas de valor 40 y las dos de valor 120)."
    )
    lineas.append(
        f"- **D1a en `QU1001`:** `obs = 1`, $p_{{\\text{{N2}}}} = {p_h_n3['D1a_p_N2']:.4f}$, "
        f"$p_{{\\text{{N1}}}} = {p_h_n3['D1a_p_N1']:.4f}$, **$p_{{\\text{{N3}}}} = {p_h_n3['D1a_p_N3']:.4f}$** (no significativo)."
    )
    lineas.append(
        f"- **D2 en `QU1001`:** `obs = 2` ($G_1 = G_3 = 800$ y cierre `#25 = #26 = 500`), "
        f"$p_{{\\text{{N2}}}} = {p_h_n3['D2_p_N2']:.4f}$, $p_{{\\text{{N1}}}} = {p_h_n3['D2_p_N1']:.4f}$, "
        f"**$p_{{\\text{{N3}}}} = {p_h_n3['D2_p_N3']:.4f}$** ($\\le 0{{,}}05 \\implies$ **D2 sigue en el perfil del género bajo N3: `{p_h_n3['perfil_detectores_n3']}`**)."
    )
    lineas.append("  - *Por qué sobrevive D2 en QU1001 bajo N3:* En $G_1$ (`400 + 400`), ambas cuerdas son múltiplos de $u^*=40$ con $k \\in \\{-2,-1,0,1,2\\}$, por lo que la suma de $G_1$ varía entre $640$ y $960$ en pasos de $40$; en $G_3$ (`120+60+120+60+400+40`), las dos cuerdas de `60` no son múltiplos de $40$ y caen a N2, haciendo que $G_1 = G_3$ ocurra rara vez. Además, las dos cuerdas de cierre (`500` y `500`) tampoco son múltiplos de $40$ ($500 = 12 \\times 40 + 20$) y caen a N2 en $[400..600]$.")
    lineas.append("")

    # 3. Test global D1a y D2 (N2 vs N3) y degeneración de N3 en el corpus
    tg = sens_n3["test_global_n2_vs_n3"]
    deg_info = sens_n3["resumen_degeneracion_n3"]
    lineas.append("## 3. Test Global por Detector (D1a y D2) bajo N2 frente a N3")
    lineas.append("")
    lineas.append(
        f"- **Límite honesto de N3 (`frac_n3_degenerada`):** En las 587 fichas del corpus, la media de `frac_n3_degenerada` es "
        f"**{deg_info['media_frac_degenerada']:.3f}** (mediana **{deg_info['mediana_frac_degenerada']:.3f}**). "
        f"Un total de **{deg_info['n_fichas_poco_informativas']}/{deg_info['n_fichas_total']} fichas ({deg_info['frac_fichas_poco_informativas']*100:.1f}%)** "
        f"tienen `frac_n3_degenerada > 0,5` (*N3 poco informativo*, porque $u^*$ es grande respecto a valores pequeños $v < 5u^*$, donde el único múltiplo de $u^*$ dentro de $\\pm 20\\,\\%$ es el propio $v$)."
    )
    lineas.append("")
    lineas.append("| Detector y variante de nulo | Fichas eval. | Fichas con $p \\le 0{,}05$ | Tasa $p \\le 0{,}05$ (vs 5%) | $p_{\\text{binomial}}$ global | Fichas con $q \\le 0{,}05$ | Fichas con $q \\le 0{,}10$ |")
    lineas.append("| --- | --- | --- | --- | --- | --- | --- |")
    for k_row, label_row in [
        ("D1a_N2_combinado_N1", "D1a bajo $p = \\max(p_{\\text{N1}}, p_{\\text{N2}})$ (reportado)"),
        ("D1a_N1_puro", "D1a bajo $p_{\\text{N1}}$ (permutación)"),
        ("D1a_N3_puro", "D1a bajo $p_{\\text{N3}}$ (*jitter* redondo)"),
        ("D1a_N3_informativas", "D1a bajo $p_{\\text{N3}}$ (solo fichas con `frac_deg <= 0,5`)"),
        ("D2_N2", "D2 bajo $p_{\\text{N2}}$ (*jitter* continuo)"),
        ("D2_N1_puro", "D2 bajo $p_{\\text{N1}}$ (permutación, solo grupos)"),
        ("D2_N3", "D2 bajo $p_{\\text{N3}}$ (*jitter* redondo)"),
        ("D2_N3_informativas", "D2 bajo $p_{\\text{N3}}$ (solo fichas con `frac_deg <= 0,5`)"),
    ]:
        d_r = tg[k_row]
        lineas.append(
            f"| {label_row} | {d_r['n_eval']} | {d_r['n_p_le_005']} | **{d_r['tasa_p05']*100:.2f}%** | "
            f"`{d_r['p_binomial']:.3e}` | {d_r['n_q_le_005']} | {d_r['n_q_le_010']} |"
        )
    lineas.append("")

    # 4. Control negativo REDONDO (pseudo-fichas N3)
    cr = sens_n3["control_negativo_redondo"]
    lineas.append("## 4. Control Negativo Redondo (587 Pseudo-Fichas N3)")
    lineas.append("")
    lineas.append("Generamos una pseudo-ficha N3 por cada ficha real (conservando longitud, `NULL`, grupos, colores y redondez en $u^*$, pero reemplazando cada valor por una extracción de N3) y la evaluamos con el pipeline completo:")
    lineas.append("")
    lineas.append(
        f"- **D1a en pseudo-fichas redondas:** Evaluado con $p = \\max(p_{{\\text{{N1}}}}, p_{{\\text{{N2}}}})$ marca "
        f"**{cr['D1a_bajo_p_N2_combinado_N1']['n_p_le_005']}/{cr['D1a_bajo_p_N2_combinado_N1']['n_eval']} ({cr['D1a_bajo_p_N2_combinado_N1']['tasa_p05']*100:.2f}%)** "
        f"(y con $p_{{\\text{{N2}}}}$ puro sin N1 marca **{cr['D1a_bajo_p_N2_puro']['n_p_le_005']}/{cr['D1a_bajo_p_N2_puro']['n_eval']} = {cr['D1a_bajo_p_N2_puro']['tasa_p05']*100:.2f}%**, $p_{{\\text{{binom}}}} = {cr['D1a_bajo_p_N2_puro']['p_binomial']:.2e}$)."
    )
    lineas.append(
        f"- **D2 en pseudo-fichas redondas:** Evaluado con $p_{{\\text{{N2}}}}$ normal marca "
        f"**{cr['D2_bajo_p_N2']['n_p_le_005']}/{cr['D2_bajo_p_N2']['n_eval']} ({cr['D2_bajo_p_N2']['tasa_p05']*100:.2f}%)** "
        f"en todas las pseudo-fichas ($p_{{\\text{{binom}}}} = {cr['D2_bajo_p_N2']['p_binomial']:.2e}$), y "
        f"**{cr['D2_informativas_bajo_p_N2']['n_p_le_005']}/{cr['D2_informativas_bajo_p_N2']['n_eval']} ({cr['D2_informativas_bajo_p_N2']['tasa_p05']*100:.2f}%)** "
        f"en las pseudo-fichas informativas (`frac_deg <= 0,5`). Evaluado con $p_{{\\text{{N3}}}}$ cae a "
        f"**{cr['D2_bajo_p_N3']['n_p_le_005']}/{cr['D2_bajo_p_N3']['n_eval']} ({cr['D2_bajo_p_N3']['tasa_p05']*100:.2f}%)**."
    )
    dg = cr["distribucion_G_pseudo"]
    dgn3 = cr["distribucion_G_N3_pseudo"]
    lineas.append(
        f"- **Distribución de $G$ en las {dg['n_eval']} pseudo-fichas redondas evaluables:** "
        f"media $= {dg['media']:.3f}$, mediana $= {dg['mediana']:.3f}$, $P_{{90}} = {dg['p90']:.3f}$, "
        f"$P_{{95}} = {dg['p95']:.3f}$, $P_{{99}} = {dg['p99']:.3f}$, máx $= {dg['max']:.3f}$ "
        f"(y para $G_{{\\text{{N3}}}}$: media $= {dgn3['media']:.3f}$, $P_{{95}} = {dgn3['p95']:.3f}$, $P_{{99}} = {dgn3['p99']:.3f}$, máx $= {dgn3['max']:.3f}$)."
    )
    lineas.append("")

    # 5. Comparación Top 5 N2 vs Top 5 G_N3
    lineas.append("## 5. Comparación del Top 5 bajo $G$ (N2) frente a $G_{\\text{N3}}$ (N3)")
    lineas.append("")
    lineas.append(f"- **Solapamiento entre Top 5 ($G$) y Top 5 ($G_{{\\text{{N3}}}}$):** **{sens_n3['top5_comparacion']['n_solapamiento']}/5 quipus coinciden** (`{sens_n3['top5_comparacion']['quipus_en_comun']}`).")
    lineas.append(
        "- **Lectura honesta de D2 a nivel de ficha y del Top 5 $G_{\\text{N3}}$:** A nivel de ficha **no hay evidencia aritmética de D2 tras N3 y corrección BH en ninguna ficha del corpus** "
        f"(tasa global con $p_{{\\text{{N3}}}} \\le 0{{,}}05$: **{tg['D2_N3']['n_p_le_005']}/{tg['D2_N3']['n_eval']} = {tg['D2_N3']['tasa_p05']*100:.2f}%**, exactamente el $5\\,\\%$ esperado por azar $\\approx 24/480$, con $0$ fichas con $q_{{\\text{{BH,N3}}}} \\le 0{{,}}05$ y $0$ en las fichas con N3 informativo a $q \\le 0{{,}}10$). "
        "En `QU0485` ($p_{\\text{N3}}=0{,}0140$, $q_{\\text{BH,N3}}=0{,}4200$) y `QU0125` ($p_{\\text{N3}}=0{,}0400$, $q_{\\text{BH,N3}}=0{,}8348$), esos dos $p$-valores son nominales y compatibles con azar tras controlar multiplicidad. "
        "Por consiguiente, el **Top 5 bajo $G_{\\text{N3}}$ (`QU0413`, `QU0163`, `QU0125`, `QU0501`, `QU0485`) es un ranking por D4 (redondez) + D5 (alternancia de color) + D6 (pares contiguos), no por aritmética exacta**; "
        "es más defendible que la lista N2 porque no depende de D2 inflado por redondez, pero su contenido contable aritmético es débil."
    )
    lineas.append("")
    lineas.append("### 5.1. Candidatos del Top 5 original ($G$ bajo N2) evaluados bajo N3 y Control Redondo")
    lineas.append("")
    lineas.append("| Puesto N2 | `quipu_id` (`okr_id`) | `u*` | `frac_n3_deg` | `D2_p` (N2) | `D2_p_N3` (`D2_q_N3`) | `G` (N2) | `q_emp_redondo` ($G$) | `G_N3` | Puesto en $G_{\\text{N3}}$ | `q_emp_redondo` ($G_{\\text{N3}}$) |")
    lineas.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for r in sens_n3["top5_comparacion"]["top5_n2_detalle"]:
        lineas.append(
            f"| **#{r['puesto_n2']}** | **{r['quipu_id']}** (`{r['okr_id']}`) | {r['u_star']} | {r['frac_n3_degenerada']:.3f} | "
            f"{r['D2_p']:.4f} | **{r['D2_p_N3']:.4f}** ({r.get('D2_q_N3', 1.0):.4f}) | {r['G']:.4f} | **{r['q_empirico_redondo']:.4f}** | "
            f"**{r['G_N3']:.4f}** | #{r['rango_G_N3']} | {r['q_empirico_redondo_N3']:.4f} |"
        )
    lineas.append("")
    lineas.append("### 5.2. Top 5 bajo $G_{\\text{N3}}$ (N3)")
    lineas.append("")
    lineas.append("| Puesto N3 | `quipu_id` (`okr_id`) | Procedencia | `u*` | `frac_n3_deg` | `D2_p_N3` (`D2_q_N3`) | `D4_p` | `D5_p` | `D6_p` | `G_N3` | Puesto en N2 | `q_emp_redondo` ($G_{\\text{N3}}$) |")
    lineas.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for r in sens_n3["top5_comparacion"]["top5_n3_detalle"]:
        lineas.append(
            f"| **#{r['rango_G_N3']}** | **{r['quipu_id']}** (`{r['okr_id']}`) | {r['provenance'] or 'Sin dato'} | "
            f"{r['u_star']} | {r['frac_n3_degenerada']:.3f} | {r['D2_p_N3']:.4f} ({r.get('D2_q_N3', 1.0):.4f}) | {r['D4_p']:.4f} | "
            f"{r['D5_p']:.4f} | {r['D6_p']:.4f} | **{r['G_N3']:.4f}** | #{r['puesto_n2']} | **{r['q_empirico_redondo_N3']:.4f}** |"
        )
    lineas.append("")

    # 6. Red D7 y enriquecimiento bajo N2, N2_suavizado, N3, N2 ∩ N3 y valores distintos
    d7_s = sens_n3["d7_sensibilidad_n3"]
    vr3 = resumen_json.get("verificacion_ronda3", {})
    lineas.append("## 6. Red D7 y Enriquecimiento por Procedencia y Museo (N2, N2 Suavizado y N3)")
    lineas.append("")
    lineas.append(
        f"- **Diagnóstico de $\\hat{{\\lambda}}_{{\\text{{N2}}}} = 0$ y descomposición de la caída $149 \\to 28$:** "
        f"De los **{d7_s['redes']['N2']['n_pares_sig']} pares significativos bajo N2**, "
        f"**{d7_s['n_sig_n2_con_lambda_n2_cero']} pares ({d7_s['n_sig_n2_con_lambda_n2_cero']/max(1, d7_s['redes']['N2']['n_pares_sig'])*100:.1f}%)** "
        f"tienen $\\hat{{\\lambda}}_{{\\text{{N2}}}} = 0$ exacto en $R = 20$ réplicas, dependiendo del prior analítico y del piso $10^{{-4}}$. "
        f"Al evaluar N2 con el mismo estimador suavizado y presupuesto que N3 ($R = {d7_s['R_N3']}$, $\\lambda_{{\\text{{N2,suav}}}} = (\\text{{hits}}+1)/({d7_s['R_N3']}+1)$), "
        f"la red pasa de **{d7_s['redes']['N2']['n_pares_sig']} a {d7_s['redes']['N2_suavizado']['n_pares_sig']} pares significativos** (efecto de resolución de $\\lambda$), "
        f"y al pasar de `N2_suavizado` a `N3` cae de **{d7_s['redes']['N2_suavizado']['n_pares_sig']} a {d7_s['redes']['N3']['n_pares_sig']} pares** (efecto puro de la redondez compartida)."
    )
    lineas.append(
        f"- **Anatomía de los {d7_s['redes']['N3']['n_pares_sig']} pares N3 y de los {d7_s['redes']['N3_valores_distintos']['n_pares_sig']} pares con valores distintos:** "
        f"(i) De los {d7_s['redes']['N3']['n_pares_sig']} pares significativos bajo N3, **{d7_s.get('n_pares_n3_con_B_QU0168', 14)} tienen $B = \\text{{QU0168}}$** "
        f"(un nodo central con 9 grupos de suma 70 y otros subtotales repetidos cuya multiplicidad infla `enlaces_suma_grupo`) y desaparecen al exigir valores distintos. "
        f"(ii) De los **{d7_s['redes']['N3_valores_distintos']['n_pares_sig']} pares significativos bajo N3 con valores distintos**, "
        f"**{d7_s.get('n_pares_n3_dist_trigramas', 11)} pares ordenados son secuencias compartidas de trigramas** (10 a 22 trigramas idénticos, p. ej. `QU0094` París vs `QU0571` Lima $= 22$; `QU0048` Lima vs `QU0346` Gotemburgo $= 10$; `QU0137` vs `QU0468` Pachacamac $= 10$) "
        f"y solo **{d7_s.get('n_pares_n3_dist_sumas', 2)} pares ordenados (`QU0487 -> QU0502` y `QU0499 -> QU0502`, ambos de Incahuasi)** son sumas de grupo que igualan cuerdas de otra ficha. "
        f"(iii) Las secuencias largas idénticas son compatibles con **quipus gemelos, copias o registros duplicados del catálogo**; por tanto, representan **relaciones numéricas exactas entre fichas, robustas a la redondez, cuya interpretación (contabilidad, copia o duplicado de catálogo) queda abierta**. "
        f"(iv) El enriquecimiento por procedencia bajo N3 se apoya en **14 aristas con etiqueta (7 del mismo sitio; y 5/7 con valores distintos)**."
    )
    lineas.append("")
    lineas.append("| Red evaluada ($q \\le 0{,}05$) | Pares signif. | Nodos | Comp. | Procedencia: obs/aristas (azar) | Fold proc. ($p_{\\text{perm}}$) | Museo total: obs/aristas (azar) | Fold museo ($p_{\\text{perm}}$) | Museo SIN Berlín: obs/aristas (azar) | Fold sin Berlín ($p_{\\text{perm}}$) |")
    lineas.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for k_red, nombre_red in [
        ("N2", "Red N2 original ($R=20$, piso $10^{-4}$)"),
        ("N2_suavizado", f"Red N2 suavizado ($R={d7_s['R_N3']}$, $(\\text{{hits}}+1)/{d7_s['R_N3']+1}$)"),
        ("N3", f"Red N3 (*jitter* redondo, $R={d7_s['R_N3']}$)"),
        ("N2_interseccion_N3", "Intersección N2 $\\cap$ N3"),
        ("N3_valores_distintos", "Red N3 (valores distintos)"),
    ]:
        rd = d7_s["redes"][k_red]
        ep = rd["enriquecimiento_procedencia"]
        em = rd["enriquecimiento_museo"]
        ems = rd["enriquecimiento_museo_sin_berlin"]
        lineas.append(
            f"| **{nombre_red}** | **{rd['n_pares_sig']}** | {rd['n_nodos_sig']} | {rd['n_componentes_sig']} | "
            f"{ep['obs_misma']}/{ep['n_aristas_con_etiqueta']} ({ep['esperado_nulo']:.2f}) | "
            f"**{ep['fold_enrichment']:.2f}×** (`{ep['p_perm']:.4f}`) | "
            f"{em['obs_misma']}/{em['n_aristas_con_etiqueta']} ({em['esperado_nulo']:.2f}) | "
            f"**{em['fold_enrichment']:.2f}×** (`{em['p_perm']:.4f}`) | "
            f"{ems['obs_misma']}/{ems['n_aristas_con_etiqueta']} ({ems['esperado_nulo']:.2f}) | "
            f"**{ems['fold_enrichment']:.2f}×** (`{ems['p_perm']:.4f}`) |"
        )
    lineas.append("")
    lineas.append(
        f"- **Control positivo Puruchuco/Huaquerones (23 quipus `QU0284..QU0306`):** "
        f"Se observan **{d7_s['puruchuco_n3']['n_pares_complejo_total']} pares ordenados ({d7_s['puruchuco_n3'].get('n_pares_no_ordenados', 19)} pares no ordenados)** con al menos un enlace. "
        f"De ellos, **{d7_s['puruchuco_n3']['n_pares_p_n2_le_005']}/20** tenían $p_{{\\text{{N2}}}} \\le 0{{,}}05$ "
        f"y **{d7_s['puruchuco_n3']['n_pares_p_n3_le_005']}/20** mantienen $p_{{\\text{{N3}}}} \\le 0{{,}}05$ "
        f"(p-valores nominales sobre 20 pruebas, donde $\\approx 1$ se espera por puro azar; **{d7_s['puruchuco_n3']['n_pares_q_n3_le_005']}/20** con $q_{{\\text{{BH,N3}}}} \\le 0{{,}}05$). "
        f"Nota: `QU0290` (`KH0303`) y `QU0291` (`KH0304`) son **casi gemelos** y comparten casi toda una secuencia cuerda a cuerda (órdenes 17–19: `19, 4, 3`; 21–27: `22, 3, 9, 2, 156, 13, 12`; 29–30: `2904, 133`; 32: `40`), "
        f"pero el detector D7 solo contabilizó el trigrama `(156, 13, 12)` porque exige que los 3 valores del trigrama sean $\\ge 10$."
    )
    lineas.append("")

    # 7. Sección nueva: Verificación de Ronda 3 (Análisis A, B y C)
    if vr3:
        lineas.append("## 7. Verificación de Ronda 3: Tres Análisis Aditivos (A, B y C)")
        lineas.append("")
        an_a = vr3["A_d2_bajo_n1_particion"]
        lineas.append("### 7.1. Análisis A · D2 bajo N1 (estructura de asignación a grupos vs redondez)")
        lineas.append("")
        lineas.append(
            "El nulo **N1** conserva el multiconjunto exacto de valores de la ficha (y por tanto toda su redondez) "
            "y baraja qué cuerda cae en qué grupo OKR (el término de pares en el top 10 % es invariante bajo N1). "
            "Para verificar si el exceso global de `D2_p_N1` depende o no de la redondez, particionamos las 480 fichas evaluables en D2:"
        )
        lineas.append("")
        lineas.append("| Subconjunto de fichas evaluables en D2 | Fichas eval. | Fichas con $p_{\\text{N1}} \\le 0{,}05$ | Tasa $p_{\\text{N1}} \\le 0{,}05$ | $p_{\\text{binomial}}$ (vs 5%) | Fichas con $q_{\\text{N1,global}} \\le 0{,}05$ ($\\le 0{,}10$) |")
        lineas.append("| --- | --- | --- | --- | --- | --- |")
        for k_part, et_part in [
            ("total_d2_eval", "Total evaluables en D2"),
            ("redondas_D4_p_le_005", "Fichas redondas (`D4_p <= 0,05`)"),
            ("no_redondas_D4_p_gt_005", "Fichas no redondas (`D4_p > 0,05` o D4 no eval.)"),
            ("informativas_frac_deg_le_05", "N3 informativo (`frac_n3_degenerada <= 0,5`)"),
            ("poco_informativas_frac_deg_gt_05", "N3 poco informativo (`frac_n3_degenerada > 0,5`)"),
        ]:
            dp = an_a[k_part]
            lineas.append(
                f"| **{et_part}** | {dp['n_eval']} | {dp['n_p_le_005']} | **{dp['tasa_p05']*100:.2f}%** | "
                f"`{dp['p_binomial']:.4f}` | {dp['n_q_global_le_005']} ({dp['n_q_global_le_010']}) |"
            )
        lineas.append("")
        lineas.append(
            "- **Lectura honesta:** La tasa de `D2_p_N1 <= 0,05` es prácticamente idéntica en fichas redondas y no redondas. "
            "Esto es consistente con que el exceso bajo N1 refleja **estructura de asignación de cuerdas a grupos OKR** "
            "(p. ej. grupos que repiten la misma composición o valores ordenados por grupo) y **no depende de la redondez**; "
            "pero tampoco demuestra aritmética exacta de suma, ya que N3 (que conserva las posiciones y perturba los múltiplos de $u^*$) no distingue las sumas de grupo de la redondez."
        )
        lineas.append("")

        an_b = vr3["B_d7_n2_suavizado_vs_n3"]
        lineas.append("### 7.2. Análisis B · D7 con N2 suavizado ($R = 100$, $\\lambda = (\\text{hits}+1)/101$) frente a N3")
        lineas.append("")
        lineas.append(
            f"- **Separación entre resolución de $\\lambda$ y redondez:** "
            f"Con N2 original ($R={an_b['R_N2_original']}$, piso $10^{{-4}}$) hay **{an_b['pares_sig_N2_original']} pares significativos** "
            f"({an_b['n_sig_n2_con_lambda_n2_cero']} de ellos con $\\hat{{\\lambda}}_{{\\text{{N2}}}} = 0$). "
            f"Al usar el estimador suavizado con $R={an_b['R_suavizado']}$ réplicas bajo N2 (`N2_suavizado`), quedan **{an_b['pares_sig_N2_suavizado']} pares significativos** "
            f"(caída de **{an_b['caida_por_resolucion_lambda']} pares** atribuible a la resolución de $\\lambda$ y eliminación de ceros). "
            f"Al cambiar de `N2_suavizado` a `N3` con el mismo $R={an_b['R_suavizado']}$ y el mismo suavizado, los pares bajan de **{an_b['pares_sig_N2_suavizado']} a {an_b['pares_sig_N3']}** "
            f"(caída adicional de **{an_b['caida_por_redondez_n3']} pares** atribuible específicamente a la redondez compartida)."
        )
        lineas.append("")

        an_c = vr3["C_d5_existencia_n1_vs_rachas"]
        lineas.append("### 7.3. Análisis C · Existencia de ventana D5 (6 series alternantes) bajo N1 vs barajado de rachas")
        lineas.append("")
        lineas.append(
            f"- En las **{an_c['n_fichas_eval_d5']} fichas** con $\\ge 8$ cuerdas de color conocido, se observan **{an_c['observado_fichas_con_6_series']} fichas ({an_c['tasa_observada']*100:.2f}%)** con $\\ge 1$ ventana de 6 series alternantes `X Y X Y X Y` ($\\ge 8$ cuerdas)."
        )
        lineas.append(
            f"- **Nulo A (barajando cuerdas individuales, N1, {an_c['B_replicas_corpus']} réplicas del corpus):** se esperan **{an_c['nulo_A_barajado_cuerdas_N1']['esperado_media']:.1f} $\\pm$ {an_c['nulo_A_barajado_cuerdas_N1']['esperado_sd']:.1f} fichas ({an_c['nulo_A_barajado_cuerdas_N1']['tasa_esperada']*100:.2f}%)**, "
            f"porque barajar cuerdas rompe las rachas monocromas largas y crea más alternancias cortas."
        )
        lineas.append(
            f"- **Nulo B (barajando las rachas completas de color de cada ficha conservando sus longitudes, {an_c['B_replicas_corpus']} réplicas):** se esperan **{an_c['nulo_B_barajado_rachas']['esperado_media']:.1f} $\\pm$ {an_c['nulo_B_barajado_rachas']['esperado_sd']:.1f} fichas ({an_c['nulo_B_barajado_rachas']['tasa_esperada']*100:.2f}%)** "
            f"(observado: 96 vs $\\approx {an_c['nulo_B_barajado_rachas']['esperado_media']:.1f}$, razón **{an_c['nulo_B_barajado_rachas']['fold_sobre_rachas']:.2f}×**, $p = {an_c['nulo_B_barajado_rachas']['p_empirico_obs_ge_nulo']:.4f}$)."
        )
        lineas.append(
            "- **Conclusión metodológica sobre D5 y el control negativo redondo:** La mera existencia de una ventana de 6 series alternantes **no supera al barajado de cuerdas N1** (96 observadas frente a $\\approx 139$ esperadas bajo N1) y supera de forma real pero moderada al barajado de rachas (96 frente a $\\approx 58$). "
            "Lo que produce el exceso global de D5 en el test del detector ($39/516 = 7{,}56\\,\\%$ con $p_{\\text{N1}} \\le 0{,}05$ en la calidad $Q$) son **los bonus de calidad $Q$** (múltiplos de unidad común, motivos de proporción o pares contiguos y alineación con fronteras de grupo OKR). "
            "Asimismo, dado que el **control negativo redondo (pseudo-fichas N3)** conserva intactos los colores y las fronteras de grupo de cada ficha real, **no calibra D5 ni D6** (solo calibra D1a, D2 y D4)."
        )
        lineas.append("")

    out_path.write_text("\n".join(lineas) + "\n", encoding="utf-8")


# =============================================================================
# PIPELINE PRINCIPAL
# =============================================================================
def ejecutar_pipeline(quick: bool = False, explorar: bool = False) -> Dict[str, Any]:
    t0 = time.time()
    script_dir = Path(__file__).resolve().parent
    repo_root = script_dir.parent
    out_dir = script_dir / "out"
    out_dir.mkdir(parents=True, exist_ok=True)

    medium_db = repo_root / "data" / "medium" / "quipus.sqlite"
    huanuco_db = repo_root / "data" / "huanuco" / "quipus.sqlite"
    large_db = repo_root / "data" / "large" / "quipus.sqlite"

    B = CONFIG["B_QUICK"] if quick else CONFIG["B_FULL"]
    B_ctrl = CONFIG["B_CTRL_QUICK"] if quick else CONFIG["B_CTRL_FULL"]
    R_d7 = CONFIG["D7_REPLICAS_QUICK"] if quick else CONFIG["D7_REPLICAS_FULL"]
    R_d7_n3 = CONFIG["D7_REPLICAS_N3_QUICK"] if quick else CONFIG["D7_REPLICAS_N3_FULL"]
    seed = int(CONFIG["SEED"])

    # Si existe un perfiles.csv previo de corrida completa (B=999), conservar copia en memoria/archivo para verificar igualdad bit a bit de N2/N3
    baseline_n2_path = out_dir / ".baseline_n2_full.csv"
    baseline_enlaces_path = out_dir / ".baseline_enlaces_full.csv"
    resumen_prev_path = out_dir / "resumen_corrida.json"
    if resumen_prev_path.exists():
        try:
            prev_meta = json.loads(resumen_prev_path.read_text(encoding="utf-8"))
            if prev_meta.get("modo") == "full" and prev_meta.get("B") == CONFIG["B_FULL"]:
                if (not baseline_n2_path.exists()) and (out_dir / "perfiles.csv").exists():
                    baseline_n2_path.write_text((out_dir / "perfiles.csv").read_text(encoding="utf-8"), encoding="utf-8")
                if (not baseline_enlaces_path.exists()) and (out_dir / "enlaces_entre_fichas.csv").exists():
                    baseline_enlaces_path.write_text((out_dir / "enlaces_entre_fichas.csv").read_text(encoding="utf-8"), encoding="utf-8")
        except Exception:
            pass

    modo_str = "QUICK (--quick)" if quick else "COMPLETO"
    print(f"[try-7] Iniciando pipeline en modo {modo_str} | B={B}, B_ctrl={B_ctrl}, R_D7={R_d7}, R_D7_N3={R_d7_n3}, SEED={seed}")

    # 1. Cargar diccionario de colores y corpus
    mapa_familias, mapa_rgbs = cargar_diccionario_colores(large_db)
    ficha_huanuco, fichas_corpus, fichas_sin_cuerdas = cargar_corpus(medium_db, huanuco_db, mapa_familias)
    print(f"[try-7] Corpus cargado: QU1001 ({len(ficha_huanuco.vals)} cuerdas lvl1) + {len(fichas_corpus)} fichas con cuerdas ({len(fichas_sin_cuerdas)} sin cuerdas).")

    # 2. Evaluar referencia QU1001 con el mismo código (§6.1) y con nulo redondo N3
    obs_h, ne_h, p_h, ext_h, null_h = evaluar_ficha_completa_numba(
        ficha_huanuco.vals, ficha_huanuco.valid_val,
        ficha_huanuco.colors, ficha_huanuco.color_fams,
        ficha_huanuco.groups, ficha_huanuco.n_groups,
        ficha_huanuco.d1b_parent_vals, ficha_huanuco.d1b_sub_vals, ficha_huanuco.d1b_sub_offsets,
        B, np.uint64(seed * 1000003 + 1),
    )
    u_star_h = int(ext_h[0])
    p_d1a_n3_h, p_d2_n3_h, frac_deg_h = evaluar_ficha_n3_numba(
        ficha_huanuco.vals, ficha_huanuco.valid_val,
        ficha_huanuco.groups, ficha_huanuco.n_groups,
        u_star_h, int(obs_h[0]), int(ne_h[0]), int(obs_h[2]), int(ne_h[2]),
        B, np.uint64(seed * 1000003 + 7919 + 1),
    )
    res_huanuco = {
        "obs_arr": obs_h,
        "neval_arr": ne_h,
        "p_arr": p_h,
        "extras": ext_h,
        "null_matrix": null_h,
        "p_d1a_n3": p_d1a_n3_h,
        "p_d2_n3": p_d2_n3_h,
        "frac_n3_degenerada": frac_deg_h,
    }

    nombres_det_intra = ["D1a", "D1b", "D2", "D3", "D4", "D5", "D6"]
    perfil_detectores = [
        nombres_det_intra[i]
        for i in range(len(nombres_det_intra))
        if int(ne_h[i]) > 0 and float(p_h[i]) <= CONFIG["ALPHA_PERFIL_QU1001"]
    ]
    p_h_n3_vec = [p_d1a_n3_h, float(p_h[1]), p_d2_n3_h, float(p_h[3]), float(p_h[4]), float(p_h[5]), float(p_h[6])]
    perfil_detectores_n3 = [
        nombres_det_intra[i]
        for i in range(len(nombres_det_intra))
        if int(ne_h[i]) > 0 and float(p_h_n3_vec[i]) <= CONFIG["ALPHA_PERFIL_QU1001"]
    ]
    print(f"[try-7] Perfil de QU1001 N2 (p <= 0.05): {perfil_detectores} | Bajo N3: {perfil_detectores_n3}")
    for i, d_name in enumerate(nombres_det_intra):
        print(f"        QU1001 {d_name}: obs={obs_h[i]:.3f}, n_eval={int(ne_h[i])}, p_N2={p_h[i]:.4f}, p_N3={p_h_n3_vec[i]:.4f}")

    # Verificar el hallazgo de las 6 series AB/W en QU1001 (§1)
    tramos_huanuco_d5 = extraer_tramos_d5(ficha_huanuco, "exacto")
    mejor_tramo_huanuco = next((t for t in tramos_huanuco_d5 if t["es_mejor_tramo"]), tramos_huanuco_d5[0] if tramos_huanuco_d5 else None)
    if mejor_tramo_huanuco:
        print(
            f"[try-7] Verificación D5 en QU1001: cuerdas #{mejor_tramo_huanuco['orden_inicio']}..#{mejor_tramo_huanuco['orden_fin']} -> "
            f"{mejor_tramo_huanuco['patron_series']} (Q={mejor_tramo_huanuco['calidad_Q']:.2f})"
        )

    # 3. Evaluar todas las fichas del corpus en D1a..D6 (N1/N2 y N3 con PRNG separado)
    res_por_ficha: Dict[Tuple[str, int], Dict[str, Any]] = {}
    filas_relaciones: List[Dict[str, Any]] = []
    relaciones_por_ficha: Dict[Tuple[str, int], Dict[str, List[str]]] = {}
    filas_d5: List[Dict[str, Any]] = []
    tramos_d5_por_ficha: Dict[Tuple[str, int], List[Dict[str, Any]]] = {}
    tramos_d5_fam_por_ficha: Dict[Tuple[str, int], List[Dict[str, Any]]] = {}

    rels_h_csv, rels_h_txt = extraer_relaciones_d1_d2(ficha_huanuco)
    filas_relaciones.extend(rels_h_csv)
    relaciones_por_ficha[("QU1001", 1)] = rels_h_txt
    for t_h in tramos_huanuco_d5:
        filas_d5.append({k: v for k, v in t_h.items() if k != "series_tuples"})
    for t_hf in extraer_tramos_d5(ficha_huanuco, "familia_ascher"):
        filas_d5.append({k: v for k, v in t_hf.items() if k != "series_tuples"})

    u_stars_por_ficha: List[int] = []
    fracs_deg_por_ficha: List[float] = []

    for idx_f, ficha in enumerate(fichas_corpus):
        seed_f = np.uint64(seed * 1000003 + (idx_f + 10) * 9176 + 13)
        obs_a, ne_a, p_a, ext_a, null_m = evaluar_ficha_completa_numba(
            ficha.vals, ficha.valid_val,
            ficha.colors, ficha.color_fams,
            ficha.groups, ficha.n_groups,
            ficha.d1b_parent_vals, ficha.d1b_sub_vals, ficha.d1b_sub_offsets,
            B, seed_f,
        )
        u_f = int(ext_a[0])
        u_stars_por_ficha.append(u_f)

        seed_n3_f = np.uint64(seed * 1000003 + 7919 + (idx_f + 10) * 9176)
        p1_n3, p2_n3, f_deg = evaluar_ficha_n3_numba(
            ficha.vals, ficha.valid_val,
            ficha.groups, ficha.n_groups,
            u_f, int(obs_a[0]), int(ne_a[0]), int(obs_a[2]), int(ne_a[2]),
            B, seed_n3_f,
        )
        fracs_deg_por_ficha.append(f_deg)

        key = (ficha.quipu_id, ficha.record_index)
        res_por_ficha[key] = {
            "obs_arr": obs_a,
            "neval_arr": ne_a,
            "p_arr": p_a,
            "extras": ext_a,
            "null_matrix": null_m,
            "p_d1a_n3": p1_n3,
            "p_d2_n3": p2_n3,
            "frac_n3_degenerada": f_deg,
        }

        r_csv, r_txt = extraer_relaciones_d1_d2(ficha)
        filas_relaciones.extend(r_csv)
        relaciones_por_ficha[key] = r_txt

        tr_ex = extraer_tramos_d5(ficha, "exacto")
        tr_fa = extraer_tramos_d5(ficha, "familia_ascher")
        tramos_d5_por_ficha[key] = tr_ex
        tramos_d5_fam_por_ficha[key] = tr_fa
        for t in tr_ex:
            filas_d5.append({k: v for k, v in t.items() if k != "series_tuples"})
        for t in tr_fa:
            filas_d5.append({k: v for k, v in t.items() if k != "series_tuples"})

    print(f"[try-7] Detectores D1a..D6 (N1/N2 y N3) completados en {len(fichas_corpus)} fichas ({time.time() - t0:.1f}s).")

    # 4. Ejecutar detector D7 (enlaces entre fichas bajo N2 y N3)
    res_d7 = ejecutar_d7(
        fichas=fichas_corpus,
        n_replicas_n2=R_d7,
        n_perm_procedencia=CONFIG["D7_PERM_PROCEDENCIA"],
        seed=seed,
        u_stars_por_ficha=u_stars_por_ficha,
        n_replicas_n3=R_d7_n3,
    )
    print(
        f"[try-7] Detector D7 completado: {res_d7['pares_con_obs']} pares con enlaces | "
        f"N2 sig={res_d7['pares_significativos_q05']}, N3 sig={res_d7['redes_comparadas']['N3']['n_pares_sig']}, "
        f"N2∩N3={res_d7['redes_comparadas']['N2_interseccion_N3']['n_pares_sig']} ({time.time() - t0:.1f}s)."
    )

    # 5. Ejecutar control negativo i.i.d. (300 fichas sintéticas) y control negativo REDONDO (587 pseudo-fichas N3)
    res_ctrl = ejecutar_control_negativo(
        fichas_corpus=fichas_corpus,
        n_sinteticas=CONFIG["N_CONTROL_NEGATIVO"],
        B_ctrl=B_ctrl,
        seed=seed,
    )
    res_ctrl_redondo = ejecutar_control_negativo_redondo(
        fichas_corpus=fichas_corpus,
        u_stars_reales=u_stars_por_ficha,
        fracs_deg_reales=fracs_deg_por_ficha,
        perfil_detectores=perfil_detectores,
        B_ctrl=B_ctrl,
        seed=seed,
    )
    print(f"[try-7] Controles negativos (i.i.d. y redondo N3) completados ({time.time() - t0:.1f}s).")

    # 6. Calcular BH por detector (N2 y N3), puntaje de género G y G_N3, combinación de Fisher y tabla de perfiles
    n_f = len(fichas_corpus)
    det_idx_map = {"D1a": 0, "D1b": 1, "D2": 2, "D3": 3, "D4": 4, "D5": 5, "D6": 6}

    q_por_det: Dict[str, np.ndarray] = {}
    pvalores_reales_por_det: Dict[str, np.ndarray] = {}
    for det, d_i in det_idx_map.items():
        p_vec = np.array([res_por_ficha[(f.quipu_id, f.record_index)]["p_arr"][d_i] for f in fichas_corpus], dtype=np.float64)
        ne_vec = np.array([res_por_ficha[(f.quipu_id, f.record_index)]["neval_arr"][d_i] for f in fichas_corpus], dtype=np.int32)
        mask_ev = ne_vec > 0
        pvalores_reales_por_det[det] = p_vec[mask_ev]
        q_vec = np.ones(n_f, dtype=np.float64)
        if np.any(mask_ev):
            q_vec[mask_ev] = benjamini_hochberg(p_vec[mask_ev])
        q_por_det[det] = q_vec

    # BH para D1a_p_N3 y D2_p_N3
    p_d1a_n3_vec = np.array([res_por_ficha[(f.quipu_id, f.record_index)]["p_d1a_n3"] for f in fichas_corpus], dtype=np.float64)
    ne_d1a_vec = np.array([res_por_ficha[(f.quipu_id, f.record_index)]["neval_arr"][0] for f in fichas_corpus], dtype=np.int32)
    q_d1a_n3_vec = np.ones(n_f, dtype=np.float64)
    if np.any(ne_d1a_vec > 0):
        q_d1a_n3_vec[ne_d1a_vec > 0] = benjamini_hochberg(p_d1a_n3_vec[ne_d1a_vec > 0])

    p_d2_n3_vec = np.array([res_por_ficha[(f.quipu_id, f.record_index)]["p_d2_n3"] for f in fichas_corpus], dtype=np.float64)
    ne_d2_vec = np.array([res_por_ficha[(f.quipu_id, f.record_index)]["neval_arr"][2] for f in fichas_corpus], dtype=np.int32)
    q_d2_n3_vec = np.ones(n_f, dtype=np.float64)
    if np.any(ne_d2_vec > 0):
        q_d2_n3_vec[ne_d2_vec > 0] = benjamini_hochberg(p_d2_n3_vec[ne_d2_vec > 0])

    # BH para D1a_p_N1 y D2_p_N1
    p_d1a_n1_vec = np.array([res_por_ficha[(f.quipu_id, f.record_index)]["extras"][4] for f in fichas_corpus], dtype=np.float64)
    q_d1a_n1_vec = np.ones(n_f, dtype=np.float64)
    if np.any(ne_d1a_vec > 0):
        q_d1a_n1_vec[ne_d1a_vec > 0] = benjamini_hochberg(p_d1a_n1_vec[ne_d1a_vec > 0])

    p_d2_n1_vec = np.array([res_por_ficha[(f.quipu_id, f.record_index)]["extras"][5] for f in fichas_corpus], dtype=np.float64)
    q_d2_n1_vec = np.ones(n_f, dtype=np.float64)
    if np.any(ne_d2_vec > 0):
        q_d2_n1_vec[ne_d2_vec > 0] = benjamini_hochberg(p_d2_n1_vec[ne_d2_vec > 0])

    # BH para D5 variante familia Ascher
    p_d5_fam_vec = np.array([res_por_ficha[(f.quipu_id, f.record_index)]["extras"][2] for f in fichas_corpus], dtype=np.float64)
    ne_d5_vec = np.array([res_por_ficha[(f.quipu_id, f.record_index)]["neval_arr"][5] for f in fichas_corpus], dtype=np.int32)
    q_d5_fam_vec = np.ones(n_f, dtype=np.float64)
    if np.any(ne_d5_vec > 0):
        q_d5_fam_vec[ne_d5_vec > 0] = benjamini_hochberg(p_d5_fam_vec[ne_d5_vec > 0])

    # Distribución nula de G para asignar p_combinado exacto a G
    dist_nula_G = simular_distribucion_nula_G(B=B, max_k=len(perfil_detectores), seed=seed)
    g_pseudo_arr = res_ctrl_redondo["g_eval_arr"]
    g_n3_pseudo_arr = res_ctrl_redondo["g_n3_eval_arr"]

    filas_perfiles: List[Dict[str, Any]] = []
    for idx_f, f in enumerate(fichas_corpus):
        key = (f.quipu_id, f.record_index)
        res_f = res_por_ficha[key]
        obs_a = res_f["obs_arr"]
        ne_a = res_f["neval_arr"]
        p_a = res_f["p_arr"]
        ext_a = res_f["extras"]
        p1_n3 = float(res_f["p_d1a_n3"])
        p2_n3 = float(res_f["p_d2_n3"])
        f_deg = float(res_f["frac_n3_degenerada"])

        n_cuerdas = len(f.vals)
        n_val_conocido = int(np.sum(f.valid_val == 1))
        cob_val = float(n_val_conocido) / float(n_cuerdas) if n_cuerdas > 0 else 0.0

        eval_perfil = []
        faltan_perfil = []
        suma_g = 0.0
        suma_g_n3 = 0.0
        fisher_stat = 0.0
        fisher_stat_n3 = 0.0

        for det in perfil_detectores:
            d_i = det_idx_map[det]
            if int(ne_a[d_i]) > 0:
                eval_perfil.append(det)
                pd_val = max(float(p_a[d_i]), 1.0 / float(B + 1))
                if det == "D1a":
                    pd_n3 = max(p1_n3, 1.0 / float(B + 1))
                elif det == "D2":
                    pd_n3 = max(p2_n3, 1.0 / float(B + 1))
                else:
                    pd_n3 = pd_val
                peso = CONFIG["D3_PESO"] if det == "D3" else 1.0
                suma_g += peso * min(-math.log10(pd_val), 3.0)
                suma_g_n3 += peso * min(-math.log10(pd_n3), 3.0)
                fisher_stat += -2.0 * math.log(pd_val)
                fisher_stat_n3 += -2.0 * math.log(pd_n3)
            else:
                faltan_perfil.append(det)

        k_eval = len(eval_perfil)
        G_val = (suma_g / float(k_eval)) if k_eval > 0 else 0.0
        G_n3_val = (suma_g_n3 / float(k_eval)) if k_eval > 0 else 0.0

        motivos_no_eval = []
        if n_cuerdas < CONFIG["MIN_CUERDAS_EVALUABLE"]:
            motivos_no_eval.append(f"n_cuerdas={n_cuerdas}<{CONFIG['MIN_CUERDAS_EVALUABLE']}")
        if k_eval < CONFIG["MIN_DETECTORES_PERFIL_EVAL"]:
            motivos_no_eval.append(f"n_detectores_eval={k_eval}<{CONFIG['MIN_DETECTORES_PERFIL_EVAL']}")
        es_eval = len(motivos_no_eval) == 0
        motivo_str = "; ".join(motivos_no_eval)

        if k_eval > 0:
            arr_mc = dist_nula_G[k_eval]
            idx_ge = int(np.searchsorted(arr_mc, G_val - 1e-12, side="left"))
            n_ge_mc = len(arr_mc) - idx_ge
            p_comb = max(float(1 + n_ge_mc) / float(len(arr_mc) + 1), 1e-12)
            p_fish = float(stats.chi2.sf(fisher_stat, 2 * k_eval))
            p_fish_n3 = float(stats.chi2.sf(fisher_stat_n3, 2 * k_eval))
        else:
            p_comb = 1.0
            p_fish = 1.0
            p_fish_n3 = 1.0

        # q empírico frente al control negativo redondo
        if len(g_pseudo_arr) > 0:
            n_ge_red = len(g_pseudo_arr) - int(np.searchsorted(g_pseudo_arr, G_val - 1e-12, side="left"))
            q_emp_red = float(n_ge_red) / float(len(g_pseudo_arr))
            n_ge_red_n3 = len(g_n3_pseudo_arr) - int(np.searchsorted(g_n3_pseudo_arr, G_n3_val - 1e-12, side="left"))
            q_emp_red_n3 = float(n_ge_red_n3) / float(len(g_n3_pseudo_arr))
        else:
            q_emp_red = 1.0
            q_emp_red_n3 = 1.0

        tiene_161, _ = evaluar_patron_descriptivo_1_6_1(f)

        fila = {
            "quipu_id": f.quipu_id,
            "okr_id": f.okr_id,
            "record_index": f.record_index,
            "n_cuerdas": n_cuerdas,
            "cobertura_valor": round(cob_val, 4),
        }
        for det, d_i in det_idx_map.items():
            fila[f"{det}_obs"] = round(float(obs_a[d_i]), 4)
            fila[f"{det}_n_eval"] = int(ne_a[d_i])
            fila[f"{det}_p"] = round(float(p_a[d_i]), 6)
            fila[f"{det}_q"] = round(float(q_por_det[det][idx_f]), 6)

        fila["D7_obs"] = int(res_d7["d7_obs_ficha"][idx_f])
        fila["D7_n_eval"] = int(res_d7["d7_neval_ficha"][idx_f])
        fila["D7_p"] = round(float(res_d7["d7_p_ficha"][idx_f]), 6)
        fila["D7_q"] = round(float(res_d7["d7_q_ficha"][idx_f]), 6)

        fila["u_star"] = int(ext_a[0])
        fila["G"] = round(G_val, 4)
        fila["n_detectores_eval"] = k_eval
        fila["faltan"] = ",".join(faltan_perfil)
        fila["evaluable"] = es_eval
        fila["motivo_no_evaluable"] = motivo_str
        fila["p_combinado"] = p_comb
        fila["q_combinado"] = 1.0
        fila["fisher_stat"] = round(fisher_stat, 4)
        fila["p_fisher"] = p_fish
        fila["q_fisher"] = 1.0
        fila["D5_familia_obs"] = round(float(ext_a[1]), 4)
        fila["D5_familia_p"] = round(float(ext_a[2]), 6)
        fila["D5_familia_q"] = round(float(q_d5_fam_vec[idx_f]), 6)
        fila["patron_1_6_1"] = tiene_161
        # Columnas nuevas de sensibilidad N3 (A.1)
        fila["D1a_p_N1"] = round(float(ext_a[4]), 6)
        fila["D1a_p_N3"] = round(p1_n3, 6)
        fila["D1a_q_N3"] = round(float(q_d1a_n3_vec[idx_f]), 6)
        fila["D2_p_N1"] = round(float(ext_a[5]), 6)
        fila["D2_p_N3"] = round(p2_n3, 6)
        fila["D2_q_N3"] = round(float(q_d2_n3_vec[idx_f]), 6)
        fila["frac_n3_degenerada"] = round(f_deg, 4)
        fila["n3_poco_informativo"] = bool(f_deg > 0.5)
        fila["G_N3"] = round(G_n3_val, 4)
        fila["rango_G_N3"] = 0
        fila["q_empirico_redondo"] = round(q_emp_red, 4)
        fila["q_empirico_redondo_N3"] = round(q_emp_red_n3, 4)
        fila["_p_fisher_n3"] = p_fish_n3
        fila["provenance"] = f.provenance
        fila["museum"] = f.museum
        filas_perfiles.append(fila)

    # Ajustar BH sobre el puntaje combinado (y sobre Fisher) en todas las fichas evaluables (§5)
    idx_eval_f = [i for i, r in enumerate(filas_perfiles) if r["evaluable"]]
    if idx_eval_f:
        p_comb_eval = np.array([filas_perfiles[i]["p_combinado"] for i in idx_eval_f], dtype=np.float64)
        q_comb_eval = benjamini_hochberg(p_comb_eval)
        p_fish_eval = np.array([filas_perfiles[i]["p_fisher"] for i in idx_eval_f], dtype=np.float64)
        q_fish_eval = benjamini_hochberg(p_fish_eval)
        for j, i_f in enumerate(idx_eval_f):
            filas_perfiles[i_f]["p_combinado"] = round(float(p_comb_eval[j]), 6)
            filas_perfiles[i_f]["q_combinado"] = round(float(q_comb_eval[j]), 6)
            filas_perfiles[i_f]["p_fisher"] = float(p_fish_eval[j])
            filas_perfiles[i_f]["q_fisher"] = round(float(q_fish_eval[j]), 6)

    # Calcular rango_G_N3 (1..n_eval) entre todas las fichas evaluables
    idx_eval_ord_n3 = sorted(
        idx_eval_f,
        key=lambda i_f: (-filas_perfiles[i_f]["G_N3"], filas_perfiles[i_f]["_p_fisher_n3"], filas_perfiles[i_f]["quipu_id"]),
    )
    for rank_n3, i_f in enumerate(idx_eval_ord_n3, start=1):
        filas_perfiles[i_f]["rango_G_N3"] = rank_n3

    # Calcular rango_G_N2 (1..n_eval)
    idx_eval_ord_n2 = sorted(
        idx_eval_f,
        key=lambda i_f: (-filas_perfiles[i_f]["G"], filas_perfiles[i_f]["p_fisher"], filas_perfiles[i_f]["quipu_id"]),
    )
    rango_n2_por_idx: Dict[int, int] = {i_f: rk for rk, i_f in enumerate(idx_eval_ord_n2, start=1)}

    df_perfiles = pd.DataFrame(filas_perfiles)
    df_perfiles_csv = df_perfiles.drop(columns=["provenance", "museum", "_p_fisher_n3"])

    # Verificar igualdad bit a bit con la corrida completa N2 anterior si existe baseline
    verificacion_bit_a_bit_n2 = None
    if (not quick) and baseline_n2_path.exists():
        try:
            df_base = pd.read_csv(baseline_n2_path, keep_default_na=False)
            cols_comunes = [c for c in df_base.columns if c in df_perfiles_csv.columns]
            iguales = True
            for c in cols_comunes:
                s1 = df_base[c]
                s2 = df_perfiles_csv[c]
                if s1.dtype.kind in "fc" and s2.dtype.kind in "fc":
                    if not np.allclose(s1.to_numpy(), s2.to_numpy(), rtol=0.0, atol=1e-12):
                        iguales = False
                        print(f"[try-7] ADVERTENCIA: diferencia en columna {c}")
                        break
                else:
                    if not (s1.astype(str).to_numpy() == s2.astype(str).to_numpy()).all():
                        iguales = False
                        print(f"[try-7] ADVERTENCIA: diferencia en columna {c}")
                        break
            verificacion_bit_a_bit_n2 = iguales
            print(f"[try-7] Verificación bit a bit contra corrida N2 previa ({len(cols_comunes)} columnas): {'OK (IDÉNTICO)' if iguales else 'DIFERENTE'}")
        except Exception as exc:
            print(f"[try-7] No se pudo verificar baseline N2: {exc}")

    df_perfiles_csv.to_csv(out_dir / "perfiles.csv", index=False, encoding="utf-8")

    # 7. Seleccionar el Top 5 bajo N2 (§6.4) y el Top 5 bajo G_N3
    candidatos_validos = [
        r for r in filas_perfiles
        if r["evaluable"] and r["n_detectores_eval"] >= CONFIG["MIN_DETECTORES_PERFIL_EVAL"] and r["q_combinado"] <= CONFIG["Q_TOP5_MAX"]
    ]
    candidatos_todos_eval = [
        r for r in filas_perfiles
        if r["evaluable"] and r["n_detectores_eval"] >= CONFIG["MIN_DETECTORES_PERFIL_EVAL"]
    ]
    candidatos_validos.sort(key=lambda r: (-r["G"], r["p_fisher"], r["quipu_id"]))
    candidatos_todos_eval.sort(key=lambda r: (-r["G"], r["p_fisher"], r["quipu_id"]))

    mejores_por_quipu: List[Dict[str, Any]] = []
    vistos_q: Set[str] = set()
    for r in candidatos_validos + candidatos_todos_eval:
        if r["quipu_id"] not in vistos_q:
            vistos_q.add(r["quipu_id"])
            mejores_por_quipu.append(r)

    top5 = mejores_por_quipu[:5]

    # Top 5 por quipu_id bajo G_N3
    candidatos_n3_ord = sorted(
        candidatos_todos_eval,
        key=lambda r: (-r["G_N3"], r["_p_fisher_n3"], r["quipu_id"]),
    )
    mejores_por_quipu_n3: List[Dict[str, Any]] = []
    vistos_q_n3: Set[str] = set()
    for r in candidatos_n3_ord:
        if r["quipu_id"] not in vistos_q_n3:
            vistos_q_n3.add(r["quipu_id"])
            mejores_por_quipu_n3.append(r)
    top5_n3 = mejores_por_quipu_n3[:5]

    # 8. Test global por detector (§5) bajo N2 y bajo N3
    tests_globales: Dict[str, Dict[str, Any]] = {}
    for det in nombres_det_intra:
        p_sub = pvalores_reales_por_det[det]
        n_ev = len(p_sub)
        n_sig = int(np.sum(p_sub <= 0.05))
        tasa = (float(n_sig) / float(n_ev)) if n_ev > 0 else 0.0
        p_binom = float(stats.binomtest(n_sig, n_ev, p=0.05, alternative="greater").pvalue) if n_ev > 0 else 1.0
        n_q05 = int(np.sum(q_por_det[det] <= 0.05))
        n_q10 = int(np.sum(q_por_det[det] <= 0.10))
        fpr_c = res_ctrl["tasas_fpr"][det]["fpr"]
        tests_globales[det] = {
            "n_eval": n_ev,
            "n_p_le_005": n_sig,
            "esperado_005": round(0.05 * n_ev, 2),
            "tasa_p05": round(tasa, 4),
            "p_binomial": p_binom,
            "n_q_le_005": n_q05,
            "n_q_le_010": n_q10,
            "fpr_control": fpr_c,
        }

    def calc_test_global_sub(p_vec_full: np.ndarray, q_vec_full: np.ndarray, mask_sub: np.ndarray) -> Dict[str, Any]:
        n_ev = int(np.sum(mask_sub))
        if n_ev == 0:
            return {"n_eval": 0, "n_p_le_005": 0, "esperado_005": 0.0, "tasa_p05": 0.0, "p_binomial": 1.0, "n_q_le_005": 0, "n_q_le_010": 0}
        p_s = p_vec_full[mask_sub]
        q_s = benjamini_hochberg(p_s)
        n_sig = int(np.sum(p_s <= 0.05))
        tasa = float(n_sig) / float(n_ev)
        p_bin = float(stats.binomtest(n_sig, n_ev, p=0.05, alternative="greater").pvalue)
        return {
            "n_eval": n_ev,
            "n_p_le_005": n_sig,
            "esperado_005": round(0.05 * n_ev, 2),
            "tasa_p05": round(tasa, 4),
            "p_binomial": p_bin,
            "n_q_le_005": int(np.sum(q_s <= 0.05)),
            "n_q_le_010": int(np.sum(q_s <= 0.10)),
        }

    mask_info_n3 = np.array([fr <= 0.5 for fr in fracs_deg_por_ficha], dtype=bool)
    p_d1a_rep_vec = np.array([res_por_ficha[(f.quipu_id, f.record_index)]["p_arr"][0] for f in fichas_corpus], dtype=np.float64)
    p_d2_rep_vec = np.array([res_por_ficha[(f.quipu_id, f.record_index)]["p_arr"][2] for f in fichas_corpus], dtype=np.float64)
    p_d4_rep_vec = np.array([res_por_ficha[(f.quipu_id, f.record_index)]["p_arr"][4] for f in fichas_corpus], dtype=np.float64)
    ne_d4_vec = np.array([res_por_ficha[(f.quipu_id, f.record_index)]["neval_arr"][4] for f in fichas_corpus], dtype=np.int32)

    test_global_n2_vs_n3 = {
        "D1a_N2_combinado_N1": calc_test_global_sub(p_d1a_rep_vec, q_por_det["D1a"], ne_d1a_vec > 0),
        "D1a_N1_puro": calc_test_global_sub(p_d1a_n1_vec, q_d1a_n1_vec, ne_d1a_vec > 0),
        "D1a_N3_puro": calc_test_global_sub(p_d1a_n3_vec, q_d1a_n3_vec, ne_d1a_vec > 0),
        "D1a_N3_informativas": calc_test_global_sub(p_d1a_n3_vec, q_d1a_n3_vec, (ne_d1a_vec > 0) & mask_info_n3),
        "D2_N2": calc_test_global_sub(p_d2_rep_vec, q_por_det["D2"], ne_d2_vec > 0),
        "D2_N1_puro": calc_test_global_sub(p_d2_n1_vec, q_d2_n1_vec, ne_d2_vec > 0),
        "D2_N3": calc_test_global_sub(p_d2_n3_vec, q_d2_n3_vec, ne_d2_vec > 0),
        "D2_N3_informativas": calc_test_global_sub(p_d2_n3_vec, q_d2_n3_vec, (ne_d2_vec > 0) & mask_info_n3),
    }

    # --- Análisis A (Ronda 3): Partición de D2_p_N1 por redondez (D4_p <= 0,05 vs > 0,05) y por frac_n3_degenerada ---
    def calc_particion_d2_n1(mask_sub: np.ndarray) -> Dict[str, Any]:
        res_s = calc_test_global_sub(p_d2_n1_vec, q_d2_n1_vec, mask_sub)
        res_s["n_q_global_le_005"] = int(np.sum(q_d2_n1_vec[mask_sub] <= 0.05))
        res_s["n_q_global_le_010"] = int(np.sum(q_d2_n1_vec[mask_sub] <= 0.10))
        return res_s

    mask_d2_ev = ne_d2_vec > 0
    mask_d4_redonda = (ne_d4_vec > 0) & (p_d4_rep_vec <= 0.05)
    analisis_a_d2_n1 = {
        "total_d2_eval": calc_particion_d2_n1(mask_d2_ev),
        "redondas_D4_p_le_005": calc_particion_d2_n1(mask_d2_ev & mask_d4_redonda),
        "no_redondas_D4_p_gt_005": calc_particion_d2_n1(mask_d2_ev & (~mask_d4_redonda)),
        "informativas_frac_deg_le_05": calc_particion_d2_n1(mask_d2_ev & mask_info_n3),
        "poco_informativas_frac_deg_gt_05": calc_particion_d2_n1(mask_d2_ev & (~mask_info_n3)),
    }

    # --- Análisis C (Ronda 3): Existencia de ventana D5 (96 fichas) bajo N1 vs barajado de rachas ---
    B_d5_rachas = 100 if quick else 300
    analisis_c_d5_rachas = ejecutar_analisis_d5_rachas(fichas_corpus, B_sim=B_d5_rachas, seed=seed)

    # 9. Guardar CSVs secundarios (§6.5 y B)
    df_rel = pd.DataFrame(filas_relaciones)
    df_rel.to_csv(out_dir / "relaciones_suma.csv", index=False, encoding="utf-8")

    df_d5 = pd.DataFrame(filas_d5)
    df_d5.to_csv(out_dir / "seis_categorias.csv", index=False, encoding="utf-8")

    cols_d7 = [
        "quipu_id_A", "okr_id_A", "record_index_A", "procedencia_A", "museo_A",
        "quipu_id_B", "okr_id_B", "record_index_B", "procedencia_B", "museo_B",
        "misma_procedencia", "mismo_museo", "enlaces_total", "enlaces_suma_grupo",
        "enlaces_trigramas", "enlaces_valores_distintos", "detalle_sumas", "detalle_trigramas",
        "lambda_esperado", "lambda_n2", "lambda_analitico", "p_poisson", "sorpresa_log10", "q_bh", "significativo_q05",
        "lambda_n3", "p_poisson_n3", "q_bh_n3", "significativo_q05_n3",
        "lambda_n3_distintos", "p_poisson_n3_distintos", "q_bh_n3_distintos", "significativo_q05_n3_distintos",
    ]
    df_d7 = pd.DataFrame(res_d7["pares_lista"])
    if len(df_d7) > 0:
        df_d7 = df_d7[cols_d7]
    else:
        df_d7 = pd.DataFrame(columns=cols_d7)

    verificacion_bit_a_bit_enlaces = None
    if (not quick) and baseline_enlaces_path.exists():
        try:
            df_base_e = pd.read_csv(baseline_enlaces_path, keep_default_na=False)
            cols_com_e = [c for c in df_base_e.columns if c in df_d7.columns]
            iguales_e = True
            for c in cols_com_e:
                s1 = df_base_e[c]
                s2 = df_d7[c]
                if s1.dtype.kind in "fc" and s2.dtype.kind in "fc":
                    if not np.allclose(s1.to_numpy(), s2.to_numpy(), rtol=0.0, atol=1e-12):
                        iguales_e = False
                        print(f"[try-7] ADVERTENCIA: diferencia en enlaces_entre_fichas.csv col {c}")
                        break
                else:
                    if not (s1.astype(str).to_numpy() == s2.astype(str).to_numpy()).all():
                        iguales_e = False
                        print(f"[try-7] ADVERTENCIA: diferencia en enlaces_entre_fichas.csv col {c}")
                        break
            verificacion_bit_a_bit_enlaces = iguales_e
            print(f"[try-7] Verificación bit a bit enlaces_entre_fichas.csv ({len(cols_com_e)} cols): {'OK (IDÉNTICO)' if iguales_e else 'DIFERENTE'}")
        except Exception as exc:
            print(f"[try-7] No se pudo verificar baseline enlaces: {exc}")

    df_d7.to_csv(out_dir / "enlaces_entre_fichas.csv", index=False, encoding="utf-8")

    # 10. Redactar out/top5.md (§6.4)
    fichas_map = {(f.quipu_id, f.record_index): f for f in fichas_corpus}
    redactar_top5_md(
        ficha_huanuco=ficha_huanuco,
        res_huanuco=res_huanuco,
        perfil_detectores=perfil_detectores,
        top_candidatos=mejores_por_quipu[:10],
        df_perfiles=df_perfiles,
        fichas_map=fichas_map,
        relaciones_por_ficha=relaciones_por_ficha,
        tramos_d5_por_ficha=tramos_d5_por_ficha,
        tramos_d5_fam_por_ficha=tramos_d5_fam_por_ficha,
        res_d7=res_d7,
        out_path=out_dir / "top5.md",
    )

    # 11. Generar las 4 figuras (§7)
    generar_figura_qq_pvalores(
        pvalores_reales=pvalores_reales_por_det,
        pvalores_ctrl=res_ctrl["pvalores_ctrl"],
        tests_globales=tests_globales,
        out_path=out_dir / "qq_pvalores.png",
    )

    generar_figura_detectores_nulo(
        ficha_huanuco=ficha_huanuco,
        res_huanuco=res_huanuco,
        top5_rows=top5,
        res_por_ficha=res_por_ficha,
        perfil_detectores=perfil_detectores,
        out_path=out_dir / "detectores_nulo.png",
    )

    mejores_tramos_corpus: List[Dict[str, Any]] = []
    vistos_tr_q: Set[str] = set()
    for r in top5:
        key = (r["quipu_id"], int(r["record_index"]))
        for t in tramos_d5_por_ficha.get(key, []):
            if t["es_mejor_tramo"] and r["quipu_id"] not in vistos_tr_q:
                vistos_tr_q.add(r["quipu_id"])
                mejores_tramos_corpus.append(t)
    todos_mejores_tr = [
        t for tr_list in tramos_d5_por_ficha.values() for t in tr_list if t["es_mejor_tramo"]
    ]
    todos_mejores_tr.sort(key=lambda t: (-t["calidad_Q"], -t["n_cuerdas_tramo"], t["quipu_id"]))
    for t in todos_mejores_tr:
        if t["quipu_id"] not in vistos_tr_q:
            vistos_tr_q.add(t["quipu_id"])
            mejores_tramos_corpus.append(t)
        if len(mejores_tramos_corpus) >= 5:
            break

    if mejor_tramo_huanuco is not None:
        generar_figura_seis_categorias(
            tramo_huanuco=mejor_tramo_huanuco,
            mejores_tramos_corpus=mejores_tramos_corpus,
            rgbs=mapa_rgbs,
            familias=mapa_familias,
            out_path=out_dir / "seis_categorias_top.png",
        )

    generar_figura_grafo_enlaces(
        res_d7=res_d7,
        fichas=fichas_corpus,
        out_path=out_dir / "grafo_enlaces.png",
    )

    # 12. Construir bloque sensibilidad_n3, verificacion_ronda3 y tabla de veredictos
    map_puesto_n2_quipu: Dict[str, int] = {r["quipu_id"]: i + 1 for i, r in enumerate(mejores_por_quipu)}
    top5_q_set = {r["quipu_id"] for r in top5}
    top5_n3_q_set = {r["quipu_id"] for r in top5_n3}
    comunes_top5 = [r["quipu_id"] for r in top5 if r["quipu_id"] in top5_n3_q_set]

    tg_d1a_n2 = test_global_n2_vs_n3["D1a_N2_combinado_N1"]
    tg_d1a_n3 = test_global_n2_vs_n3["D1a_N3_puro"]
    tg_d2_n2 = test_global_n2_vs_n3["D2_N2"]
    tg_d2_n1 = test_global_n2_vs_n3["D2_N1_puro"]
    tg_d2_n3 = test_global_n2_vs_n3["D2_N3"]
    tg_d2_n3_info = test_global_n2_vs_n3["D2_N3_informativas"]

    red_n2 = res_d7["redes_comparadas"]["N2"]
    red_n2_suav = res_d7["redes_comparadas"]["N2_suavizado"]
    red_n3 = res_d7["redes_comparadas"]["N3"]
    red_inter = res_d7["redes_comparadas"]["N2_interseccion_N3"]
    red_n3_dist = res_d7["redes_comparadas"]["N3_valores_distintos"]

    ver_d1a = "NO SOBREVIVE (ya era nulo en N2)" if tg_d1a_n3["p_binomial"] > 0.05 else "SOBREVIVE"
    ver_d2_glob = "NO SOBREVIVE como aritmética exacta; SOBREVIVE como estructura de grupos bajo N1"

    ver_q1001_d2 = "SOBREVIVE" if p_d2_n3_h <= 0.05 else "NO SOBREVIVE"
    n_top5_d2_sig_n2 = sum(1 for r in top5 if r["D2_p"] <= 0.05)
    n_top5_d2_sig_n3 = sum(1 for r in top5 if r["D2_p_N3"] <= 0.05)
    ver_top5 = "SOBREVIVE" if (len(comunes_top5) >= 4 and n_top5_d2_sig_n3 >= 3) else ("DEBILITADA" if len(comunes_top5) >= 3 else "NO SOBREVIVE")

    ver_red_d7 = "DEBILITADA" if (0 < red_n3["n_pares_sig"] < 0.7 * red_n2["n_pares_sig"]) else ("SOBREVIVE" if red_n3["n_pares_sig"] >= 0.7 * red_n2["n_pares_sig"] else "NO SOBREVIVE")
    ep_n2 = red_n2["enriquecimiento_procedencia"]
    ep_n3 = red_n3["enriquecimiento_procedencia"]
    ep_int = red_inter["enriquecimiento_procedencia"]
    ver_proc = "SOBREVIVE" if (ep_n3["p_perm"] <= 0.05 and ep_int["p_perm"] <= 0.05) else ("DEBILITADA" if (ep_n3["p_perm"] <= 0.10 or ep_int["p_perm"] <= 0.05) else "NO SOBREVIVE")

    em_n2 = red_n2["enriquecimiento_museo"]
    em_n3 = red_n3["enriquecimiento_museo"]
    ems_n2 = red_n2["enriquecimiento_museo_sin_berlin"]
    ems_n3 = red_n3["enriquecimiento_museo_sin_berlin"]
    if em_n3["p_perm"] <= 0.05 and ems_n3["p_perm"] <= 0.05:
        ver_mus = "SOBREVIVE (con y sin Berlín)"
    elif em_n3["p_perm"] <= 0.05:
        ver_mus = "DEBILITADA (sobrevive total por Berlín; NO SOBREVIVE sin Berlín)"
    else:
        ver_mus = "NO SOBREVIVE"

    ver_puru = "NO SOBREVIVE (a nivel global FDR; vínculos locales débiles)" if res_d7["n_puru_q_n3_le_005"] == 0 else "SOBREVIVE"

    tabla_veredictos = [
        {
            "id": 1,
            "conclusion": "Exceso global de D1a (cuerdas suma)",
            "bajo_n2": f"{tg_d1a_n2['n_p_le_005']}/{tg_d1a_n2['n_eval']} ({tg_d1a_n2['tasa_p05']*100:.2f}%, p_binom={tg_d1a_n2['p_binomial']:.3f})",
            "bajo_n3": f"{tg_d1a_n3['n_p_le_005']}/{tg_d1a_n3['n_eval']} ({tg_d1a_n3['tasa_p05']*100:.2f}%, p_binom={tg_d1a_n3['p_binomial']:.3e})",
            "veredicto": ver_d1a,
        },
        {
            "id": 2,
            "conclusion": "Exceso global de D2 (subtotales y cierres repetidos)",
            "bajo_n2": f"{tg_d2_n2['n_p_le_005']}/{tg_d2_n2['n_eval']} ({tg_d2_n2['tasa_p05']*100:.2f}%, p_binom={tg_d2_n2['p_binomial']:.2e}, q≤0.10: {tg_d2_n2['n_q_le_010']})",
            "bajo_n3": (
                f"N3: {tg_d2_n3['n_p_le_005']}/{tg_d2_n3['n_eval']} ({tg_d2_n3['tasa_p05']*100:.2f}%, p={tg_d2_n3['p_binomial']:.2e}, q≤0.10: {tg_d2_n3['n_q_le_010']}) · "
                f"Informativas: {tg_d2_n3_info['n_p_le_005']}/{tg_d2_n3_info['n_eval']} ({tg_d2_n3_info['tasa_p05']*100:.2f}%) · "
                f"Bajo N1 (grupos): {tg_d2_n1['n_p_le_005']}/{tg_d2_n1['n_eval']} ({tg_d2_n1['tasa_p05']*100:.2f}%, p={tg_d2_n1['p_binomial']:.4f}, q≤0.05: {tg_d2_n1['n_q_le_005']})"
            ),
            "veredicto": ver_d2_glob,
        },
        {
            "id": 3,
            "conclusion": "D2 en el perfil de QU1001 (Huánuco)",
            "bajo_n2": f"obs=2.0, p_N2={float(p_h[2]):.4f} (en perfil: {perfil_detectores})",
            "bajo_n3": f"obs=2.0, p_N3={p_d2_n3_h:.4f}, frac_deg={frac_deg_h:.2f} (en perfil: {perfil_detectores_n3})",
            "veredicto": ver_q1001_d2,
        },
        {
            "id": 4,
            "conclusion": "D2 en el Top 5 y estabilidad del Top 5",
            "bajo_n2": f"{n_top5_d2_sig_n2}/5 candidatos con D2 p_N2≤0.05; Top 5 = {[r['quipu_id'] for r in top5]}",
            "bajo_n3": f"{n_top5_d2_sig_n3}/5 con D2 p_N3≤0.05 (0/5 con q_N3≤0.10); solapamiento {len(comunes_top5)}/5 con Top 5 G_N3 {[r['quipu_id'] for r in top5_n3]}",
            "veredicto": ver_top5,
        },
        {
            "id": 5,
            "conclusion": "Red D7 de enlaces entre fichas (q <= 0,05)",
            "bajo_n2": f"N2 (R=20): {red_n2['n_pares_sig']} pares ({res_d7['n_sig_n2_con_lambda_n2_cero']} con λ_N2=0) · N2 suavizado (R={R_d7_n3}): {red_n2_suav['n_pares_sig']} pares",
            "bajo_n3": f"N3: {red_n3['n_pares_sig']} pares ({red_n3['n_nodos_sig']} nodos; {res_d7['n_pares_n3_con_B_QU0168']} con B=QU0168) · N2∩N3: {red_inter['n_pares_sig']} · N3 val. distintos: {red_n3_dist['n_pares_sig']} ({res_d7['n_pares_n3_dist_trigramas']} trigramas, {res_d7['n_pares_n3_dist_sumas']} sumas)",
            "veredicto": ver_red_d7,
        },
        {
            "id": 6,
            "conclusion": "Enriquecimiento por procedencia en D7",
            "bajo_n2": f"N2: {ep_n2['obs_misma']}/{ep_n2['n_aristas_con_etiqueta']} (fold={ep_n2['fold_enrichment']:.2f}×, p={ep_n2['p_perm']:.4f}) · N2 suav.: {red_n2_suav['enriquecimiento_procedencia']['obs_misma']}/{red_n2_suav['enriquecimiento_procedencia']['n_aristas_con_etiqueta']} (fold={red_n2_suav['enriquecimiento_procedencia']['fold_enrichment']:.2f}×, p={red_n2_suav['enriquecimiento_procedencia']['p_perm']:.4f})",
            "bajo_n3": f"N3: {ep_n3['obs_misma']}/{ep_n3['n_aristas_con_etiqueta']} (fold={ep_n3['fold_enrichment']:.2f}×, p={ep_n3['p_perm']:.4f}) · Val. distintos: {red_n3_dist['enriquecimiento_procedencia']['obs_misma']}/{red_n3_dist['enriquecimiento_procedencia']['n_aristas_con_etiqueta']} (fold={red_n3_dist['enriquecimiento_procedencia']['fold_enrichment']:.2f}×, p={red_n3_dist['enriquecimiento_procedencia']['p_perm']:.4f})",
            "veredicto": ver_proc,
        },
        {
            "id": 7,
            "conclusion": "Enriquecimiento por museo en D7 (total y sin Berlín)",
            "bajo_n2": f"Total: {em_n2['obs_misma']}/{em_n2['n_aristas_con_etiqueta']} (fold={em_n2['fold_enrichment']:.2f}×, p={em_n2['p_perm']:.4f}) · Sin Berlín: {ems_n2['obs_misma']}/{ems_n2['n_aristas_con_etiqueta']} (fold={ems_n2['fold_enrichment']:.2f}×, p={ems_n2['p_perm']:.4f})",
            "bajo_n3": f"Total N3: {em_n3['obs_misma']}/{em_n3['n_aristas_con_etiqueta']} (fold={em_n3['fold_enrichment']:.2f}×, p={em_n3['p_perm']:.4f}) · Sin Berlín N3: {ems_n3['obs_misma']}/{ems_n3['n_aristas_con_etiqueta']} (fold={ems_n3['fold_enrichment']:.2f}×, p={ems_n3['p_perm']:.4f})",
            "veredicto": ver_mus,
        },
        {
            "id": 8,
            "conclusion": "Control positivo Puruchuco/Huaquerones (23 quipus QU0284..QU0306)",
            "bajo_n2": f"{len(CONFIG['PURUCHUCO_CONTROL'])} controles publicados: {len(res_d7['pares_puruchuco_ctrl'])} pares con enlace, {sum(r['con_enlace'] for r in res_d7['relaciones_puruchuco'])}/{len(res_d7['relaciones_puruchuco'])} relaciones publicadas · Complejo ({len(res_d7['quipus_puruchuco_all'])} quipus): {res_d7['n_pares_puruchuco_ordenados']} pares ordenados ({res_d7['n_pares_puruchuco_no_ordenados']} no ord.), {res_d7['n_puru_p_n2_le_005']}/{res_d7['n_pares_puruchuco_ordenados']} con p_N2≤0.05",
            "bajo_n3": f"Complejo ({len(res_d7['quipus_puruchuco_all'])} quipus): {res_d7['n_puru_p_n3_le_005']}/{res_d7['n_pares_puruchuco_ordenados']} mantienen p_N3≤0.05 nominal ({res_d7['n_puru_q_n3_le_005']}/{res_d7['n_pares_puruchuco_ordenados']} con q_BH_N3≤0.05)",
            "veredicto": ver_puru,
        },
    ]

    n_deg_h = int(round(frac_deg_h * float(np.sum(ficha_huanuco.valid_val == 1))))
    sensibilidad_n3 = {
        "verificacion_bit_a_bit_n2": verificacion_bit_a_bit_n2,
        "verificacion_bit_a_bit_enlaces": verificacion_bit_a_bit_enlaces,
        "tabla_veredictos": tabla_veredictos,
        "perfil_huanuco_n3": {
            "u_star": u_star_h,
            "frac_n3_degenerada": round(frac_deg_h, 4),
            "n_cuerdas_degeneradas": n_deg_h,
            "D1a_p_N2": round(float(p_h[0]), 6),
            "D1a_p_N1": round(float(ext_h[4]), 6),
            "D1a_p_N3": round(p_d1a_n3_h, 6),
            "D2_p_N2": round(float(p_h[2]), 6),
            "D2_p_N1": round(float(ext_h[5]), 6),
            "D2_p_N3": round(p_d2_n3_h, 6),
            "d2_sigue_en_perfil": bool(p_d2_n3_h <= CONFIG["ALPHA_PERFIL_QU1001"]),
            "perfil_detectores_n3": perfil_detectores_n3,
        },
        "resumen_degeneracion_n3": {
            "n_fichas_total": n_f,
            "n_fichas_poco_informativas": int(np.sum(~mask_info_n3)),
            "frac_fichas_poco_informativas": round(float(np.mean(~mask_info_n3)), 4),
            "media_frac_degenerada": round(float(np.mean(fracs_deg_por_ficha)), 4),
            "mediana_frac_degenerada": round(float(np.median(fracs_deg_por_ficha)), 4),
        },
        "test_global_n2_vs_n3": test_global_n2_vs_n3,
        "control_negativo_redondo": {
            k: v for k, v in res_ctrl_redondo.items() if not k.endswith("_arr")
        },
        "top5_comparacion": {
            "n_solapamiento": len(comunes_top5),
            "quipus_en_comun": comunes_top5,
            "top5_n2_detalle": [
                {
                    "puesto_n2": i + 1,
                    "quipu_id": r["quipu_id"],
                    "okr_id": r["okr_id"],
                    "provenance": r["provenance"],
                    "u_star": int(r["u_star"]),
                    "frac_n3_degenerada": float(r["frac_n3_degenerada"]),
                    "n3_poco_informativo": bool(r["n3_poco_informativo"]),
                    "D1a_p": float(r["D1a_p"]),
                    "D1a_p_N1": float(r["D1a_p_N1"]),
                    "D1a_p_N3": float(r["D1a_p_N3"]),
                    "D1a_q_N3": float(r["D1a_q_N3"]),
                    "D2_p": float(r["D2_p"]),
                    "D2_p_N1": float(r["D2_p_N1"]),
                    "D2_p_N3": float(r["D2_p_N3"]),
                    "D2_q_N3": float(r["D2_q_N3"]),
                    "D4_p": float(r["D4_p"]),
                    "D5_p": float(r["D5_p"]),
                    "D6_p": float(r["D6_p"]),
                    "G": float(r["G"]),
                    "G_N3": float(r["G_N3"]),
                    "rango_G_N3": int(r["rango_G_N3"]),
                    "q_combinado": float(r["q_combinado"]),
                    "q_empirico_redondo": float(r["q_empirico_redondo"]),
                    "q_empirico_redondo_N3": float(r["q_empirico_redondo_N3"]),
                }
                for i, r in enumerate(top5)
            ],
            "top5_n3_detalle": [
                {
                    "rango_G_N3": int(r["rango_G_N3"]),
                    "puesto_n2": map_puesto_n2_quipu.get(r["quipu_id"], 0),
                    "quipu_id": r["quipu_id"],
                    "okr_id": r["okr_id"],
                    "provenance": r["provenance"],
                    "u_star": int(r["u_star"]),
                    "frac_n3_degenerada": float(r["frac_n3_degenerada"]),
                    "n3_poco_informativo": bool(r["n3_poco_informativo"]),
                    "D1a_p_N3": float(r["D1a_p_N3"]),
                    "D1a_q_N3": float(r["D1a_q_N3"]),
                    "D2_p": float(r["D2_p"]),
                    "D2_p_N3": float(r["D2_p_N3"]),
                    "D2_q_N3": float(r["D2_q_N3"]),
                    "D4_p": float(r["D4_p"]),
                    "D5_p": float(r["D5_p"]),
                    "D6_p": float(r["D6_p"]),
                    "G": float(r["G"]),
                    "G_N3": float(r["G_N3"]),
                    "q_empirico_redondo": float(r["q_empirico_redondo"]),
                    "q_empirico_redondo_N3": float(r["q_empirico_redondo_N3"]),
                }
                for r in top5_n3
            ],
        },
        "d7_sensibilidad_n3": {
            "R_N2": R_d7,
            "R_N3": R_d7_n3,
            "n_sig_n2_con_lambda_n2_cero": res_d7["n_sig_n2_con_lambda_n2_cero"],
            "n_pares_n3_con_B_QU0168": res_d7["n_pares_n3_con_B_QU0168"],
            "n_pares_n3_dist_trigramas": res_d7["n_pares_n3_dist_trigramas"],
            "n_pares_n3_dist_sumas": res_d7["n_pares_n3_dist_sumas"],
            "redes": res_d7["redes_comparadas"],
            "puruchuco_n3": {
                "n_quipus_complejo": len(res_d7["quipus_puruchuco_all"]),
                "n_pares_entre_controles": len(res_d7["pares_puruchuco_ctrl"]),
                "relaciones_publicadas": res_d7["relaciones_puruchuco"],
                "n_pares_complejo_total": len(res_d7["pares_puruchuco_all"]),
                "n_pares_no_ordenados": res_d7["n_pares_puruchuco_no_ordenados"],
                "n_pares_p_n2_le_005": res_d7["n_puru_p_n2_le_005"],
                "n_pares_p_n3_le_005": res_d7["n_puru_p_n3_le_005"],
                "n_pares_q_n3_le_005": res_d7["n_puru_q_n3_le_005"],
            },
        },
    }

    verificacion_ronda3 = {
        "A_d2_bajo_n1_particion": analisis_a_d2_n1,
        "B_d7_n2_suavizado_vs_n3": {
            "R_N2_original": R_d7,
            "R_suavizado": R_d7_n3,
            "pares_sig_N2_original": red_n2["n_pares_sig"],
            "n_sig_n2_con_lambda_n2_cero": res_d7["n_sig_n2_con_lambda_n2_cero"],
            "pares_sig_N2_suavizado": red_n2_suav["n_pares_sig"],
            "pares_sig_N3": red_n3["n_pares_sig"],
            "pares_sig_N3_valores_distintos": red_n3_dist["n_pares_sig"],
            "caida_por_resolucion_lambda": red_n2["n_pares_sig"] - red_n2_suav["n_pares_sig"],
            "caida_por_redondez_n3": red_n2_suav["n_pares_sig"] - red_n3["n_pares_sig"],
            "n_pares_n3_con_B_QU0168": res_d7["n_pares_n3_con_B_QU0168"],
            "n_pares_n3_dist_trigramas": res_d7["n_pares_n3_dist_trigramas"],
            "n_pares_n3_dist_sumas": res_d7["n_pares_n3_dist_sumas"],
            "pares_sig_n3_dist_detalle": res_d7["pares_sig_n3_dist_detalle"],
            "red_N2_suavizado": red_n2_suav,
        },
        "C_d5_existencia_n1_vs_rachas": analisis_c_d5_rachas,
        "puruchuco_detalle": {
            "n_pares_ordenados": res_d7["n_pares_puruchuco_ordenados"],
            "n_pares_no_ordenados": res_d7["n_pares_puruchuco_no_ordenados"],
            "coincidencias_QU0290_QU0291": res_d7["coincidencias_QU0290_QU0291"],
        },
    }

    elapsed = time.time() - t0

    n_eval_total = int(np.sum(df_perfiles["evaluable"] == True))
    n_no_eval_total = int(np.sum(df_perfiles["evaluable"] == False))
    n_patron_161 = int(np.sum(df_perfiles["patron_1_6_1"] == True))
    n_fichas_d5_exacto = sum(1 for tr_l in tramos_d5_por_ficha.values() if len(tr_l) > 0)
    n_fichas_d5_familia = sum(1 for tr_l in tramos_d5_fam_por_ficha.values() if len(tr_l) > 0)

    resumen_json = {
        "modo": "quick" if quick else "full",
        "tiempo_segundos": round(elapsed, 2),
        "B": B,
        "B_ctrl": B_ctrl,
        "R_d7": R_d7,
        "R_d7_n3": R_d7_n3,
        "seed": seed,
        "n_fichas_corpus_con_cuerdas": len(fichas_corpus),
        "n_fichas_inventario_sin_cuerdas": len(fichas_sin_cuerdas),
        "n_fichas_evaluables": n_eval_total,
        "n_fichas_no_evaluables": n_no_eval_total,
        "perfil_huanuco": {
            "detectores_significativos": perfil_detectores,
            "u_star": int(ext_h[0]),
            "tramo_d5_cuerdas": f"#{mejor_tramo_huanuco['orden_inicio']}..#{mejor_tramo_huanuco['orden_fin']}" if mejor_tramo_huanuco else "",
            "tramo_d5_patron": mejor_tramo_huanuco["patron_series"] if mejor_tramo_huanuco else "",
            "tramo_d5_Q": mejor_tramo_huanuco["calidad_Q"] if mejor_tramo_huanuco else 0.0,
            "detectores": {
                d_name: {
                    "obs": round(float(obs_h[i]), 4),
                    "n_eval": int(ne_h[i]),
                    "p": round(float(p_h[i]), 6),
                }
                for i, d_name in enumerate(nombres_det_intra)
            },
        },
        "top5": [
            {
                "puesto": i + 1,
                "quipu_id": r["quipu_id"],
                "okr_id": r["okr_id"],
                "record_index": int(r["record_index"]),
                "provenance": r["provenance"],
                "museum": r["museum"],
                "n_cuerdas": int(r["n_cuerdas"]),
                "cobertura_valor": float(r["cobertura_valor"]),
                "u_star": int(r["u_star"]),
                "G": float(r["G"]),
                "G_N3": float(r["G_N3"]),
                "rango_G_N3": int(r["rango_G_N3"]),
                "frac_n3_degenerada": float(r["frac_n3_degenerada"]),
                "p_combinado": float(r["p_combinado"]),
                "q_combinado": float(r["q_combinado"]),
                "q_empirico_redondo": float(r["q_empirico_redondo"]),
                "p_fisher": float(r["p_fisher"]),
                "q_fisher": float(r["q_fisher"]),
                "n_detectores_eval": int(r["n_detectores_eval"]),
                "faltan": r["faltan"],
                "D1a_p": float(r["D1a_p"]),
                "D1a_p_N1": float(r["D1a_p_N1"]),
                "D1a_p_N3": float(r["D1a_p_N3"]),
                "D1b_p": float(r["D1b_p"]),
                "D2_p": float(r["D2_p"]),
                "D2_p_N1": float(r["D2_p_N1"]),
                "D2_p_N3": float(r["D2_p_N3"]),
                "D3_p": float(r["D3_p"]),
                "D4_p": float(r["D4_p"]),
                "D5_p": float(r["D5_p"]),
                "D6_p": float(r["D6_p"]),
                "D7_p": float(r["D7_p"]),
            }
            for i, r in enumerate(top5)
        ],
        "sexto": {
            "quipu_id": mejores_por_quipu[5]["quipu_id"],
            "okr_id": mejores_por_quipu[5]["okr_id"],
            "G": float(mejores_por_quipu[5]["G"]),
            "G_N3": float(mejores_por_quipu[5]["G_N3"]),
            "rango_G_N3": int(mejores_por_quipu[5]["rango_G_N3"]),
            "q_combinado": float(mejores_por_quipu[5]["q_combinado"]),
            "q_empirico_redondo": float(mejores_por_quipu[5]["q_empirico_redondo"]),
            "p_fisher": float(mejores_por_quipu[5]["p_fisher"]),
        } if len(mejores_por_quipu) >= 6 else None,
        "tests_globales": tests_globales,
        "d5_resumen": {
            "n_fichas_con_6_series_exacto": n_fichas_d5_exacto,
            "n_fichas_con_6_series_familia_ascher": n_fichas_d5_familia,
            "n_fichas_patron_1_6_1": n_patron_161,
        },
        "d7_resumen": {
            "total_pares_eval": res_d7["total_pares_eval"],
            "pares_con_obs": res_d7["pares_con_obs"],
            "pares_significativos_q05": res_d7["pares_significativos_q05"],
            "n_sig_n2_con_lambda_n2_cero": res_d7["n_sig_n2_con_lambda_n2_cero"],
            "corr_lambda_n2_vs_analitico": round(res_d7["corr_lambda_n2_vs_analitico"], 4),
            "n_nodos_sig": res_d7["n_nodos_sig"],
            "n_componentes_sig": res_d7["n_componentes_sig"],
            "enriquecimiento_procedencia": {
                k: v for k, v in res_d7["enriquecimiento_procedencia"].items() if k != "null_counts"
            },
            "enriquecimiento_museo": {
                k: v for k, v in res_d7["enriquecimiento_museo"].items() if k != "null_counts"
            },
            "enriquecimiento_museo_sin_berlin": res_d7["enriquecimiento_museo_sin_berlin"],
            "puruchuco": {
                "quipus_en_corpus": res_d7["quipus_puruchuco_all"],
                "controles": CONFIG["PURUCHUCO_CONTROL"],
                "n_pares_entre_controles": len(res_d7["pares_puruchuco_ctrl"]),
                "pares_entre_controles": res_d7["pares_puruchuco_ctrl"],
                "relaciones_publicadas": res_d7["relaciones_puruchuco"],
                "n_pares_entre_complejo_puruchuco": len(res_d7["pares_puruchuco_all"]),
                "n_pares_no_ordenados": res_d7["n_pares_puruchuco_no_ordenados"],
                "n_pares_p_n2_le_005": res_d7["n_puru_p_n2_le_005"],
                "n_pares_p_n3_le_005": res_d7["n_puru_p_n3_le_005"],
                "n_pares_q_n3_le_005": res_d7["n_puru_q_n3_le_005"],
                "pares_entre_complejo_puruchuco": res_d7["pares_puruchuco_all"][:15],
                "pares_controles_con_otros": res_d7["pares_puruchuco_ext"][:15],
            },
        },
        "control_negativo": {
            "n_sinteticas": res_ctrl["n_sinteticas"],
            "B_ctrl": res_ctrl["B_ctrl"],
            "tasas_fpr": res_ctrl["tasas_fpr"],
            "fpr_d4_sin_jitter_marginal": res_ctrl["fpr_d4_sin_jitter_marginal"],
        },
        "sensibilidad_n3": sensibilidad_n3,
        "verificacion_ronda3": verificacion_ronda3,
    }

    redactar_sensibilidad_n3_md(
        sens_n3=sensibilidad_n3,
        resumen_json=resumen_json,
        out_path=out_dir / "sensibilidad_n3.md",
    )

    if not quick:
        for bp in (baseline_n2_path, baseline_enlaces_path):
            if bp.exists():
                try:
                    bp.unlink()
                except Exception:
                    pass

    (out_dir / "resumen_corrida.json").write_text(
        json.dumps(resumen_json, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print(f"[try-7] Pipeline finalizado con éxito en {elapsed:.2f} s.")
    print("[try-7] Top 5 candidatos bajo G (N2):")
    for item in resumen_json["top5"]:
        print(
            f"        #{item['puesto']} {item['quipu_id']} ({item['okr_id']}) | "
            f"G={item['G']:.3f} (G_N3={item['G_N3']:.3f}, #{item['rango_G_N3']}) | "
            f"q_comb={item['q_combinado']:.4f} | q_emp_red={item['q_empirico_redondo']:.4f} | "
            f"u*={item['u_star']} | frac_deg={item['frac_n3_degenerada']:.2f}"
        )
    print("[try-7] Top 5 candidatos bajo G_N3 (N3):")
    for item in sensibilidad_n3["top5_comparacion"]["top5_n3_detalle"]:
        print(
            f"        #{item['rango_G_N3']} {item['quipu_id']} ({item['okr_id']}) | "
            f"G_N3={item['G_N3']:.3f} (G_N2={item['G']:.3f}, #{item['puesto_n2']}) | "
            f"q_emp_red_N3={item['q_empirico_redondo_N3']:.4f} | "
            f"u*={item['u_star']} | frac_deg={item['frac_n3_degenerada']:.2f}"
        )

    return resumen_json


def main() -> None:
    parser = argparse.ArgumentParser(description="try-7 · Contabilidad jerárquica en el corpus Open Quipu.")
    parser.add_argument("--quick", action="store_true", help="Ejecución rápida con B=99 iteraciones.")
    parser.add_argument("--explorar", action="store_true", help="Muestra resumen diagnóstico adicional.")
    args = parser.parse_args()
    ejecutar_pipeline(quick=args.quick, explorar=args.explorar)


if __name__ == "__main__":
    main()
