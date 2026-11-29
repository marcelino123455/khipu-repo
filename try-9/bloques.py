#!/usr/bin/env python3
"""Busca sumas vectoriales, duplicados y proporciones en Open Quipu Medium."""

import argparse
import csv
import json
import math
import os
import sqlite3
from collections import Counter, defaultdict
from contextlib import closing
from dataclasses import dataclass
from itertools import groupby
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

import numpy as np
from numba import njit
from scipy.optimize import linear_sum_assignment


CONFIG = {
    "semilla": 2026,
    "replicas": 200,
    "replicas_quick": 3,
    "suma_longitud": (4, 40),
    "suma_k": (2, 6),
    "dup_longitud_min": 8,
    "prop_longitud_min": 4,
    "color_min": 0.5,
    "evaluables_min": 5,
    "fraccion_min": 0.8,
    "valor_no_trivial": 10,
    "suma_no_triviales": 3,
    "suma_aportes": (2, 3),
    "dup_no_triviales": 4,
    "cercana_min": 20,
    "cercana_error": 0.01,
    "semillas_min": 2,
    "dup_catalogo": (0.90, 0.95),
    "prop_factor": (1 / 20, 20),
    "prop_valor_min": 1,
    "prop_distancia_uno": 0.15,
    "prop_error": (1, 0.05),
    "prop_no_triviales": 4,
    "razones_simples": (2, 3, 4, 5, 10, 1 / 2, 1 / 3, 1 / 4, 1 / 5, 1 / 10, 3 / 2, 2 / 3),
    "razon_error": 0.03,
    "penalizacion_distinta": 1,
    "precision_I": 12,
    "intervalo_nulo": (0.025, 0.975),
    "top_informe": 15,
    "puruchuco_publicado": ("QU0287", "QU0288", "QU0290", "QU0291", "QU0292", "QU0297"),
    "otros_top": {  # el de try-3 se lee de try-3/out/ranking.csv (top_try3)
        "try-7": ("QU0413", "QU0163", "QU0125", "QU0501", "QU0485"),
        "try-8": ("QU0333", "QU0110", "QU0193", "QU0492", "QU0191"),
    },
}

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "out" / "bloques"
TYPES = ("suma", "dup", "prop")
LABELS = dict(zip(TYPES, ("R-SUMA", "R-DUP", "R-PROP")))
META = ("quipu_id", "record_index", "alias", "museum", "provenance", "okr_id")


@dataclass
class Ficha:
    quipu_id: str
    record_index: int
    alias: str
    museum: str
    provenance: str
    okr_id: str
    orders: np.ndarray
    values: np.ndarray
    colors: tuple
    groups: np.ndarray
    statuses: tuple

    @property
    def key(self):
        return f"{self.quipu_id}/{self.record_index}"

    def pos(self, start, length):
        return f"{self.orders[start]}–{self.orders[start + length - 1]}"


@dataclass
class Hit:
    x: int
    y: int
    a: int
    b: int
    length: int
    k: int
    score: float
    equal: int
    close: int
    different: int
    missing: int
    nontrivial: int
    factor: float = math.nan
    rank: int = 0
    p: float = math.nan


def load_fichas(edition):
    path = ROOT / "data" / edition / "quipus.sqlite"
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        rows = db.execute("""
            SELECT c.quipu_id, c.record_index, q.alias, q.museum, q.provenance, q.okr_ids,
                   c.recorded_order, c.total_value, c.color_pattern, c.okr_group_id,
                   c.value_status
            FROM cord AS c JOIN quipu AS q USING (quipu_id)
            WHERE c.okr_level = 1 AND (c.quipu_id = 'QU1001') = ?
            ORDER BY c.quipu_id, c.record_index, c.recorded_order, c.cord_id
        """, (edition == "huanuco",)).fetchall()
        model_groups = {}
        if edition == "huanuco":
            for group, first, last in db.execute(
                "SELECT model_group, first_order, last_order FROM model_group_spacing"
            ):
                model_groups.update((order, group) for order in range(first, last + 1))

    fichas = []
    for meta, records in groupby(rows, key=lambda row: row[:6]):
        q, ri, alias, museum, provenance, okr_ids = meta
        ids = json.loads(okr_ids or "[]")
        orders, raw_values, colors, groups, statuses = zip(*(row[6:] for row in records))
        values = np.array([
            value if status == "available" and value is not None else np.nan
            for value, status in zip(raw_values, statuses)
        ], dtype=np.float64)
        groups = [model_groups.get(order) for order in orders] if model_groups else groups
        fichas.append(Ficha(
            q, ri, alias or "", museum or "", provenance or "",
            ids[ri - 1] if ri <= len(ids) else "", np.array(orders), values,
            tuple((color or "").strip() for color in colors),
            np.array([max(g or 0, 0) for g in groups]), statuses,
        ))
    return fichas


def value_weights(values):
    known = values[np.isfinite(values)].astype(np.int64)
    counts = np.bincount(known)
    return np.log10(len(known) / np.maximum(counts, 1))


def seed_index(values, end_of_index):
    positions = np.flatnonzero(values >= CONFIG["valor_no_trivial"])
    keys = values[positions].astype(np.int64)
    counts = np.bincount(keys, minlength=end_of_index)
    return positions[np.argsort(keys, kind="stable")], np.r_[0, np.cumsum(counts)]


@njit
def color_prefix(colors):
    """Para cada desplazamiento positivo, prefijos de colores comparables e iguales."""
    n = len(colors)
    known = np.zeros((n, n + 1), np.int32)
    equal = np.zeros((n, n + 1), np.int32)
    for delta in range(1, n):
        for a in range(n - delta):
            paired = colors[a] > 0 and colors[a + delta] > 0
            known[delta, a + 1] = known[delta, a] + paired
            equal[delta, a + 1] = equal[delta, a] + (paired and colors[a] == colors[a + delta])
    return known, equal


@njit
def color_fraction(known, equal, a, b, length):
    delta = b - a
    count = known[delta, a + length] - known[delta, a]
    if count == 0:
        return -1.0
    return (equal[delta, a + length] - equal[delta, a]) / count


@njit
def partition_color(known, equal, a, length, k):
    total = 0.0
    for m in range(k):
        for n in range(m + 1, k):
            fraction = color_fraction(known, equal, a + m * length, a + n * length, length)
            if fraction < 0:
                return -1.0
            total += fraction
    return total / (k * (k - 1) / 2)


@njit
def eligible_proportions(blocks, known, equal, color_min):
    pairs = [(0, 0, 0)]
    pairs.pop()
    for i in range(len(blocks)):
        length, a = blocks[i]
        for j in range(i + 1, len(blocks)):
            other_length, b = blocks[j]
            if other_length != length:
                break
            if b >= a + length and color_fraction(known, equal, a, b, length) >= color_min:
                pairs.append((a, b, length))
    return pairs


class Search:
    """Precalcula fronteras y seriaciones, que son fijas en N1v."""

    def __init__(self, fichas):
        self.fichas = fichas
        self.values = np.concatenate([f.values for f in fichas])
        self.starts = np.r_[0, np.cumsum([len(f.values) for f in fichas])]
        self.owner = np.repeat(np.arange(len(fichas)), np.diff(self.starts))
        self.ends = self.starts[self.owner + 1]
        self.boundary = np.zeros(len(self.values) + 1, dtype=np.bool_)
        self.sums, self.duplicates, self.proportions = [], [], []
        self.coverage = []
        sizes = np.diff(self.starts)
        min_length = min(CONFIG["suma_longitud"][0], CONFIG["dup_longitud_min"],
                         CONFIG["prop_longitud_min"])
        for x, f in enumerate(fichas):
            offset = self.starts[x]
            n = len(f.values)
            boundaries = np.r_[0, np.flatnonzero(f.groups[:-1] != f.groups[1:]) + 1, n]
            self.boundary[boundaries + offset] = True
            boundary_set = set(boundaries)
            # Un ID desconocido corta los bloques. Ningún tramo fuente lo atraviesa.
            stops = np.minimum.accumulate(np.where(f.groups > 0, n, np.arange(n))[::-1])[::-1]
            code = {c: i + 1 for i, c in enumerate(sorted(set(f.colors) - {""}))}
            known, equal = color_prefix(np.array([code.get(c, 0) for c in f.colors]))
            sums_before = len(self.sums)
            props_before = len(self.proportions)
            dup_count = 0
            blocks = []
            dup_max = max(np.delete(sizes, x), default=0)
            for a in boundaries[:-1]:
                stop = stops[a]
                if stop == a:
                    continue
                possible_ends = boundaries[
                    (boundaries >= a + min_length) & (boundaries <= stop)
                ]
                blocks.extend((b - a, a) for b in possible_ends
                              if b - a >= CONFIG["prop_longitud_min"])
                dup_lengths = possible_ends - a
                dup_lengths = dup_lengths[
                    (dup_lengths >= CONFIG["dup_longitud_min"]) & (dup_lengths <= dup_max)
                ]
                if len(dup_lengths):
                    self.duplicates.append((offset + a, int(dup_lengths[-1]), 1))
                    dup_count += len(dup_lengths)
                low, high = CONFIG["suma_longitud"]
                min_k, max_k = CONFIG["suma_k"]
                for length in possible_ends - a:
                    if length < low or length > high or a + min_k * length > stop:
                        continue
                    for k in range(min_k, max_k + 1):
                        end = a + k * length
                        if end > stop or end not in boundary_set:
                            break
                        if partition_color(known, equal, a, length, k) < CONFIG["color_min"]:
                            continue
                        self.sums.append((offset + a, length, k))
            self.proportions.extend(
                (a + offset, b + offset, length)
                for a, b, length in eligible_proportions(
                    np.array(sorted(blocks), dtype=np.int64).reshape(-1, 2),
                    known, equal, CONFIG["color_min"],
                )
            )
            self.coverage.append((len(self.sums) - sums_before, dup_count,
                                  len(self.proportions) - props_before))
        self.sums = np.array(self.sums, dtype=np.int64).reshape(-1, 3)
        self.duplicates = np.array(self.duplicates, dtype=np.int64).reshape(-1, 3)
        self.proportions = np.array(self.proportions, dtype=np.int64).reshape(-1, 3)

    def run(self, values, weights):
        pos, offsets = seed_index(values, len(weights))
        shared = (values, self.owner, self.ends, self.boundary, pos, offsets, weights)
        limits = (CONFIG["valor_no_trivial"], CONFIG["evaluables_min"], CONFIG["fraccion_min"],
                  CONFIG["cercana_min"], CONFIG["cercana_error"], CONFIG["semillas_min"],
                  CONFIG["penalizacion_distinta"])
        sums = find_seeded(self.sums, *shared, *limits, CONFIG["suma_no_triviales"],
                           *CONFIG["suma_aportes"], 0)
        dups = find_seeded(self.duplicates, *shared, *limits, CONFIG["dup_no_triviales"],
                           *CONFIG["suma_aportes"], CONFIG["dup_longitud_min"])
        proportions = find_proportions(
            self.proportions, values, weights, CONFIG["valor_no_trivial"], CONFIG["fraccion_min"],
            CONFIG["prop_no_triviales"], *CONFIG["prop_factor"], CONFIG["prop_distancia_uno"],
            *CONFIG["prop_error"], CONFIG["prop_valor_min"], CONFIG["penalizacion_distinta"],
        )
        return {
            "suma": self.hits(sums),
            "dup": merge_duplicates(self.hits(dups), self, values, weights),
            "prop": self.hits(proportions),
        }

    def hits(self, records):
        return [
            Hit(int(self.owner[a]), int(self.owner[b]), int(a - self.starts[self.owner[a]]),
                int(b - self.starts[self.owner[b]]), length, k, round(score, CONFIG["precision_I"]),
                eq, close, diff, missing, nontrivial, factor)
            for a, b, length, k, score, eq, close, diff, missing, nontrivial, factor in records
        ]


@njit
def find_seeded(queries, values, owner, ends, boundary, positions, offsets, weights,
                nontrivial_min, eval_min, match_min, near_min, near_error, votes_min,
                penalty, real_matches_min, source_min, multi_min, dup_min):
    hits = [(0, 0, 0, 0, 0.0, 0, 0, 0, 0, 0, np.nan)]
    hits.pop()
    versions = np.zeros(len(values), np.int64)
    votes = np.zeros(len(values), np.int64)
    for stamp in range(1, len(queries) + 1):
        a, length, k = queries[stamp - 1]
        source = owner[a]
        query = values[a:a + length]
        contributors = np.empty(0, np.int64)
        if dup_min == 0:
            query = np.zeros(length)
            contributors = np.zeros(length, np.int64)
            for j in range(k):
                for i in range(length):
                    v = values[a + j * length + i]
                    query[i] += v
                    contributors[i] += not np.isnan(v) and v != 0
        if np.sum(query >= nontrivial_min) < real_matches_min:
            # Una cercana también necesita un valor fuente >= 20.
            continue
        min_length = dup_min if dup_min else length
        for i in range(length):
            v = query[i]
            if np.isnan(v) or v < nontrivial_min or v >= len(offsets) - 1:
                continue
            key = int(v)
            for p in range(offsets[key], offsets[key + 1]):
                b = positions[p] - i
                if b < 0 or owner[b] != owner[positions[p]] or b + min_length > ends[b]:
                    continue
                same = owner[b] == source
                if same and (dup_min or (b < a + k * length and b + length > a)):
                    continue
                if versions[b] != stamp:
                    versions[b] = stamp
                    votes[b] = 0
                votes[b] += 1
                if votes[b] != votes_min:
                    continue
                # Todos los finales de una fuente DUP comparten los votos por prefijo.
                # Tras el segundo voto, verifica cada final válido en una sola pasada.
                eq = close = diff = missing = nontrivial = multi = 0
                score = 0.0
                max_length = min(length, ends[b] - b)
                for j in range(max_length):
                    u, w = query[j], values[b + j]
                    if np.isnan(u) or np.isnan(w):
                        missing += 1
                    elif u == w or (min(u, w) >= near_min and abs(u - w) <= near_error * max(u, w)):
                        eq += u == w
                        close += u != w
                        nontrivial += w >= nontrivial_min
                        score += weights[int(w)]
                        if not dup_min:
                            multi += contributors[j] >= source_min
                    else:
                        diff += 1
                        score -= penalty
                    size = j + 1
                    if size <= i or size < min_length or (dup_min and not boundary[a + size]):
                        continue
                    n = size - missing
                    if (n >= eval_min and eq + close >= match_min * n
                            and nontrivial >= real_matches_min and (dup_min or multi >= multi_min)):
                        hits.append((a, b, size, k, score, eq, close, diff, missing, nontrivial, np.nan))
    return hits


@njit
def find_proportions(pairs, values, weights, threshold, match_min, min_count,
                     factor_min, factor_max, distance_one, toler_abs, toler_rel, min_value, penalty):
    hits = [(0, 0, 0, 0, 0.0, 0, 0, 0, 0, 0, np.nan)]
    hits.pop()
    max_length = 0
    for a, b, length in pairs:
        max_length = max(max_length, length)
    ratios = np.empty(max_length)
    for a, b, length in pairs:
        count = both_large = either_large = missing = 0
        for i in range(length):
            u, v = values[a + i], values[b + i]
            if np.isnan(u) or np.isnan(v):
                missing += 1
            elif u >= min_value and v >= min_value:
                ratios[count] = v / u
                count += 1
                both_large += min(u, v) >= threshold
                either_large += max(u, v) >= threshold
        if both_large < min_count:
            continue
        factor = np.median(ratios[:count])
        if not (factor_min <= factor <= factor_max) or abs(factor - 1) + 1e-12 < distance_one:
            continue
        eq = close = different = large_matches = nontrivial = 0
        score = 0.0
        for i in range(length):
            u, v = values[a + i], values[b + i]
            if np.isnan(u) or np.isnan(v) or min(u, v) < min_value:
                continue
            expected = factor * u
            error = abs(v - expected)
            if error <= max(toler_abs, toler_rel * expected):
                eq += error <= 1e-9
                close += error > 1e-9
                large_matches += max(u, v) >= threshold
                nontrivial += min(u, v) >= threshold
                score += weights[int(v)]
            else:
                different += 1
                score -= penalty
        if nontrivial >= min_count and large_matches >= match_min * either_large:
            hits.append((a, b, length, 1, score, eq, close, different, missing, nontrivial, factor))
    return hits


def compare(left, right):
    known = np.isfinite(left) & np.isfinite(right)
    equal = known & (left == right)
    close = (known & ~equal & (np.minimum(left, right) >= CONFIG["cercana_min"])
             & (np.abs(left - right) <= CONFIG["cercana_error"] * np.maximum(left, right)))
    return equal, close, known & ~(equal | close), ~known


def merge_duplicates(hits, search, values, weights):
    diagonals = defaultdict(list)
    for h in hits:
        if h.x > h.y:
            h.x, h.y, h.a, h.b = h.y, h.x, h.b, h.a
        diagonals[h.x, h.y, h.b - h.a].append((h.a, h.a + h.length))

    best = {}
    for (x, y, delta), spans in diagonals.items():
        merged = []
        for a, end in sorted(set(spans)):
            if merged and a < merged[-1][1]:
                merged[-1] = (merged[-1][0], max(end, merged[-1][1]))
            else:
                merged.append((a, end))
        for a, end in merged:
            h = duplicate_span(x, y, delta, (a, end), search, values, weights)
            evaluable = h.length - h.missing
            if (evaluable < CONFIG["evaluables_min"] or
                    h.equal + h.close < CONFIG["fraccion_min"] * evaluable or
                    h.nontrivial < CONFIG["dup_no_triviales"]):
                # Una cadena de solapamientos puede perder densidad. Conserva
                # sus ventanas originales, que siguen siendo hits válidos.
                for original in sorted(set(spans)):
                    if a <= original[0] and original[1] <= end:
                        save_duplicate(best, duplicate_span(x, y, delta, original,
                                                           search, values, weights))
                continue
            save_duplicate(best, h)
    return [h for _, h in best.values()]


def duplicate_span(x, y, delta, span, search, values, weights):
    a, end = span
    b, length = a + delta, end - a
    left = values[search.starts[x] + a:search.starts[x] + end]
    right = values[search.starts[y] + b:search.starts[y] + b + length]
    eq, near, diff, missing = compare(left, right)
    matches = eq | near
    counts = [int(mask.sum()) for mask in (eq, near, diff, missing)]
    score = round(float(weights[right[matches].astype(int)].sum()
                        - CONFIG["penalizacion_distinta"] * counts[2]), CONFIG["precision_I"])
    nontrivial = int(np.count_nonzero(matches & (right >= CONFIG["valor_no_trivial"])))
    return Hit(x, y, a, b, length, 1, score, *counts, nontrivial)


def save_duplicate(best, h):
    key = (h.x, h.y)
    criterion = (h.score, h.length, h.equal + h.close, -h.a, -h.b)
    if key not in best or criterion > best[key][0]:
        best[key] = (criterion, h)


def rank_hits(hits, null_maxima=None):
    for kind, group in hits.items():
        group.sort(key=lambda h: (-h.score, -h.length, h.x, h.y, h.a, h.b, h.k))
        for rank, hit in enumerate(group, 1):
            hit.rank = rank
            if null_maxima is not None:
                maxima = null_maxima[kind]
                hit.p = (1 + sum(score >= hit.score for score in maxima)) / (len(maxima) + 1)


def number(v):
    return "NULL" if not np.isfinite(v) else f"{v:g}"


def numbers(values):
    return " ".join(number(v) for v in values)


def matches_text(h):
    return f"{h.equal}/{h.close}/{h.different}/{h.missing}"


def source_ranges(f, h):
    return " + ".join(f.pos(h.a + j * h.length, h.length) for j in range(h.k))


def hit_location(fichas, h):
    x, y = fichas[h.x], fichas[h.y]
    return f"{x.key} {source_ranges(x, h)} → {y.key} {y.pos(h.b, h.length)}"


def availability_text(h):
    return f"{h.equal + h.close + h.different}/{h.length}"


def values_for_hit(fichas, h):
    x, y = fichas[h.x], fichas[h.y]
    blocks = x.values[h.a:h.a + h.k * h.length].reshape(h.k, h.length)
    target = y.values[h.b:h.b + h.length]
    return blocks, blocks.sum(axis=0), target


def color_alignment(left, right):
    pairs = [(a, b) for a, b in zip(left, right) if a and b]
    if not pairs:
        return 0, math.nan, math.nan, ""
    a_colors, b_colors = [sorted(set(column)) for column in zip(*pairs)]
    a_index = {c: i for i, c in enumerate(a_colors)}
    b_index = {c: i for i, c in enumerate(b_colors)}
    counts = np.zeros((len(a_colors), len(b_colors)), dtype=int)
    for a, b in pairs:
        counts[a_index[a], b_index[b]] += 1
    ai, bi = linear_sum_assignment(counts, maximize=True)
    mapping = " ".join(f"{a_colors[i]}→{b_colors[j]}" for i, j in zip(ai, bi) if counts[i, j])
    return (len(pairs), sum(a == b for a, b in pairs) / len(pairs),
            counts[ai, bi].sum() / len(pairs), mapping)


def catalog_duplicate(fichas, h):
    span, fraction = CONFIG["dup_catalogo"]
    shorter = min(len(fichas[h.x].values), len(fichas[h.y].values))
    return h.length >= span * shorter and h.equal + h.close >= fraction * (h.length - h.missing)


def serialize_hit(fichas, kind, h):
    x, y = fichas[h.x], fichas[h.y]
    blocks, vector, target = values_for_hit(fichas, h)
    raw = bijective = mapping = color_n = simple_ratio = ""
    color_left = x.colors[h.a:h.a + h.length]
    color_right = y.colors[h.b:h.b + h.length]
    if kind in ("dup", "prop"):
        color_n, raw, bijective, mapping = color_alignment(color_left, color_right)
    if kind == "suma":
        raw = np.mean([
            color_alignment(x.colors[h.a + i * h.length:h.a + (i + 1) * h.length],
                            x.colors[h.a + j * h.length:h.a + (j + 1) * h.length])[1]
            for i in range(h.k) for j in range(i + 1, h.k)
        ])
    if kind == "prop":
        for ratio in CONFIG["razones_simples"]:
            if abs(h.factor - ratio) <= CONFIG["razon_error"] * ratio:
                simple_ratio = str(ratio) if ratio >= 1 else f"1/{1 / ratio:g}"
                if ratio == 3 / 2:
                    simple_ratio = "3/2"
                if ratio == 2 / 3:
                    simple_ratio = "2/3"
                break
    row = {name: getattr(x, name) for name in META}
    row.update({f"{name}_objetivo": getattr(y, name) for name in META})
    row.update(
        tipo=LABELS[kind], puesto=h.rank, I=h.score, p_hit=h.p, L=h.length, k=h.k,
        inicio_fuente=int(x.orders[h.a]), fin_fuente=int(x.orders[h.a + h.k * h.length - 1]),
        inicio_objetivo=int(y.orders[h.b]), fin_objetivo=int(y.orders[h.b + h.length - 1]),
        indice_fuente=h.a + 1, indice_objetivo=h.b + 1, bloques_fuente=source_ranges(x, h),
        valores_bloques=" | ".join(numbers(part) for part in blocks),
        vector_fuente=numbers(vector), vector_objetivo=numbers(target),
        iguales=h.equal, cercanas=h.close, distintas=h.different, nulos=h.missing,
        evaluables=h.equal + h.close + h.different, no_triviales=h.nontrivial,
        incompleto_fuente=bool(np.isnan(blocks).any()), incompleto_objetivo=bool(np.isnan(target).any()),
        color_n=color_n, color_bruto=raw, color_biyectivo=bijective, mapa_color=mapping,
        posible_duplicado_catalogo=catalog_duplicate(fichas, h) if kind == "dup" else "",
        c=h.factor if kind == "prop" else "", razon_simple=simple_ratio,
    )
    return row


def write_csv(path, rows, fields=None):
    iterator = iter(rows)
    first = next(iterator, None)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields or list(first))
        writer.writeheader()
        if first is not None:
            writer.writerow(first)
            writer.writerows(iterator)


def published_search(fichas, hits):
    """Verifica posiciones y conteos publicados después de la búsqueda genérica."""
    p1 = []
    for target, expected in (("QU0291", (11, 2, 0, 7)), ("QU0290", (13, 1, 0, 6))):
        hit = next((
            h for h in hits["suma"]
            if fichas[h.x].quipu_id == "QU0292" and fichas[h.y].quipu_id == target
            and h.k == 3 and h.length == 20
            and source_ranges(fichas[h.x], h) == "14–33 + 34–53 + 54–73"
            and fichas[h.y].pos(h.b, h.length) == "13–32"
        ), None)
        ok = hit is not None and (hit.equal, hit.close, hit.different, hit.missing) == expected
        p1.append((target, expected, hit, ok))
    p2 = pair_hits(fichas, hits["dup"], "QU0290", "QU0291")
    return p1, p2


def pair_hits(fichas, hits, left, right):
    return [
        h for h in hits
        if {fichas[h.x].quipu_id, fichas[h.y].quipu_id} == {left, right}
    ]


def format_table(headers, rows):
    return [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
        *("| " + " | ".join(str(cell).replace("|", "&#124;") for cell in row) + " |" for row in rows),
    ]


def p_details(fichas, h):
    significance = f", p_hit={h.p:.4f}" if np.isfinite(h.p) else ""
    return (f"{hit_location(fichas, h)}. Puesto #{h.rank}, I={h.score:.3f}{significance}. "
            f"IG/CE/DI/NULL = {matches_text(h)}")


def control_rows(fichas, hits):
    p1, p2 = published_search(fichas, hits)
    rows = []
    for quipu_id, expected, hit, ok in p1:
        detail = p_details(fichas, hit) if hit else "Sin hit en las posiciones publicadas"
        expected_text = "/".join(map(str, expected))
        rows.append((f"P1 → {quipu_id}", "Pasa" if ok else "Falla",
                     f"{detail}. Esperado {expected_text}."))
    for name, left, right in (("P2", "QU0290", "QU0291"), ("P3", "QU0287", "QU0297"),
                              ("P4", "QU0288", "QU0292")):
        dups = pair_hits(fichas, hits["dup"], left, right)
        sums = pair_hits(fichas, hits["suma"], left, right) if name == "P4" else []
        evidence = []
        if dups:
            h = dups[0]
            row = serialize_hit(fichas, "dup", h)
            evidence.append(
                f"{p_details(fichas, h)}. Color {row['color_bruto']:.1%} → "
                f"{row['color_biyectivo']:.1%} ({row['color_n']} comparables; {row['mapa_color']})."
                if row["color_n"] else f"{p_details(fichas, h)}. Color desconocido."
            )
        if sums:
            evidence.append(f"{len(sums)} R-SUMA. Mejor: {p_details(fichas, sums[0])}.")
        if not evidence:
            evidence.append(f"{left} y {right}: sin R-DUP" + (" ni R-SUMA." if name == "P4" else "."))
        if name == "P3":
            evidence.append("UR073 está roto; la búsqueda conserva el orden sin introducir huecos.")
        rows.append((name, ("Pasa" if name == "P2" else "Hallado") if dups or sums else "Sin hit",
                     " ".join(evidence)))
    return rows, all(passed for _, _, _, passed in p1) and bool(p2)


def diagnostic_values(ficha, sensitivity):
    values = ficha.values.copy()
    if sensitivity:
        values[np.array(ficha.statuses) == "no_knots"] = 0
    return values


def color_slot(color):
    if color == "W":
        return 0
    if color in ("MB", "AB"):
        return 1
    if color == "GG":
        return 2
    return 3 if ":" in color else None


def column_games(ficha, first, last, values):
    games = []
    for order, color, value in zip(ficha.orders, ficha.colors, values):
        if not first <= order <= last:
            continue
        if color == "W":
            games.append([])
        if not games:
            raise ValueError(f"{ficha.key} columna {first}–{last} sin W inicial")
        games[-1].append((color_slot(color), value))
    return games


def check_p5_p6(ur063, ur068, sensitivity):
    cols = ((1, 20), (21, 38), (39, 56), (57, 76), (77, 96), (97, 111))
    source, target = (diagnostic_values(f, sensitivity) for f in (ur063, ur068))
    slots = [[[] for _ in range(4)] for _ in range(5)]
    p6 = []
    unassigned = 0
    for name, (first, last) in zip("abcdef", cols):
        games = column_games(ur063, first, last, source)
        classes = [[] for _ in range(4)]
        game_totals = []
        for i, game in enumerate(games, 5 - len(games)):
            game_totals.append(np.sum([value for _, value in game]))
            for slot, value in game:
                if slot is None:
                    unassigned += 1
                    continue
                slots[i][slot].append(value)
                classes[slot].append(value)
        by_color = [np.sum(items) if items else np.nan for items in classes]
        common = sorted((Counter(v for v in game_totals if np.isfinite(v)) &
                         Counter(v for v in by_color if np.isfinite(v))).elements(), reverse=True)
        p6.append((name, f"{first}–{last}", numbers(game_totals), numbers(by_color),
                   numbers(common) or "—"))
    summed = np.array([np.sum(cell) if cell else np.nan for game in slots for cell in game])
    target = target[(ur068.orders >= 34) & (ur068.orders <= 53)]
    classes = np.select(compare(summed, target), ("IG", "CE", "DI", "NULL"), default="?")
    p5 = [
        (i + 1, numbers(summed[i * 4:(i + 1) * 4]), numbers(target[i * 4:(i + 1) * 4]),
         " ".join(classes[i * 4:(i + 1) * 4]),
         " ".join(str(len(cell)) for cell in slots[i]))
        for i in range(5)
    ]
    return p5, p6, Counter(classes), unassigned


def check_p7(ficha):
    raw = diagnostic_values(ficha, False)
    sensitivity = diagnostic_values(ficha, True)
    spans = [("A+B+C", 14, 73, 3498), ("A", 14, 33, 1430),
             ("B", 34, 53, 1447), ("C", 54, 73, 621)]
    spans.extend((f"C, juego {i}", start, start + 3, expected)
                 for i, (start, expected) in enumerate(zip(range(54, 74, 4), (1, 5, 10, 50, 555)), 1))
    rows = []
    for name, first, last, expected in spans:
        mask = (ficha.orders >= first) & (ficha.orders <= last)
        v = raw[mask]
        alt = sensitivity[mask].sum()
        rows.append((name, f"{first}–{last}", number(v.sum()), int(np.isnan(v).sum()), number(alt),
                     expected, number(alt - expected)))
    return rows


def score_counts(counts):
    return "/".join(str(counts[k]) for k in ("IG", "CE", "DI", "NULL"))


def diagnostic_tables(fichas, with_sensitivity):
    by_quipu = {f.quipu_id: f for f in fichas}
    ur063, ur068 = (by_quipu[q] for q in ("QU0287", "QU0292"))
    p5, p6, counts, unassigned = check_p5_p6(ur063, ur068, False)
    p7 = check_p7(ur068)
    result_rows = [
        ("P5", "Parcial por NULL", f"IG/CE/DI/NULL = {score_counts(counts)} en 20 casillas."),
        ("P6", "Parcial por NULL", f"Columna f, por juego {p6[-1][2]}, por color {p6[-1][3]}."),
        ("P7", "Parcial por NULL", f"A+B+C principal {p7[0][2]}, con sensibilidad {p7[0][4]} "
                                  f"frente a {p7[0][5]} publicado."),
    ]
    tables = [
        "", "### P5 · UR063 → UR068-B por casillas", "",
        f"Cada juego empieza en W y se alinea desde abajo. Orden de casillas W / MB o AB / GG / "
        f"jaspeado. Cuerdas con color sin casilla: {unassigned}. Las casillas estructuralmente "
        "ausentes aportan cero cuerdas al cálculo; cualquier cuerda asignada con valor NULL "
        "deja su suma desconocida. B se lee en el orden de sus 20 posiciones.",
        "", *format_table(("Juego", "Suma fuentes", "UR068-B", "Clasificación", "Aportes registrados"), p5),
        "", "Sumas discrepantes citadas en la especificación (sin casilla asignada en el resumen): "
        "9, 6, 2, 4, 1, 1247, 44 y 6.", "",
        "### P6 · UR063, control interno por columna", "",
        "Las clases cromáticas son las cuatro casillas de P5. La última columna cuenta "
        "igualdades entre sumas conocidas, con multiplicidad.",
        "", *format_table(("Col.", "Cuerdas", "Sumas por juego", "Sumas por clase",
                           "Sumas iguales"), p6),
        "", "### P7 · UR068, totales y juegos de C", "",
        "El total publicado cubre A+B+C (14–73); las cuerdas introductorias quedan fuera de P7. "
        "La columna de sensibilidad aplica `--no-knots-cero` solo a este diagnóstico. "
        "En Puruchuco, ese supuesto falla en dos de las cuatro posiciones contrastables.",
        "", *format_table(("Tramo", "Cuerdas", "Principal", "NULL", "Sensibilidad", "Publicado",
                           "Diferencia"), p7),
    ]
    if with_sensitivity:
        p5_alt, p6_alt, counts_alt, _ = check_p5_p6(ur063, ur068, True)
        result_rows[0] = (*result_rows[0][:2], result_rows[0][2] +
                          f" Sensibilidad {score_counts(counts_alt)}.")
        result_rows[1] = (*result_rows[1][:2], result_rows[1][2] +
                          f" En sensibilidad f recupera {p6_alt[-1][-1]}.")
        tables += [
            "", "### Sensibilidad adicional `--no-knots-cero` para P5 y P6", "",
            *format_table(("Juego P5", "Suma fuentes", "UR068-B", "Clasificación", "Aportes"),
                          p5_alt), "",
            *format_table(("Col. P6", "Cuerdas", "Sumas por juego", "Sumas por clase",
                           "Sumas iguales"), p6_alt),
        ]
    return result_rows, tables


def corpus_statistics(hits, null_counts, null_maxima):
    records = []
    for kind, group in hits.items():
        observed = len(group)
        values = null_counts[kind]
        low, high = np.quantile(values, CONFIG["intervalo_nulo"])
        records.append(dict(
            tipo=LABELS[kind], real=observed, media_nulo=float(np.mean(values)),
            percentil_2_5=float(low), percentil_97_5=float(high),
            p=(1 + sum(n >= observed for n in values)) / (len(values) + 1),
            n_hallazgos_p_min=sum(h.p <= 1 / (len(values) + 1) for h in group),
            mayor_I_real=group[0].score if group else None,
            mayor_I_nulo=max((v for v in null_maxima[kind] if math.isfinite(v)), default=None),
        ))
    return records


def top_try3(n=5):
    """Top vigente de try-3: mayor score entre las fichas con q_bh <= 0,10 (try-3/out/ranking.csv)."""
    with (ROOT / "try-3" / "out" / "ranking.csv").open(encoding="utf-8", newline="") as stream:
        rows = [r for r in csv.DictReader(stream) if r.get("q_bh") and float(r["q_bh"]) <= 0.10]
    rows.sort(key=lambda r: -float(r["score"]))
    return tuple(dict.fromkeys(r["quipu_id"] for r in rows))[:n]


def is_puruchuco(ficha):
    return (ficha.quipu_id in CONFIG["puruchuco_publicado"] or
            ficha.provenance.strip().casefold() == "puruchuco")


def known_equal(a, b):
    return bool(a.strip()) and a.strip().casefold() == b.strip().casefold()


def location_counts(fichas, hits):
    flags = [(known_equal(fichas[h.x].provenance, fichas[h.y].provenance),
              known_equal(fichas[h.x].museum, fichas[h.y].museum)) for h in hits]
    return len(hits), sum(p for p, _ in flags), sum(m for _, m in flags), sum(p or m for p, m in flags)


def ranked_tables(fichas, hits):
    lines = []
    top = {}
    local_counts = []
    for kind, group in hits.items():
        outside = [h for h in group if not any(is_puruchuco(fichas[i]) for i in (h.x, h.y))]
        top[kind] = outside[:CONFIG["top_informe"]]
        for scope, candidates in (("Medium", group), ("Fuera de Puruchuco", outside)):
            local_counts.append((LABELS[kind], scope, *location_counts(fichas, candidates)))
        lines += ["", f"### {LABELS[kind]}", ""]
        rows = []
        for h in top[kind]:
            x, y = fichas[h.x], fichas[h.y]
            provenance = (x.provenance or "s/d") if h.x == h.y else (
                f"{x.provenance or 's/d'} → {y.provenance or 's/d'}"
            )
            museum = x.museum or "s/d"
            if h.x != h.y and not known_equal(x.museum, y.museum):
                museum += f" → {y.museum or 's/d'}"
            extra = ""
            if kind == "prop":
                extra = f"c={h.factor:.3g}"
            elif kind == "dup":
                extra = "Posible duplicado de catálogo" if catalog_duplicate(fichas, h) else "—"
            rows.append((h.rank, hit_location(fichas, h), provenance, museum, matches_text(h),
                         f"{h.score:.3f}", f"{h.p:.4f}", extra or "—"))
        if rows:
            lines += format_table(("#", "Alineamiento", "Procedencia", "Museo", "IG/CE/DI/NULL",
                                   "I", "p_hit", "Detalle"), rows)
        else:
            lines += ["Sin hits fuera de Puruchuco."]
    return lines, top, local_counts


def plot_results(out, statistics, null_counts, p1, fichas):
    from matplotlib import pyplot as plt

    fig, axes = plt.subplots(1, 3, figsize=(10, 3.4))
    for kind, ax, row in zip(TYPES, axes, statistics):
        null = null_counts[kind]
        bins = min(12, max(null) - min(null) + 1)
        ax.hist(null, bins=bins, color="#315c71", alpha=0.8, label="Nulo N1v")
        ax.axvline(row["real"], color="#a34332", lw=2, label="Real")
        ax.set_title(f"{LABELS[kind]} · p={row['p']:.4f}")
        ax.set_xlabel("Hits")
        ax.set_ylabel("Réplicas")
        ax.legend(loc="best", frameon=False)
    fig.tight_layout()
    fig.savefig(out / "real_frente_a_nulo.png", dpi=165)
    plt.close(fig)

    found = [(target, h) for target, _, h, _ in p1 if h]
    if not found:
        return
    blocks, vector, _ = values_for_hit(fichas, found[0][1])
    rows = [*blocks, vector]
    labels = ["UR068 A · 14–33", "UR068 B · 34–53", "UR068 C · 54–73", "Suma A+B+C"]
    colors = [np.where(np.isnan(row), "#e4e7eb", "#f4f5f7").tolist() for row in rows]
    for _, h in found:
        f = fichas[h.y]
        target = f.values[h.b:h.b + h.length]
        eq, close, diff, _ = compare(vector, target)
        rows.append(target)
        labels.append(f"{f.alias} · {f.pos(h.b, h.length)}")
        colors.append(np.select([eq, close, diff], ["#c4e0cc", "#f5d78a", "#f0b5b5"],
                                default="#e4e7eb").tolist())
    fig, ax = plt.subplots(figsize=(15, 3.4))
    ax.axis("off")
    ax.set_title("P1 · Suma posición a posición de tres bloques de UR068", loc="left", fontsize=15)
    table = ax.table(
        cellText=[["—" if np.isnan(v) else number(v) for v in row] for row in rows],
        rowLabels=labels, colLabels=list(range(1, len(vector) + 1)), cellColours=colors,
        cellLoc="center", bbox=(0.10, 0.18, 0.89, 0.68),
    )
    table.auto_set_font_size(False)
    table.set_fontsize(9)
    for cell in table.get_celld().values():
        cell.set_edgecolor("white")
    ax.text(0.10, 0.06, "Verde: igual   ·   Ocre: cercana (≤1 %)   ·   Rosa: distinta   ·   "
            "Gris: comparación con NULL   ·   —: valor desconocido",
            transform=ax.transAxes, fontsize=10)
    fig.savefig(out / "alineamiento_p1.png", dpi=165, bbox_inches="tight")
    plt.close(fig)


def write_report(path, *, meta, controls, diagnostics, statistics, coverage, model, corpus, fichas,
                 hits, with_sensitivity, quick_duration):
    fichas_count, total, missing, groups_missing, colors_missing = coverage
    kind_table, top, local_counts = ranked_tables(fichas, hits)
    scope = "rápida" if meta["quick"] else "completa"
    output_dir = "." if meta["quick"] else "out/bloques"
    docs = "../../../../docs" if meta["quick"] else "../docs"
    spec = "../../../SPEC.md" if meta["quick"] else "SPEC.md"
    command = ".venv/bin/python try-9/bloques.py"
    flags = (" --quick" if meta["quick"] else "") + (" --no-knots-cero" if with_sensitivity else "")
    sizes = np.array(corpus.coverage)
    no_partition = np.all(sizes == 0, axis=1).sum()
    files = f"[CSV y figuras]({output_dir}/) · [Controles detallados]({output_dir}/controles.md)"
    lines = [
        "# Bloques paralelos en Open Quipu", "",
        f"Corrida {scope} con {meta['replicas']} réplicas N1v, semilla {meta['semilla']}. "
        f"Tiempo medido por el script: **{meta['segundos']:.2f} s**. "
        f"Comando `{command}{flags}`. {files}",
    ]
    if quick_duration is not None and not meta["quick"]:
        lines += [f"Prueba previa con `{command} --quick`: {quick_duration:.2f} s, 3 réplicas."]
    lines += [
        "", "## Qué se evaluó", "",
        f"Open Quipu Medium, commit `00f56d77`: {fichas_count} fichas QU+KH y {total} cuerdas de nivel 1. "
        f"Quedaron {missing} valores NULL, {groups_missing} cuerdas sin grupo conocido y "
        f"{colors_missing} sin color. Se conservaron el orden y las máscaras de datos ausentes.",
        f"Geometría y color habilitaron {sizes[:, 0].sum()} particiones R-SUMA, "
        f"{sizes[:, 1].sum()} bloques fuente R-DUP y {sizes[:, 2].sum()} pares R-PROP; "
        f"{no_partition} fichas quedaron sin fuente para los tres tipos. "
        "Una ficha sin fuente aún puede ofrecer ventanas objetivo para otras fichas. "
        "Las ventanas siguen el orden de las filas; los ordinales del catálogo pueden saltar o repetirse.",
        f"QU1001 se corrió aparte con los grupos de `model_group_spacing`: "
        f"{model.coverage[0][0]} particiones R-SUMA, {model.coverage[0][2]} pares R-PROP tras los filtros de "
        f"geometría y color. Hits propios: {meta['referencia']['suma']} R-SUMA, "
        f"{meta['referencia']['prop']} R-PROP. R-DUP requiere otra ficha.",
        "R-SUMA y R-DUP exigen dos semillas exactas de valor ≥10; se acepta cercanía del 1 % "
        "desde 20. R-SUMA exige dos aportes no cero en tres posiciones coincidentes. "
        "La media cromática de R-SUMA requiere posiciones comparables en cada par de bloques.",
        "R-DUP une ventanas solapadas del mismo par y desplazamiento, vuelve a comprobar los "
        "umbrales y retiene el mejor I por par de fichas. Si la unión pierde densidad se "
        "conservan las ventanas válidas para elegir el mejor I. El par se orienta por orden QU+KH. "
        "La asignación uno a uno de colores maximiza el conteo de posiciones concordantes.",
        "R-PROP usa la mediana de B/A sobre pares positivos. La regla del 80 % usa posiciones "
        "con al menos un valor ≥10 y exige cuatro concordancias con ambos valores ≥10. "
        "En sus CSV, IG indica B=cA, CE el redondeo admisible y DI el resto de pares positivos. "
        "I pondera por el valor observado en B, como valor objetivo de cada concordancia.",
        "I da más peso a los valores objetivo raros en Medium y resta 1 por discrepancia. "
        "N1v conserva los grupos, los colores, los NULL y el multiconjunto de valores de cada ficha. "
        "El p de conteos usa el total de hits por tipo; p_hit usa el mayor I de cada tipo en cada réplica.",
        "", "## Controles", "",
        *format_table(("Control", "Estado", "Resultado"), controls),
        "", f"[Alineamiento de los dos objetivos de P1]({output_dir}/alineamiento_p1.png)",
        *diagnostics,
        "", "## Real frente a N1v", "",
        *format_table(("Tipo", "Real", "Media nula", "Intervalo central 95 %", "p de conteo",
                       "Hits con p_hit mínimo"), [
            (r["tipo"], r["real"], f"{r['media_nulo']:.2f}",
             f"{r['percentil_2_5']:.2f}–{r['percentil_97_5']:.2f}", f"{r['p']:.4f}",
             r["n_hallazgos_p_min"]) for r in statistics
        ]),
        "", f"![Conteos observados y distribución nula]({output_dir}/real_frente_a_nulo.png)", "",
        "## Mejores hits fuera de Puruchuco", "",
        "Hasta 15 por tipo según I. Se excluyen las seis fichas del conjunto publicado y las "
        "fichas catalogadas con procedencia Puruchuco. Puestos y p_hit mantienen el contraste "
        "de todo el corpus. IG/CE/DI/NULL son iguales, cercanas, distintas y no evaluables.",
        *kind_table,
        "", "## Contexto de los hits", "",
        *format_table(("Tipo", "Ámbito", "Hits", "Mismo sitio", "Mismo museo", "Sitio o museo"), local_counts),
        "", "Los recuentos comparan etiquetas de procedencia y museo conocidas. R-PROP se "
        "mide dentro de una ficha, por lo que las coincidencias de metadatos son inherentes a su diseño.",
        "",
    ]
    outer = {
        kind: {fichas[i].quipu_id for h in group for i in (h.x, h.y)
               if not any(is_puruchuco(fichas[j]) for j in (h.x, h.y))}
        for kind, group in hits.items()
    }
    top_ids = {kind: {fichas[i].quipu_id for h in group for i in (h.x, h.y)}
               for kind, group in top.items()}
    overlap_rows = []
    for experiment, ids in {"try-3 oficial": top_try3(), **CONFIG["otros_top"]}.items():
        overlap_rows.append((experiment, *(", ".join(q for q in ids if q in top_ids[kind]) or "—"
                                            for kind in TYPES),
                             ", ".join(q for q in ids if any(q in ids_ for ids_ in outer.values())) or "—"))
    with (ROOT / "try-3" / "out" / "ranking.csv").open(encoding="utf-8", newline="") as stream:
        official_ids = {row["quipu_id"] for row in csv.DictReader(stream) if row.get("score")}
    official_overlap = [len(official_ids & outer[kind]) for kind in TYPES]
    n_catalog = sum(catalog_duplicate(fichas, h) for h in hits["dup"]
                    if not any(is_puruchuco(fichas[i]) for i in (h.x, h.y)))
    lines += [
        *format_table(("Top 5 previo", "Top 15 R-SUMA", "Top 15 R-DUP", "Top 15 R-PROP",
                       "Cualquier hit de bloques"), overlap_rows),
        "", f"Coincidencias con el ranking puntuado completo de try-3, contando QU únicos: "
        f"{official_overlap[0]} R-SUMA, {official_overlap[1]} R-DUP y {official_overlap[2]} R-PROP. "
        f"Fuera de Puruchuco, {n_catalog} R-DUP cumplen la marca de posible duplicado de catálogo.",
        "", "## Límites", "",
        f"- Con {meta['replicas']} réplicas, p mínimo = {1 / (meta['replicas'] + 1):.4f}. "
        "El máximo por tipo controla la búsqueda dentro de ese tipo. Los tres tipos se presentan por separado.",
        "- Quedan fuera de alcance las R-PROP entre fichas, las fuentes que cruzan un grupo "
        "desconocido, las relaciones con menos de dos semillas exactas para R-SUMA/R-DUP "
        "y los duplicados que requieren huecos o reordenamientos.",
        "- Un tramo puede cumplir los umbrales con cobertura parcial. Los NULL quedan en los "
        "vectores y los CSV indican cuántas posiciones se evaluaron y qué tramos están incompletos.",
        "- Los hits son estructuras compatibles con relaciones contables. La dependencia "
        "entre piezas relacionadas y posibles duplicados de catálogo afecta los conteos; "
        "el nulo permuta cada ficha de forma independiente. R-SUMA y R-PROP pueden registrar "
        "varios alineamientos en una misma ficha o sobre la misma región.",
        "- QU1001 es una reconstrucción de asignación. El alcance del control de Puruchuco "
        "es comprobar el detector de bloques en ejemplos publicados.",
        "", f"Fuentes locales. [Datos de Medium]({docs}/datos.md) · "
        f"[Lecturas etnohistóricas]({docs}/lecturas.md) · [Especificación]({spec}).",
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def read_quick_duration():
    path = OUT / "quick" / "resumen.json"
    return json.loads(path.read_text(encoding="utf-8"))["segundos"] if path.exists() else None


def coverage_stats(fichas):
    return (len(fichas), sum(len(f.values) for f in fichas),
            sum(np.isnan(f.values).sum() for f in fichas),
            sum(np.count_nonzero(f.groups == 0) for f in fichas),
            sum(f.colors.count("") for f in fichas))


def hit_fields():
    return [*META, *(f"{field}_objetivo" for field in META), "tipo", "puesto", "I", "p_hit", "L", "k",
            "inicio_fuente", "fin_fuente", "inicio_objetivo", "fin_objetivo", "indice_fuente",
            "indice_objetivo", "bloques_fuente", "valores_bloques", "vector_fuente",
            "vector_objetivo", "iguales", "cercanas", "distintas", "nulos", "evaluables",
            "no_triviales", "incompleto_fuente", "incompleto_objetivo", "color_n", "color_bruto",
            "color_biyectivo", "mapa_color", "posible_duplicado_catalogo", "c", "razon_simple"]


def save_controls(out, controls, diagnostic_lines, phase):
    content = ["# Controles de bloques", "", phase, "",
               *format_table(("Control", "Estado", "Resultado"), controls), *diagnostic_lines]
    (out / "controles.md").write_text("\n".join(content) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick", action="store_true", help="Usa 3 réplicas N1v.")
    parser.add_argument("--no-knots-cero", action="store_true",
                        help="Amplía el diagnóstico de sensibilidad a P5 y P6; el análisis principal sigue con NULL.")
    args = parser.parse_args()
    tick = perf_counter()
    r = CONFIG["replicas_quick" if args.quick else "replicas"]
    out = OUT / "quick" if args.quick else OUT
    out.mkdir(parents=True, exist_ok=True)

    fichas = load_fichas("medium")
    weights = value_weights(np.concatenate([f.values for f in fichas]))
    selected = [f for f in fichas if f.quipu_id in CONFIG["puruchuco_publicado"]]
    small = Search(selected)
    small_hits = small.run(small.values, weights)
    rank_hits(small_hits)
    early_rows, passed = control_rows(selected, small_hits)
    diag_rows, diagnostic_lines = diagnostic_tables(selected, args.no_knots_cero)
    print("Controles iniciales (búsqueda sobre las seis fichas publicadas)", flush=True)
    for line in format_table(("Control", "Estado", "Resultado"), early_rows + diag_rows):
        print(line, flush=True)
    if not passed:
        save_controls(out, early_rows + diag_rows, diagnostic_lines,
                      "Falló un control obligatorio antes de buscar en Medium; ver posiciones y conteos.")
        raise SystemExit("P1 o P2 falló en la búsqueda genérica de control.")

    corpus = Search(fichas)
    hits = corpus.run(corpus.values, weights)
    rank_hits(hits)
    print(f"Real en {perf_counter() - tick:.2f} s: " +
          ", ".join(f"{LABELS[k]}={len(hits[k])}" for k in TYPES), flush=True)
    check, passed = control_rows(fichas, hits)
    if not passed:
        save_controls(out, check + diag_rows, diagnostic_lines,
                      "Falló un control obligatorio en Medium; ver posiciones y conteos.")
        raise SystemExit("P1 o P2 falló en la búsqueda genérica en Medium.")

    rng = np.random.default_rng(CONFIG["semilla"])
    known = [np.flatnonzero(np.isfinite(f.values)) + start for f, start in zip(fichas, corpus.starts)]
    null_counts = {kind: [] for kind in TYPES}
    null_maxima = {kind: [] for kind in TYPES}
    null_rows = []
    for i in range(1, r + 1):
        started = perf_counter()
        shuffled = corpus.values.copy()
        for positions in known:
            shuffled[positions] = rng.permutation(shuffled[positions])
        sample = corpus.run(shuffled, weights)
        row = dict(replica=i)
        for kind in TYPES:
            n = len(sample[kind])
            high = max((hit.score for hit in sample[kind]), default=-math.inf)
            null_counts[kind].append(n)
            null_maxima[kind].append(high)
            row[f"hits_{kind}"] = n
            row[f"max_I_{kind}"] = high if n else ""
        row["segundos"] = perf_counter() - started
        null_rows.append(row)
        print(f"N1v {i:02d}/{r}: {row['hits_suma']}/{row['hits_dup']}/{row['hits_prop']} hits "
              f"en {row['segundos']:.2f} s", flush=True)

    rank_hits(hits, null_maxima)
    controls, _ = control_rows(fichas, hits)
    controls += diag_rows
    save_controls(out, controls, diagnostic_lines,
                  f"P1 y P2 pasan con la búsqueda genérica. Puestos de todo Medium, N1v con {r} réplicas. "
                  "IG/CE/DI/NULL: iguales, cercanas, distintas y no evaluables.")
    for kind, group in hits.items():
        write_csv(out / f"hits_{kind}.csv", (serialize_hit(fichas, kind, h) for h in group), hit_fields())
    write_csv(out / "nulos.csv", null_rows)

    model = Search(load_fichas("huanuco"))
    reference = model.run(model.values, weights)
    statistics = corpus_statistics(hits, null_counts, null_maxima)
    p1, _ = published_search(fichas, hits)
    with TemporaryDirectory(prefix="quipu-bloques-") as cache:
        os.environ.setdefault("MPLCONFIGDIR", cache)
        plot_results(out, statistics, null_counts, p1, fichas)
    meta = dict(quick=args.quick, sensibilidad_p5_p6=args.no_knots_cero, replicas=r,
                semilla=CONFIG["semilla"], segundos=perf_counter() - tick,
                referencia={kind: len(group) for kind, group in reference.items()},
                globales=statistics)
    (out / "resumen.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    report = out / "BLOQUES.md" if args.quick else HERE / "BLOQUES.md"
    write_report(report, meta=meta, controls=controls, diagnostics=diagnostic_lines,
                 statistics=statistics, coverage=coverage_stats(fichas),
                 model=model, corpus=corpus, fichas=fichas, hits=hits,
                 with_sensitivity=args.no_knots_cero, quick_duration=read_quick_duration())
    print(f"Corrida {'rápida' if args.quick else 'completa'} en {perf_counter() - tick:.2f} s. "
          f"Salidas: {out.relative_to(ROOT)}", flush=True)


if __name__ == "__main__":
    main()
