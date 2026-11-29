"""try-12 · Parser y cruce de datos públicos del Khipu Field Guide (KFG, Ashok Khosla).

Fuentes:
  - Ascher Sums Overview:
    https://www.khipufieldguide.com/notebook/analyses/ascher_sums_overview.html
  - Pendant-Pendant Sum Relation database (6.956 sumas):
    https://www.khipufieldguide.com/notebook/fieldmarks/analyses/database/pendant_pendant_sum_relation.html
  - Ascher Sum Browser (Fieldmarks index, 711 khipus):
    https://www.khipufieldguide.com/notebook/fieldmarks/index.html
  - Top Cord Sums / Group-Group Sums / Group Sum Bands:
    https://www.khipufieldguide.com/notebook/fieldmarks/analyses/database/sum_top_cords_relation.html
    https://www.khipufieldguide.com/notebook/fieldmarks/analyses/database/group_group_sum_relation.html
    https://www.khipufieldguide.com/notebook/fieldmarks/analyses/database/group_sum_bands_relation.html
"""
from __future__ import annotations

import ast
import html
import re
import sqlite3
import urllib.request
from collections import Counter
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
DATA = REPO / "data"
CACHE_DIR = ROOT / "kfg_cache"

URLS = {
    "db_pps.html": "https://www.khipufieldguide.com/notebook/fieldmarks/analyses/database/pendant_pendant_sum_relation.html",
    "notebook_fieldmarks_index.html": "https://www.khipufieldguide.com/notebook/fieldmarks/index.html",
    "db_sum_top_cords.html": "https://www.khipufieldguide.com/notebook/fieldmarks/analyses/database/sum_top_cords_relation.html",
    "db_group_group_sum.html": "https://www.khipufieldguide.com/notebook/fieldmarks/analyses/database/group_group_sum_relation.html",
    "db_group_sum_bands.html": "https://www.khipufieldguide.com/notebook/fieldmarks/analyses/database/group_sum_bands_relation.html",
}


def asegurar_cache(cache_dir: Path = CACHE_DIR) -> None:
    """Garantiza que los HTML del KFG estén en cache_dir; si falta alguno, lo descarga."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    for fname, url in URLS.items():
        fpath = cache_dir / fname
        if not fpath.exists():
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (hack-quipu)"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                fpath.write_bytes(resp.read())


def _parse_html_table(fpath: Path) -> tuple[list[str], list[list[str]]]:
    text = fpath.read_text(encoding="utf-8", errors="replace")
    ths = [
        re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", x)).strip()
        for x in re.findall(r"<th[^>]*>(.*?)</th>", text, flags=re.S)
    ]
    rows = []
    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", text, flags=re.S):
        tds = re.findall(r"<td[^>]*>(.*?)</td>", r, flags=re.S)
        if len(tds) != len(ths):
            continue
        rows.append([
            re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", x))).strip()
            for x in tds
        ])
    return ths, rows


def parse_summands_string(s_str: str) -> list[dict]:
    """Parsea la cadena 'COLOR@[g, i]:valor + ...' de la última columna de db_pps.html."""
    out = []
    if not s_str:
        return out
    for part in s_str.split(" + "):
        part = part.strip()
        m = re.match(r"^(.*?)@\[(\d+),\s*(\d+)\]:(-?\d+)$", part)
        if m:
            out.append({
                "color": m.group(1).strip(),
                "group": int(m.group(2)),
                "pos": int(m.group(3)),
                "value": int(m.group(4)),
            })
        else:
            m2 = re.search(r":(-?\d+)$", part)
            if m2:
                out.append({
                    "color": "",
                    "group": -1,
                    "pos": -1,
                    "value": int(m2.group(1)),
                })
    return out


def cargar_kfg_pps(cache_dir: Path = CACHE_DIR) -> list[dict]:
    """Lee las 6.956 sumas colgante-colgante de db_pps.html."""
    asegurar_cache(cache_dir)
    _, rows = _parse_html_table(cache_dir / "db_pps.html")
    out = []
    for r in rows:
        # Columnas:
        # 0: #, 1: Name, 2: Sum Cord Name, 3: Sum Cord Index, 4: Sum Cord Value,
        # 5: Sum Cord Color, 6: Num Summand Cords, 7: Handedness, ..., 22: Summands
        try:
            g_idx, p_idx = ast.literal_eval(r[3])
        except Exception:
            g_idx, p_idx = -1, -1
        summands_raw = r[-1]
        summands = parse_summands_string(summands_raw)
        pos_values = tuple(x["value"] for x in summands if x["value"] > 0)
        all_values = tuple(x["value"] for x in summands)
        out.append({
            "row_id": int(r[0]) if r[0].isdigit() else len(out) + 1,
            "name": r[1],
            "sum_cord_name": r[2],
            "sum_cord_index": r[3],
            "group_index": int(g_idx),
            "pos_index": int(p_idx),
            "sum_cord_value": int(r[4]),
            "sum_cord_color": r[5],
            "num_summand_cords": int(r[6]),
            "handedness": int(r[7]),
            "has_fig8": r[8] == "True",
            "has_parity": r[21] == "True",
            "summands_str": summands_raw,
            "summands": summands,
            "pos_summand_values": pos_values,
            "all_summand_values": all_values,
            "num_pos_summands": len(pos_values),
        })
    return out


def cargar_kfg_top_cords(cache_dir: Path = CACHE_DIR) -> tuple[list[dict], Counter]:
    """Lee db_sum_top_cords.html y devuelve las filas y el conteo por kfg_id."""
    asegurar_cache(cache_dir)
    fpath = cache_dir / "db_sum_top_cords.html"
    if not fpath.exists():
        return [], Counter()
    _, rows = _parse_html_table(fpath)
    out = []
    cnt: Counter = Counter()
    for r in rows:
        name = r[1]
        cnt[name] += 1
        out.append({
            "name": name,
            "top_cord_name": r[2],
            "top_cord_index": r[3],
            "top_cord_value": int(r[4]) if r[4].lstrip("-").isdigit() else None,
            "matching_sum": int(r[5]) if r[5].lstrip("-").isdigit() else None,
            "exact_match": r[6] == "True",
            "direction": r[8],
            "summand_range": r[9],
            "summands_str": r[10],
        })
    return out, cnt


def cargar_kfg_browser(cache_dir: Path = CACHE_DIR) -> dict[str, dict]:
    """Lee notebook_fieldmarks_index.html (Ascher Sum Browser) y corrige las columnas rotuladas al revés.

    Nota de SPEC §1: en el HTML del Browser las celdas td_num_group_sums (que enlazan a group_sum_bands)
    y td_num_group_sum_bands (que enlazan a group_group_sum) están rotuladas al revés.
    """
    asegurar_cache(cache_dir)
    text = (cache_dir / "notebook_fieldmarks_index.html").read_text(encoding="utf-8", errors="replace")
    tr_matches = re.findall(r'<tr><td align="center">(\d+)</td>(.*?)</tr>', text, flags=re.S)

    _, top_cnt = cargar_kfg_top_cords(cache_dir)

    raw_cols = [
        "num_pendant_pendant_sums",
        "num_indexed_pendant_sums",
        "num_colored_pendant_sums",
        "num_subsidiary_pendant_sums",
        "num_group_sums",
        "num_group_sum_bands",
        "num_ascher_decreasing_groups",
    ]

    def _to_int(val: str) -> int:
        return int(val) if val.isdigit() else 0

    browser: dict[str, dict] = {}
    for _, body in tr_matches:
        m = re.search(r'catalog/([A-Z0-9a-z_]+)\.html">([^<]+)<', body)
        if not m:
            continue
        kfg_id = m.group(2).strip()
        vals = {}
        for c in raw_cols:
            mm = re.search(rf'<td class="td_{c}">(.*?)</td>', body, flags=re.S)
            v = mm.group(1).replace("&nbsp;", "").strip() if mm else ""
            vals[c] = _to_int(v)

        # Corrección del intercambio en el Browser:
        # td_num_group_sums sigue a td_ggs_url (que apunta a group_sum_bands)
        # td_num_group_sum_bands sigue a td_gsb_url (que apunta a group_group_sum)
        browser[kfg_id] = {
            "kfg_id": kfg_id,
            "kfg_pp": vals["num_pendant_pendant_sums"],
            "kfg_indexed": vals["num_indexed_pendant_sums"],
            "kfg_colored": vals["num_colored_pendant_sums"],
            "kfg_subsidiary": vals["num_subsidiary_pendant_sums"],
            "kfg_group_group": vals["num_group_sum_bands"],
            "kfg_group_bands": vals["num_group_sums"],
            "kfg_decreasing": vals["num_ascher_decreasing_groups"],
            "kfg_top_cords": int(top_cnt.get(kfg_id, 0)),
        }
    return browser


def cruzar_kfg_corpus(
    db_path: Path = DATA / "large" / "quipus.sqlite",
    cache_dir: Path = CACHE_DIR,
) -> tuple[list[dict], dict[tuple[str, int], dict], dict[str, tuple[str, int]]]:
    """Cruza las fichas de nuestro corpus (excluyendo QU1001) con el KFG via source_record.okr_id."""
    browser = cargar_kfg_browser(cache_dir)
    pps = cargar_kfg_pps(cache_dir)
    pps_cnt = Counter(r["name"] for r in pps)

    with closing(sqlite3.connect(f"{db_path.as_uri()}?mode=ro", uri=True)) as con:
        fichas_l1 = set(
            con.execute(
                "SELECT DISTINCT quipu_id, record_index FROM cord WHERE okr_level = 1 AND quipu_id != 'QU1001'"
            ).fetchall()
        )
        sr_rows = con.execute(
            "SELECT quipu_id, record_index, okr_id, source FROM source_record WHERE quipu_id != 'QU1001' ORDER BY quipu_id, record_index"
        ).fetchall()
        meta_q = {
            r[0]: (r[1], r[2], r[3])
            for r in con.execute("SELECT quipu_id, alias, provenance, museum FROM quipu").fetchall()
        }

    cruce_rows = []
    ficha_to_kfg: dict[tuple[str, int], dict] = {}
    kfg_to_ficha: dict[str, tuple[str, int]] = {}

    for q, ri, okr_id, src in sr_rows:
        tiene_l1 = (q, ri) in fichas_l1
        en_browser = okr_id in browser
        en_db_pps = okr_id in pps_cnt
        b_info = browser.get(okr_id, {
            "kfg_id": okr_id,
            "kfg_pp": 0,
            "kfg_indexed": 0,
            "kfg_colored": 0,
            "kfg_subsidiary": 0,
            "kfg_group_group": 0,
            "kfg_group_bands": 0,
            "kfg_decreasing": 0,
            "kfg_top_cords": 0,
        })
        alias, prov, museum = meta_q.get(q, ("", "", ""))
        row = {
            "quipu_id": q,
            "record_index": ri,
            "kfg_id": okr_id,
            "source": src,
            "alias": alias or "",
            "provenance": prov or "",
            "museum": museum or "",
            "tiene_nivel1": int(tiene_l1),
            "en_kfg_browser": int(en_browser),
            "en_kfg_db_pps": int(en_db_pps),
            "kfg_pp_db": int(pps_cnt.get(okr_id, 0)),
            **b_info,
        }
        cruce_rows.append(row)
        if tiene_l1:
            ficha_to_kfg[(q, ri)] = row
            kfg_to_ficha[okr_id] = (q, ri)

    return cruce_rows, ficha_to_kfg, kfg_to_ficha
