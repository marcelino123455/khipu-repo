#!/usr/bin/env python3
"""Genera web/data/resultados.json con NUESTROS resultados derivados para la demo web.

Qué lee (no recalcula nada; solo lee las salidas versionadas de los intentos):
  docs/consenso_metodos.csv              apoyos por quipu y método (matriz de candidatos)
  try-3/out/ranking.csv                  candidatos del árbol de sumas (q_bh)
  try-9/out/bloques/hits_suma.csv        control Puruchuco (UR068 -> UR067 / UR066) y sumas
  try-9/out/bloques/resumen.json         globales de sumas, duplicados y repartos
  try-9/out/totales/resumen_totales.json redondeo (N3c frente a N2) y unidad de QU1001
  try-10/out/formato/global.csv          formato de 6 unidades: real frente a nulos N1v, N3c, N1g
  try-10/out/formato/potencia.csv        Huánuco sintético insertado en fichas reales
  try-10/out/formato/bloques_formato.csv QU1001 (7-21) y QU0287 (columnas de UR063)
  try-10/out/formato/ranking_hasta_40.csv, perfiles.csv   evidencia por ficha
  try-10/out/posicion/*.csv              Locke, sumas internas (QU0131, QU0373) y 1:2 (QU0067)
  try-5/out/resumen.csv                  niveles de la firma de las 6 categorías (negativo)
  try-11/out/{cero_resumen,orden_mayor_menor,orden_global,zonas_orden}.csv   cero verificado, orden mayor/menor, orden de las 6 categorías
  try-12/out/{validacion_resumen,global,auditoria}.csv   control externo (Khipu Field Guide) y dirección de las sumas
  docs/top5_final.csv, docs/hallazgos.md §9             top 5 final y su regla preregistrada
  docs/fuentes/mentoria.md                               respuestas del mentor (M1–M13)
  try-4-m/README.md, try-5-m/out/{comparacion_formas,controles}.csv   línea -m (formas A–D)
  Los bloques de try-11, try-12, top 5, mentor y línea -m son OPCIONALES: si falta un archivo, se omite esa sección.

Todo el texto está en español. El JSON no contiene datos del corpus (solo ids, p-valores
y descripciones derivadas): el corpus se lee en vivo desde open-quipu/quipus en el navegador.

Uso, desde la raíz del repo:  .venv/bin/python scripts/exportar_web.py
"""
import json
import math
import re
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SALIDA = ROOT / "web" / "data" / "resultados.json"

# ---------------------------------------------------------------------------
# Cifras que NO se pueden leer de un CSV o JSON versionado. Revisarlas a mano.
# Formato: clave -> (valor, "de qué archivo sale")
# ---------------------------------------------------------------------------
CIFRAS_MANUALES = {
    "try3_p_global": (0.005, "README.md raíz, fila try-3 (test global p = 0,005). try-3/arbol.py solo lo imprime en consola y no queda en ningún CSV."),
    "puruchuco_discrepancias": ("2.904/2.908 y 161/162", "docs/hallazgos.md §4 y try-9/BLOQUES.md: son las discrepancias que publica el artículo de Urton y Brezine."),
    "unidad1pct_qu1001": ("18 de 26 cuerdas son múltiplos de 40 (p ≈ 5·10⁻⁵)", "docs/hallazgos.md §4 (try-9/TOTALES.md); resumen_totales.json solo trae S_U y p_U_N3c = 0,001."),
    "formato_n1g_p": (0.002, "docs/hallazgos.md §5.10: global.csv trae p_binomial = 0,0019; se redondea igual."),
    "huanuco_potencia_nota": ("Bloque local de QU1001 (cuerdas 7-21) insertado en 100 fichas reales, escala 1, sin ruido, nulo N3c.", "try-10/README.md y try-10/out/formato/potencia.csv (fila escala 1, ruido 0,0, S_ADJ_N3c)."),
}

# Descripción de cada columna de la matriz (docs/consenso_metodos.csv; ver scripts/consenso.py)
METODOS = [
    ("t1", "try-1", "Reglas del motivo"),
    ("t2", "try-2", "Rasgos + distancia"),
    ("t3", "try-3", "Árbol de sumas"),
    ("t4", "try-4", "TDA"),
    ("t5", "try-5", "Grupos y color"),
    ("t6", "try-6", "Firma 2 + 4"),
    ("t7", "try-7", "Contabilidad"),
    ("t8", "try-8", "QuipuBLAST"),
    ("t9b", "try-9", "Bloques paralelos"),
    ("t9u", "try-9", "Unidad del 1 %"),
    ("t10f", "try-10", "Formato + composición"),
    ("t10p", "try-10", "Posición y sumas"),
    ("t5mD", "try-5-m", "forma D (línea -m)"),
    ("t11", "try-11", "orden mayor"),
    ("t12", "try-12", "sumas de Ascher (KFG)"),
]
# códigos que solo aparecen en docs/top5_final.csv
NOMBRES_EXTRA = {"t1m": "6 unidades (línea -m)"}
# respuestas largas de mentoria.md: se citan solo las frases que contienen estas palabras
FRAGMENTO_RESPUESTA = {"M8": ("400", "Costa")}
CONTROLES_IDS = ["QU0287", "QU0297", "QU0288", "QU0292", "QU0290", "QU0291", "QU0131", "QU0067", "QU0048"]


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------
def leer_csv(ruta):
    p = ROOT / ruta
    if not p.exists():
        print(f"  [omitido] no existe {ruta}", file=sys.stderr)
        return None
    try:
        return pd.read_csv(p, encoding="utf-8-sig")
    except Exception as e:  # noqa: BLE001
        print(f"  [omitido] {ruta}: {e}", file=sys.stderr)
        return None


def leer_json(ruta):
    p = ROOT / ruta
    if not p.exists():
        print(f"  [omitido] no existe {ruta}", file=sys.stderr)
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def limpio(x):
    """NaN/inf -> None y numpy -> tipos de Python, para que el JSON sea válido."""
    if isinstance(x, dict):
        return {str(k): limpio(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [limpio(v) for v in x]
    if hasattr(x, "item") and not isinstance(x, (str, bytes)):
        try:
            x = x.item()
        except Exception:  # noqa: BLE001
            pass
    if isinstance(x, float):
        return None if (math.isnan(x) or math.isinf(x)) else x
    if x is pd.NA:
        return None
    return x


def num(x, nd=None):
    if x is None:
        return None
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    if math.isnan(v) or math.isinf(v):
        return None
    return round(v, nd) if nd is not None else v


def fila(df, **cond):
    """Primera fila que cumple las condiciones, o None."""
    if df is None:
        return None
    m = pd.Series(True, index=df.index)
    for k, v in cond.items():
        if k not in df.columns:
            return None
        m &= df[k] == v
    sub = df[m]
    return None if sub.empty else sub.iloc[0]


def pfmt(p):
    """Texto de un p-valor con coma decimal."""
    if p is None:
        return "—"
    if p < 0.0001:
        return f"{p:.5f}".replace(".", ",")  # p. ej. 0,00001 (B = 99.999 réplicas)
    if p < 0.001:
        return f"{p:.4f}".replace(".", ",")
    return f"{p:.3f}".replace(".", ",").rstrip("0").rstrip(",") if p < 0.1 else f"{p:.2f}".replace(".", ",")


def d1(x):
    return "—" if x is None else f"{x:.2f}".replace(".", ",")


# ---------------------------------------------------------------------------
# Secciones
# ---------------------------------------------------------------------------
def construir_candidatos(consenso):
    if consenso is None:
        return [], [], 0
    conocidas = {c for c, _, _ in METODOS}
    extra = [c for c in consenso.columns if c not in conocidas and c not in ("quipu_id", "apoyos", "provenance", "museum")]
    metodos = [{"id": c, "intento": i, "nombre": n} for c, i, n in METODOS if c in consenso.columns]
    for c in extra:  # columnas nuevas (p. ej. t11 si scripts/consenso.py ya las agrega)
        metodos.append({"id": c, "intento": c, "nombre": c})
    filas = []
    for _, r in consenso.sort_values(["apoyos", "quipu_id"], ascending=[False, True]).iterrows():
        celdas = {}
        for m in metodos:
            v = r.get(m["id"])
            if isinstance(v, str) and v.strip():
                celdas[m["id"]] = v.strip()
        filas.append({
            "id": r["quipu_id"],
            "apoyos": int(r["apoyos"]),
            "procedencia": r.get("provenance") if isinstance(r.get("provenance"), str) else None,
            "museo": r.get("museum") if isinstance(r.get("museum"), str) else None,
            "celdas": celdas,
        })
    return metodos, filas, int((consenso["apoyos"] >= 3).sum())


def evidencia_por_quipu(ids, consenso, t3, t9s, t9d, t9p, f40, sumas, locke, prop, b_form):
    """Frases cortas por ficha, con la fuente. Solo para los ids pedidos."""
    ev = {i: [] for i in ids}

    def add(i, fuente, texto, tipo="neutro"):
        if i in ev and not any(e["texto"] == texto for e in ev[i]):
            ev[i].append({"fuente": fuente, "texto": texto, "tipo": tipo})

    if t3 is not None:
        for _, r in t3[t3["quipu_id"].isin(ids)].iterrows():
            q = num(r.get("q_bh"))
            if q is None or q > 0.10:
                continue  # solo los candidatos con q ≤ 0,10; el resto es ruido en la ficha
            add(r["quipu_id"], "try-3 · árbol de sumas",
                f"score {d1(num(r.get('score')))}, {int(r['n_reglas'])} reglas evaluables, p = {pfmt(num(r.get('p')))}, q = {pfmt(q)} (BH)."
                if pd.notna(r.get("n_reglas")) else f"p = {pfmt(num(r.get('p')))}, q = {pfmt(q)} (BH).",
                "positivo" if q is not None and q <= 0.10 else "neutro")
    for df, etiqueta in ((t9s, "suma"), (t9d, "duplicado"), (t9p, "reparto")):
        if df is None:
            continue
        for _, r in df.iterrows():
            ph = num(r.get("p_hit"))
            if ph is None or ph > 0.05:
                continue
            destino = r.get("quipu_id_objetivo")
            donde = "" if destino == r["quipu_id"] else f" → {destino}"
            add(r["quipu_id"], "try-9 · bloques paralelos",
                f"{etiqueta} {r.get('bloques_fuente', '')}{donde}: iguales/cercanas/distintas/sin valor = "
                f"{int(r['iguales'])}/{int(r['cercanas'])}/{int(r['distintas'])}/{int(r['nulos'])} (p_hit = {pfmt(ph)}).", "positivo")
    if f40 is not None:
        for _, r in f40[f40["quipu_id"].isin(ids)].iterrows():
            rob = bool(r.get("robusto_N1g")) if pd.notna(r.get("robusto_N1g")) else False
            add(r["quipu_id"], "try-10 · formato + composición",
                f"mejor bloque {r.get('tipo_mejor_bloque')} de {int(r['n_cuerdas_bloque'])} cuerdas, score {d1(num(r.get('score')))}; "
                f"{'robusto' if rob else 'no robusto'} al nulo N1g.", "positivo" if rob else "cautela")
    if sumas is not None:
        for _, r in sumas[sumas["quipu_id"].isin(ids)].iterrows():
            add(r["quipu_id"], "try-10 · sumas internas",
                f"{r['rangos_partes']} suman {r['rango_total']}: exactas {int(r['iguales'])}, cercanas {int(r['cercanas'])} de {int(r['n_eval'])} posiciones "
                f"(p = {pfmt(num(r.get('p_ficha')))}); partes {str(r['fracciones_pct']).replace('.', ',')}.", "positivo")
    if locke is not None:
        ex = locke[(locke["coincidencia"] == "exacta") & locke["quipu_id"].isin(ids)]
        for qid, g in ex.groupby("quipu_id"):
            add(qid, "try-10 · regla de Locke",
                f"{len(g)} cuerda(s) superior(es) igualan la suma de sus colgantes vecinas (p_ficha = {pfmt(num(g['p_ficha'].iloc[0]))}).", "positivo")
    if prop is not None:
        for _, r in prop[prop["quipu_id"].isin(ids)].iterrows():
            q = num(r.get("q"))
            if r.get("evaluable") and q is not None and q <= 0.10:
                add(r["quipu_id"], "try-10 · 1:2 en cuerdas",
                    f"S_12 = {int(r['S_12'])} (azar {d1(num(r.get('media_nulo')))}), p = {pfmt(num(r.get('p')))}, q = {pfmt(q)}.", "positivo")
    if b_form is not None:
        for qid in ("QU0287",):
            g = b_form[(b_form["quipu_id"] == qid) & (b_form["tipo"] == "F-ESP")]
            for _, r in g.iterrows():
                add(qid, "try-10 · formato por espaciado",
                    f"bloque de {int(r['cuerda_inicio'])} a {int(r['cuerda_fin'])} cuerdas con unidades de tamaños {r['tamaños']} (control: 6 columnas de UR063).", "positivo")
    return ev


def construir_controles(hits_s, sumas, prop, b_form, t9_json):
    controles = []
    # 1. Puruchuco entre fichas
    for destino, nombre in (("QU0291", "UR067"), ("QU0290", "UR066")):
        if hits_s is None:
            break
        sub = hits_s[(hits_s["quipu_id"] == "QU0292") & (hits_s["quipu_id_objetivo"] == destino)]
        if sub.empty:
            continue
        r = sub.sort_values("puesto").iloc[0]
        controles.append({
            "id": f"puruchuco-{destino}", "clave": "Puruchuco",
            "titulo": f"UR068 (QU0292) A + B + C = {nombre} ({destino})",
            "entre_fichas": True,
            "detalle": f"Suma posición por posición {r['bloques_fuente']} → {destino}: iguales/cercanas/distintas/sin valor = "
                       f"{int(r['iguales'])}/{int(r['cercanas'])}/{int(r['distintas'])}/{int(r['nulos'])}. Búsqueda genérica, sin codificar la ficha.",
            "iguales": int(r["iguales"]), "cercanas": int(r["cercanas"]), "distintas": int(r["distintas"]), "nulos": int(r["nulos"]),
            "p": num(r["p_hit"]), "puesto": int(r["puesto"]), "fuente": "try-9/out/bloques/hits_suma.csv",
            "publicado": "Urton y Brezine (2005, 2007)",
        })
    # 2. QU0131 suma interna
    if sumas is not None:
        r = fila(sumas, quipu_id="QU0131")
        if r is not None:
            controles.append({
                "id": "qu0131", "clave": "QU0131", "titulo": "QU0131 (Ica): G2 + G3 + G4 = G1 dentro de la misma ficha",
                "entre_fichas": False,
                "detalle": f"{r['rangos_partes']} suman {r['rango_total']}: exactas {int(r['iguales'])}, cercanas {int(r['cercanas'])} de {int(r['n_eval'])} posiciones; "
                           f"reparto constante {str(r['fracciones_pct']).replace('.', ',')}.",
                "iguales": int(r["iguales"]), "cercanas": int(r["cercanas"]), "distintas": int(r["distintas"]), "nulos": int(r["nulos"]),
                "p": num(r["p_ficha"]), "fuente": "try-10/out/posicion/sumas_internas.csv",
                "publicado": "Urton (2025), fig. 34",
            })
    # 3. QU0287: 6 columnas
    if b_form is not None:
        g = b_form[(b_form["quipu_id"] == "QU0287") & (b_form["tipo"] == "F-ESP")]
        if not g.empty:
            tam = " · ".join(str(t) for t in g["tamaños"].tolist())
            controles.append({
                "id": "qu0287", "clave": "QU0287", "titulo": "QU0287 (UR063): las 6 columnas publicadas",
                "entre_fichas": False,
                "detalle": f"El detector de formato por espaciado devuelve unidades de tamaños {tam} sin conocer la ficha.",
                "p": None, "fuente": "try-10/out/formato/bloques_formato.csv", "publicado": "Urton y Brezine (2007): UR063 en 6 columnas",
            })
    # 4. QU0067: 1:2
    if prop is not None:
        r = fila(prop, quipu_id="QU0067")
        if r is not None:
            controles.append({
                "id": "qu0067", "clave": "QU0067", "titulo": "QU0067: grupos consecutivos en razón 1:2 (el quipu «real» de Urton)",
                "entre_fichas": False,
                "detalle": f"{int(r['S_12'])} pares de grupos vecinos 1:2 frente a {d1(num(r['media_nulo']))} esperados al barajar el orden de los grupos.",
                "real": num(r["S_12"]), "azar": num(r["media_nulo"]), "p": num(r["p"]), "q": num(r["q"]),
                "fuente": "try-10/out/posicion/proporcional.csv", "publicado": "Urton (2025)",
            })
    # 5. QU1001 referencia
    if b_form is not None:
        r = fila(b_form, quipu_id="QU1001", tipo="F-COL")
        if r is not None:
            controles.append({
                "id": "qu1001", "clave": "QU1001", "titulo": "QU1001: el bloque local (cuerdas 7-21) como 6 tramos de color",
                "entre_fichas": False,
                "detalle": f"Tamaños de las 6 unidades: {r['tamaños']}.",
                "p": None, "fuente": "try-10/out/formato/bloques_formato.csv", "publicado": "Ficha oficial del reto",
            })
    return controles


def construir_escalera(t9_json, tot_json, g_form, pot, locke_g, sumas_g, prop_g, t5):
    """Pares real-frente-a-azar para las barras. Cada entrada: real, azar, p, nota."""
    escalon = []

    # --- positivos con nulo
    pos = []
    if t9_json:
        et = {"R-SUMA": "Sumas posición por posición entre bloques", "R-DUP": "Bloques duplicados", "R-PROP": "Repartos proporcionales"}
        for g in t9_json.get("globales", []):
            pos.append({"etiqueta": et.get(g["tipo"], g["tipo"]), "real": num(g["real"]), "azar": num(g["media_nulo"]), "p": num(g["p"]),
                        "fuente": "try-9/out/bloques/resumen.json", "nulo": "N1v, 200 réplicas"})
    if locke_g is not None:
        r = fila(locke_g, region="total")
        if r is not None:
            pos.append({"etiqueta": "Regla de Locke (cuerda superior = suma de colgantes)", "real": num(r["exactas_total_real"]), "azar": num(r["media_nulo"]),
                        "p": num(r["p_global"]), "fuente": "try-10/out/posicion/locke_global.csv", "nulo": "9.999 réplicas"})
    if sumas_g is not None:
        r = fila(sumas_g, region="total")
        if r is not None:
            pos.append({"etiqueta": "Sumas internas (una parte de la ficha suma a otra)", "real": num(r["hits_real"]), "azar": num(r["media_nulo"]),
                        "p": num(r["p_global"]), "fuente": "try-10/out/posicion/sumas_internas_global.csv", "nulo": "9.999 réplicas"})
    escalon.append({"id": "positivos", "titulo": "Lo que sí supera al azar", "items": pos})

    # --- nulos que conservan el redondeo
    red = []
    if tot_json:
        for g in tot_json.get("global", []):
            if g.get("test") == "total_S_G_redondos":
                red.append({"etiqueta": f"Subtotales de grupo redondos (nulo {g['nulo']})", "real": num(g["valor_real"]), "azar": num(g["media_nulo"]),
                            "p": num(g["p_empirico"]), "fuente": "try-9/out/totales/resumen_totales.json",
                            "nota": "Con N3c (conserva el redondeo de cada cuerda) el exceso desaparece." if g["nulo"] == "N3c" else "Con N2 (no conserva el redondeo) parece significativo: es el redondeo."})
    if g_form is not None:
        for combo, et in (("S_ADJ_N1v", "Pares/2:1/10:1 en bloques de 6 unidades (N1v)"),
                          ("S_ADJ_N1g", "Ídem, barajando dentro del grupo (N1g)"),
                          ("S_ADJ_N3c", "Ídem, conservando el redondeo (N3c)")):
            r = fila(g_form, combo=combo, region="total")
            if r is not None:
                red.append({"etiqueta": et, "real": num(r["p_le_005"]), "azar": num(r["esperados"]), "p": num(r["p_binomial"]),
                            "n": num(r["evaluables"]), "fuente": "try-10/out/formato/global.csv",
                            "nota": "Fichas con p ≤ 0,05 frente a las esperadas."})
    escalon.append({"id": "redondeo", "titulo": "Nulos que conservan el redondeo", "items": red})

    # --- negativos
    neg = []
    if t5 is not None:
        r = t5[t5["nivel"].astype(str).str.startswith("N4")]
        if not r.empty:
            r = r.iloc[0]
            neg.append({"etiqueta": "Firma completa de las 6 categorías (try-5, nivel 4)", "real": num(r["real"]), "azar": num(r["azar_media"]),
                        "p": num(r["p"]), "fuente": "try-5/out/resumen.csv", "nota": "Ningún quipu llega al nivel 4; Huánuco sí."})
    if prop_g is not None:
        r = fila(prop_g, region="total")
        if r is not None:
            neg.append({"etiqueta": "1:2 en número de cuerdas, en todo el corpus", "real": num(r["S_12_real"]), "azar": num(r["media_nulo"]),
                        "p": num(r["p_global"]), "fuente": "try-10/out/posicion/proporcional_global.csv",
                        "nota": "Solo QU0067 destaca; no es un patrón regional."})
    escalon.append({"id": "negativos", "titulo": "Resultados negativos que reportamos", "items": neg})
    return escalon


def construir_potencia(pot):
    if pot is None:
        return None
    out = {}
    base = pot[(pot["escala"].astype(str) == "1") & (pot["ruido"].astype(float, errors="ignore") == 0.0) & (pot["combo"] == "S_ADJ_N3c")] if "ruido" in pot else pot.iloc[0:0]
    r_real = fila(base, tipo="real")
    r_sen = fila(base, tipo="señuelo")
    sin = pot[(pot["tipo"] == "sin inserción") & (pot["combo"] == "S_ADJ_N3c")]
    r_sin = None if sin.empty else sin.iloc[0]
    if r_real is not None and r_sen is not None and r_sin is not None:
        out["barras"] = [
            {"etiqueta": "Sin insertar nada", "valor": num(r_sin["tasa_p_le_005"]), "n": int(r_sin["n_anfitrionas"])},
            {"etiqueta": "Señuelo (mismo bloque, unidades barajadas)", "valor": num(r_sen["tasa_p_le_005"]), "n": int(r_sen["n_anfitrionas"])},
            {"etiqueta": "Bloque local de Huánuco insertado", "valor": num(r_real["tasa_p_le_005"]), "n": int(r_real["n_anfitrionas"])},
        ]
        out["deteccion_formato"] = num(r_real["tasa_formato"])
        out["nulo"] = "N3c (conserva el redondeo), estadístico S_ADJ, p ≤ 0,05"
    # barrido de escalas con el nulo N3c
    esc = []
    for e in ("1", "1/10"):  # a otras escalas N3c es poco informativo (try-10/README.md); no se muestran
        r = fila(pot[(pot["ruido"].astype(float) == 0.0) & (pot["combo"] == "S_ADJ_N3c")], escala=e, tipo="real")
        r1 = fila(pot[(pot["ruido"].astype(float) == 0.0) & (pot["combo"] == "S_ADJ_N1v")], escala=e, tipo="real")
        if r is not None:
            esc.append({"escala": e, "n3c": num(r["tasa_p_le_005"]), "n3c_evaluables": num(r["n_p_evaluable"]),
                        "n1v": None if r1 is None else num(r1["tasa_p_le_005"])})
    out["por_escala"] = esc
    return out


def construir_cifras(consenso, n3, potencia, g_form, locke_g, sumas_g, hits_s):
    cifras = []
    if potencia and potencia.get("barras"):
        cifras.append({"valor": f"{round(potencia['deteccion_formato'] * 100)} %", "texto": "del formato de Huánuco insertado en fichas reales se detecta (potencia medida)",
                       "fuente": "try-10/out/formato/potencia.csv"})
    if hits_s is not None:
        r = fila(hits_s[hits_s["quipu_id"] == "QU0292"], quipu_id_objetivo="QU0291")
        if r is not None:
            cifras.append({"valor": f"p = {pfmt(num(r['p_hit']))}", "texto": "recupera la contabilidad publicada de Puruchuco (UR068 = UR067) sin codificarla",
                           "fuente": "try-9/out/bloques/hits_suma.csv"})
    if g_form is not None:
        r = fila(g_form, combo="S_ADJ_N3c", region="total")
        if r is not None:
            cifras.append({"valor": f"{int(r['p_le_005'])} de {int(r['evaluables'])}", "texto": f"bloques de 6 unidades «tipo Huánuco» frente a {d1(num(r['esperados']))} por redondeo (p = {pfmt(num(r['p_binomial']))}): no hay formato completo",
                           "fuente": "try-10/out/formato/global.csv"})
    if sumas_g is not None and locke_g is not None:
        rs, rl = fila(sumas_g, region="total"), fila(locke_g, region="total")
        if rs is not None and rl is not None:
            cifras.append({"valor": f"{int(rs['hits_real'])} y {int(rl['exactas_total_real'])}", "texto": f"sumas internas (azar {d1(num(rs['media_nulo']))}) y cuerdas Locke (azar {d1(num(rl['media_nulo']))}): sí aparece contabilidad",
                           "fuente": "try-10/out/posicion/*_global.csv"})
    return cifras


def azar_consenso(consenso, R=20000, semilla=2026, n_fichas=587):
    """Línea base de scripts/consenso.py (mismo sorteo y semilla): si cada método eligiera al azar el mismo
    número de fichas, ¿cuántas tendrían ≥ 2 o ≥ 3 apoyos? Los tamaños salen de las celdas no vacías del CSV."""
    import numpy as np
    cols = [c for c in consenso.columns if c not in ("quipu_id", "apoyos", "provenance", "museum")]
    tam = [int(consenso[c].fillna("").astype(str).str.strip().ne("").sum()) for c in cols]
    rng = np.random.default_rng(semilla)
    c2, c3 = np.zeros(R), np.zeros(R)
    for i in range(R):
        cnt = np.zeros(n_fichas, int)
        for k in tam:
            cnt[rng.choice(n_fichas, k, replace=False)] += 1
        c2[i], c3[i] = (cnt >= 2).sum(), (cnt >= 3).sum()
    o2, o3 = int((consenso["apoyos"] >= 2).sum()), int((consenso["apoyos"] >= 3).sum())
    return {"azar_2_o_mas": round(float(c2.mean()), 1), "azar_3_apoyos": round(float(c3.mean()), 2),
            "p_2_o_mas": float((c2 >= o2).mean()), "p_3_apoyos": float((c3 >= o3).mean()), "sorteos": R, "semilla": semilla,
            "fuente": "scripts/consenso.py (misma línea base: 587 fichas, tamaños de cada método leídos de docs/consenso_metodos.csv)"}


# ---------------------------------------------------------------------------
# Resultados de try-11, try-12, top 5, mentor y línea -m (todos opcionales)
# ---------------------------------------------------------------------------
def construir_kfg(val, glob, aud):
    """try-12: control externo con el Khipu Field Guide y dirección de las sumas (R2, todas las regiones)."""
    if val is None:
        return None
    nombres = {"R0": "NULL ≠ 0", "R2": "cero verificado (principal)", "R3": "estricta (sin cuerdas rotas)"}
    reglas = []
    for _, r in val.iterrows():
        reglas.append({
            "regla": r["regla"], "nombre": nombres.get(r["regla"], r["regla"]), "n_fichas": int(r["n_fichas_cruzadas_browser"]),
            "spearman": num(r["spearman_r"]), "recall_mapeadas": num(r["recall_sobre_mapeadas"]), "recall_global": num(r["recall_global"]),
            "precision": num(r["precision_global"]), "kfg_sumas": int(r["kfg_sumas_en_corpus"]), "nuestras_sumas": int(r["nuestras_sumas_min2"]),
            "recuperadas": int(r["recuperadas_total"]),
        })
    out = {"reglas": reglas, "principal": "R2", "fuente": "try-12/out/validacion_resumen.csv"}
    if glob is not None:
        g = glob[(glob["regla"] == "R2") & (glob["region"] == "TODAS")]
        if not g.empty:
            etq = {"N1g": "Barajar dentro del grupo", "N_orden_mayor": "Permutar grupos completos", "N1v": "Barajar toda la ficha"}
            out["direccion"] = {
                "real": num(g.iloc[0]["f_der_real"]),
                "nulos": [{"id": r["nulo"], "etiqueta": etq.get(r["nulo"], r["nulo"]), "media": num(r["f_der_nulo_media"]), "sd": num(r["f_der_nulo_sd"]), "p": num(r["p_f_der"])}
                          for nulo in ("N1g", "N_orden_mayor", "N1v") for _, r in g[g["nulo"] == nulo].iterrows()],
                "fichas_q10": int(g["fichas_q10_obs"].sum()), "n_fichas": int(g.iloc[0]["n_fichas_sin_dup"]),
                # el mínimo p posible es 1/(B+1): de ahí salen las réplicas hechas
                "replicas": int(round(1 / float(g["p_f_der"].min()))) - 1,
                "fuente": "try-12/out/global.csv (regla R2, región TODAS)",
            }
    if aud is not None:
        adv = aud["advertencias"].fillna("").astype(str).str.strip().ne("")
        out["auditoria"] = {"n": int(len(aud)), "con_advertencias": int(adv.sum()),
                            "duplicados": int(aud["familia_duplicados"].fillna("").astype(str).str.strip().ne("").sum()),
                            "mas_de_la_mitad_rotas": int((pd.to_numeric(aud["frac_rotas"], errors="coerce") > 0.5).sum()),
                            "fuente": "try-12/out/auditoria.csv"}
    return out


def construir_cero(cero):
    """try-11: regla «sin nudos = 0 solo en cuerdas enteras» (R2) frente a R0 y R1, con Puruchuco."""
    if cero is None:
        return None
    pur = cero[(cero["nivel"].astype(str) == "Puruchuco") & cero["quipu_id"].isna()]
    nombres = {"R0": "R0 · NULL ≠ 0", "R1": "R1 · todo «sin nudos» = 0", "R2": "R2 · cero solo en cuerdas enteras"}
    reglas = [{"regla": r["regla"], "nombre": nombres.get(r["regla"], r["regla"]), "posiciones": int(r["posiciones"]),
               "iguales": int(r["igual"]), "cercanas": int(r["cercana"]), "distintas": int(r["distinta"]), "no_evaluables": int(r["no_evaluable"])}
              for _, r in pur.sort_values("regla").iterrows() if r["regla"] in nombres]
    corpus = cero[(cero["nivel"].astype(str) == "corpus") & (cero["region"].astype(str) == "todas")]
    cor = {}
    for _, r in corpus.iterrows():
        cor[r["regla"]] = {"ceros": int(r["n_cuerdas_nuevos_ceros"]), "fichas_ganan_grupo": int(r["n_fichas_ganan_grupo"]),
                           "grupos_ganados": int(r["n_grupos_ganados"]), "n_fichas": int(r["n_fichas"])}
    if not reglas:
        return None
    return {"puruchuco": reglas, "corpus": cor, "fuente": "try-11/out/cero_resumen.csv"}


def construir_orden_mm(mm):
    if mm is None:
        return None
    d = mm[(mm["regla"] == "R2") & (mm["region"].astype(str) == "todas")]
    desc = {"E_forma": "Pares de grupos vecinos del mismo tamaño", "E_prop": "Grupos vecinos en razón 1:1, 2:1 o 10:1",
            "E_total": "Un grupo igual a la suma de 2–6 grupos contiguos", "e_prop": "Cuerdas vecinas en esas razones (dentro del grupo)"}
    items = []
    for est in ("E_forma", "E_prop", "E_total", "e_prop"):
        r = fila(d, estadistico=est)
        if r is None:
            continue
        items.append({"id": est, "etiqueta": desc[est], "orden": r["orden"], "z": num(r["z"], 2), "observados": num(r["observados"]), "esperados": num(r["esperados"], 1),
                      "p": num(r["p"]), "n": int(r["n_fichas_evaluables"]), "fichas_p05": int(r["fichas_p05"]), "fichas_p05_esperadas": num(r["fichas_p05_esperadas"], 1)})
    return {"items": items, "permutaciones": int(d["B"].iloc[0]) if "B" in d.columns and not d.empty else None,
            "fuente": "try-11/out/orden_mayor_menor.csv (regla R2, todas las regiones)"} if items else None


def construir_orden_cat(og):
    if og is None:
        return None
    d = og[(og["regla"] == "R2") & (og["region"].astype(str) == "todas") & (og["analisis_hueco"].astype(str) == "principal")
           & (og["variante"].astype(str) == "todas") & (pd.to_numeric(og["alfa"]) == 0.05)]
    items = []
    for est, nom in (("S_tam", "Tamaños"), ("S_sum", "Sumas")):
        for sentido, sn in (("canonico", "orden canónico"), ("invertido", "orden invertido")):
            r = fila(d, estadistico=est, sentido=sentido)
            if r is not None:
                items.append({"etiqueta": f"{nom}, {sn}", "real": num(r["observados"]), "azar": num(r["esperados"], 2), "p": num(r["p"]),
                              "n": int(r["n_evaluables"]), "canonico": sentido == "canonico"})
    return {"items": items, "fuente": "try-11/out/orden_global.csv (R2, hueco principal, variante «todas», α = 0,05)"} if items else None


def nombres_metodos(metodos):
    n = {m["id"]: f"{m['intento']} · {m['nombre']}" for m in metodos}
    n.update({k: v for k, v in NOMBRES_EXTRA.items() if k not in n})
    return n


def construir_top5(t5, metodos):
    """docs/top5_final.csv (regla de docs/hallazgos.md §9). Las 5 primeras filas, con lo que coincidió y lo que no."""
    if t5 is None:
        return None
    nom = nombres_metodos(metodos)
    regla_txt = None
    p = ROOT / "docs" / "hallazgos.md"
    if p.exists():
        m = re.search(r"^## 9\. Regla del top 5 final \((.*?)\)\s*$", p.read_text(encoding="utf-8"), re.M)
        regla_txt = m.group(1) if m else None
    def lista(x):
        return [nom.get(c, c) for c in str(x).split()] if isinstance(x, str) and x.strip() else []
    filas = []
    for _, r in t5.sort_values("puesto").head(5).iterrows():
        filas.append({
            "puesto": int(r["puesto"]), "id": r["quipu_id"], "alias": r.get("alias") if isinstance(r.get("alias"), str) else None,
            "region": r.get("region") if isinstance(r.get("region"), str) else None,
            "procedencia": r.get("provenance") if isinstance(r.get("provenance"), str) else None,
            "familias": int(r["familias"]), "forma_orden": lista(r.get("forma_orden")), "contabilidad": lista(r.get("contabilidad")),
            "kfg_sumas": None if pd.isna(r.get("kfg_sumas")) else int(r["kfg_sumas"]),
            "robusto_r3": bool(r["robusto_R3_u_orden_mayor"]) if pd.notna(r.get("robusto_R3_u_orden_mayor")) else None,
            "frac_rotas": num(r.get("frac_rotas"), 3), "apoyos_consenso": int(r["apoyos_consenso"]),
            "duplicado_de": r.get("duplicado_de") if isinstance(r.get("duplicado_de"), str) else None,
            "advertencias": r.get("advertencias") if isinstance(r.get("advertencias"), str) else None,
        })
    return {"filas": filas, "regla": regla_txt, "n_filas_csv": int(len(t5)), "fuente": "docs/top5_final.csv",
            "regla_fuente": "docs/hallazgos.md §9"}


def leer_mentoria():
    """Filas M1–M13 de la tabla de docs/fuentes/mentoria.md: id -> (pregunta, respuesta textual, qué cambia)."""
    p = ROOT / "docs" / "fuentes" / "mentoria.md"
    if not p.exists():
        print("  [omitido] no existe docs/fuentes/mentoria.md", file=sys.stderr)
        return {}
    out = {}
    for linea in p.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\|\s*(M\d+)\s*\|(.*)\|\s*$", linea)
        if not m:
            continue
        celdas = [c.strip() for c in m.group(2).split("|")]
        if len(celdas) >= 3:
            quitar = lambda t: re.sub(r"\*\*|`", "", t).strip()
            resp = quitar(celdas[1]).strip("«»“”\" ")
            if m.group(1) in FRAGMENTO_RESPUESTA:  # respuestas largas: solo las frases que atañen a nuestro uso
                frases = [x.strip() for x in re.split(r"(?<=[^.])\.\s+(?=[A-ZÁÉÍÓÚ0-9])", resp)]
                resp = ". ".join(x.rstrip(".") for x in frases if any(k in x for k in FRAGMENTO_RESPUESTA[m.group(1)])) + "." if any(any(k in x for k in FRAGMENTO_RESPUESTA[m.group(1)]) for x in frases) else resp
            out[m.group(1)] = {"pregunta": quitar(celdas[0]), "respuesta": resp, "cambia": quitar(celdas[2])}
    return out


def construir_mentor(kfg, cero, omm, ocat, formas, n_t3):
    """«Lo que nos dijo el mentor y cómo lo usamos»: respuesta (mentoria.md) -> cómo se usó -> resultado (cifras de los CSV)."""
    men = leer_mentoria()
    if not men:
        return None
    def f(x, nd=1):
        return "—" if x is None else f"{x:,.{nd}f}".replace(",", "§").replace(".", ",").replace("§", ".")
    res = {}
    if omm:
        it = {i["id"]: i for i in omm["items"]}
        if "E_forma" in it and "e_prop" in it:
            res["M6"] = (f"El nulo principal permuta grupos completos. En el orden mayor, los pares de grupos del mismo tamaño dan z = {f(it['E_forma']['z'])} "
                         f"({fmt_miles(it['E_forma']['observados'])} frente a {fmt_miles(it['E_forma']['esperados'])} esperados). "
                         + (f"Las sumas cambian de dirección solo si se permutan los grupos: {pct(kfg['direccion']['real'])} real frente a {pct(next(n for n in kfg['direccion']['nulos'] if n['id'] == 'N_orden_mayor')['media'])} con el nulo de orden mayor." if kfg and kfg.get("direccion") else ""))
    if cero:
        r0 = next((r for r in cero["puruchuco"] if r["regla"] == "R0"), None)
        r1 = next((r for r in cero["puruchuco"] if r["regla"] == "R1"), None)
        r2 = next((r for r in cero["puruchuco"] if r["regla"] == "R2"), None)
        c2 = cero["corpus"].get("R2")
        if r0 and r1 and r2 and c2:
            res["M10"] = (f"R2 verifica {fmt_miles(c2['ceros'])} ceros. En Puruchuco recupera {r2['iguales'] - r0['iguales']} posiciones exactas más que R0 y evita "
                          f"los {r1['distintas']} errores que introduce R1."
                          + (f" Con el KFG, el recall sobre sumas mapeadas pasa de {pct(next(r['recall_mapeadas'] for r in kfg['reglas'] if r['regla'] == 'R0'))} a {pct(next(r['recall_mapeadas'] for r in kfg['reglas'] if r['regla'] == 'R2'))}." if kfg else ""))
    if ocat:
        c = {(i["etiqueta"]): i for i in ocat["items"]}
        a, b = c.get("Sumas, orden canónico"), c.get("Sumas, orden invertido")
        t, ti = c.get("Tamaños, orden canónico"), c.get("Tamaños, orden invertido")
        if a and b and t and ti:
            res["M13"] = (f"El color solo marca fronteras y el orden se compara entre quipus. Tamaños: {f(t['real'], 0)} canónicos y {f(ti['real'], 0)} invertidos "
                          f"({f(t['azar'], 1)} esperados). Sumas: {f(a['real'], 0)} canónicas y {f(b['real'], 0)} invertidas (p = {fmt_p(a['p'])}).")
    if formas:
        fa, fb, fd = (next((x for x in formas if x["forma"] == k), None) for k in ("A", "B", "D"))
        if fa and fb:
            res["M5"] = (f"El tipo de cuenta (asignación o ejecución) deja de ser filtro. La forma B, que empezaba por él, queda con {fb['n_fichas_finales']} fichas y se descarta"
                         + (f"; la forma D (evidencia contra el azar) deja {fd['n_fichas_finales']} con q ≤ 0,10." if fd else "."))
            res["M8"] = (f"Los pares iguales no se exigen en la costa (solo informan). La forma A, que los exigía, deja {fa['n_fichas_finales']} fichas de {fa['n_fichas_ranking']} con forma.")
    if n_t3 is not None:
        res["M3"] = f"El cierre 500/500 no puntúa en ningún método. try-3 sin cierre deja {n_t3} candidatos con q ≤ 0,10."
    tema = {"M5": "La función la da el orden, no los bloques", "M6": "El orden mayor es más determinante", "M10": "Sin nudos = 0",
            "M13": "Color local, orden estándar", "M8": "Los pares 400+400 son de plan serrano", "M3": "500 = 500 viene de un plan estatal"}
    filas = []
    for k in ("M5", "M6", "M10", "M13", "M8", "M3"):
        if k in men and k in res:
            filas.append({"id": k, "tema": tema[k], "respuesta": men[k]["respuesta"], "como": men[k]["cambia"], "resultado": res[k]})
    return {"filas": filas, "fuente": "docs/fuentes/mentoria.md (tabla de respuestas) y las salidas de try-3, try-5-m, try-11 y try-12"} if filas else None


def pct(x):
    return "—" if x is None else f"{x * 100:.1f}".replace(".", ",") + " %"


def fmt_miles(x):
    return "—" if x is None else f"{x:,.0f}".replace(",", ".")


def fmt_p(p):
    return pfmt(p)


def construir_linea_m(comp, ctrl):
    """try-4-m / try-5-m: las 4 formas A–D y por qué D (try-5-m/out/comparacion_formas.csv)."""
    if comp is None:
        return None
    como = {}
    p = ROOT / "try-4-m" / "README.md"
    if p.exists():  # tabla «Por qué la línea try-4-m / try-5-m»: forma -> cómo decide
        txt = p.read_text(encoding="utf-8")
        sec = txt.split("## Por qué la línea try-4-m / try-5-m", 1)[-1]
        for linea in sec.splitlines():
            m = re.match(r"^\|\s*\**([ABCD])\s*·\s*([^|]*?)\**\s*\|\s*([^|]*?)\s*\|", linea)
            if m:
                como[m.group(1)] = {"nombre": re.sub(r"\*\*", "", m.group(2)).strip(), "decide": m.group(3).strip()}
    q1001 = None
    if ctrl is not None and "q_D_calibrado" in ctrl.columns:
        r = ctrl[(ctrl["quipu_id"] == "QU1001")]
        if "politica" in ctrl.columns and (r["politica"] == "null").any():
            r = r[r["politica"] == "null"]
        q1001 = None if r.empty else num(r.iloc[0]["q_D_calibrado"], 3)
    formas = []
    for _, r in comp.iterrows():
        k = r["forma"]
        formas.append({"forma": k, "nombre": como.get(k, {}).get("nombre"), "decide": como.get(k, {}).get("decide"), "criterio": r["criterio_final"],
                       "n_fichas_ranking": int(r["n_fichas_ranking"]), "n_fichas_finales": int(r["n_fichas_finales"]),
                       "n_fichas_finales_cero": int(r["n_fichas_finales_cero"]), "qu1001_pasa": bool(r["QU1001_pasa"]), "cifra_de_azar": r["cifra_de_azar"]})
    return {"formas": formas, "elegida": "D", "q_qu1001": q1001, "fuente": "try-5-m/out/comparacion_formas.csv y try-4-m/README.md (sección «Por qué la línea try-4-m / try-5-m»)"}


def construir_zonas():
    """Zonas de 6 unidades con p_tam <= 0,05 que reporta try-11 (try-11/out/zonas_orden.csv, regla R2):
    "QUxxxx|record_index" -> [{inicio, fin, p_tam, variante}]. Columnas usadas: quipu_id, record_index,
    zona ("9–14"), p_tam y variantes. Si no existen, se omite."""
    df = leer_csv("try-11/out/zonas_orden.csv")
    if df is None or not {"quipu_id", "zona", "p_tam"} <= set(df.columns):
        print("  [omitido] try-11/out/zonas_orden.csv sin columnas zona/p_tam", file=sys.stderr)
        return None
    if "regla" in df.columns and (df["regla"].astype(str) == "R2").any():
        df = df[df["regla"].astype(str) == "R2"]
    df = df[pd.to_numeric(df["p_tam"], errors="coerce") <= 0.05]
    zonas = {}
    for _, r in df.iterrows():
        m = re.match(r"\s*(\d+)\s*[–-]\s*(\d+)", str(r["zona"]))
        if not m:
            continue
        ri = int(r["record_index"]) if "record_index" in df.columns and pd.notna(r["record_index"]) else 1
        lista = zonas.setdefault(f"{r['quipu_id']}|{ri}", [])
        if any(z["inicio"] == int(m.group(1)) and z["fin"] == int(m.group(2)) for z in lista):
            continue  # la misma zona hallada por varias filas
        lista.append({
            "inicio": int(m.group(1)), "fin": int(m.group(2)), "p_tam": num(r["p_tam"]),
            "variante": None if "variantes" not in df.columns or pd.isna(r["variantes"]) else str(r["variantes"])})
    return zonas or None


# ---------------------------------------------------------------------------
def main():
    print("Leyendo salidas versionadas…")
    consenso = leer_csv("docs/consenso_metodos.csv")
    t3 = leer_csv("try-3/out/ranking.csv")
    hits_s = leer_csv("try-9/out/bloques/hits_suma.csv")
    hits_d = leer_csv("try-9/out/bloques/hits_dup.csv")
    hits_p = leer_csv("try-9/out/bloques/hits_prop.csv")
    t9_json = leer_json("try-9/out/bloques/resumen.json")
    tot_json = leer_json("try-9/out/totales/resumen_totales.json")
    g_form = leer_csv("try-10/out/formato/global.csv")
    pot = leer_csv("try-10/out/formato/potencia.csv")
    b_form = leer_csv("try-10/out/formato/bloques_formato.csv")
    f40 = leer_csv("try-10/out/formato/ranking_hasta_40.csv")
    sumas = leer_csv("try-10/out/posicion/sumas_internas.csv")
    sumas_g = leer_csv("try-10/out/posicion/sumas_internas_global.csv")
    locke = leer_csv("try-10/out/posicion/locke.csv")
    locke_g = leer_csv("try-10/out/posicion/locke_global.csv")
    prop = leer_csv("try-10/out/posicion/proporcional.csv")
    prop_g = leer_csv("try-10/out/posicion/proporcional_global.csv")
    t5 = leer_csv("try-5/out/resumen.csv")
    # try-11 y try-12 (opcionales), top 5 final y línea -m
    cero = leer_csv("try-11/out/cero_resumen.csv")
    omm = leer_csv("try-11/out/orden_mayor_menor.csv")
    ogl = leer_csv("try-11/out/orden_global.csv")
    k_val = leer_csv("try-12/out/validacion_resumen.csv")
    k_glob = leer_csv("try-12/out/global.csv")
    k_aud = leer_csv("try-12/out/auditoria.csv")
    top5 = leer_csv("docs/top5_final.csv")
    f_comp = leer_csv("try-5-m/out/comparacion_formas.csv")
    f_ctrl = leer_csv("try-5-m/out/controles.csv")

    metodos, filas, n3 = construir_candidatos(consenso)
    ids = {f["id"] for f in filas} | set(CONTROLES_IDS) | (set(top5["quipu_id"].head(5)) if top5 is not None else set())
    ev = evidencia_por_quipu(ids, consenso, t3, hits_s, hits_d, hits_p, f40, sumas, locke, prop, b_form)
    potencia = construir_potencia(pot)

    n_2mas = int((consenso["apoyos"] >= 2).sum()) if consenso is not None else None
    azar = azar_consenso(consenso) if consenso is not None else {}
    n_t3 = int((t3["q_bh"] <= 0.10).sum()) if t3 is not None else None

    datos = {
        "generado": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "nota": "Solo resultados derivados del equipo (ids, p-valores y descripciones). Ningún dato del corpus Open Quipu.",
        "cifras_clave": construir_cifras(consenso, n3, potencia, g_form, locke_g, sumas_g, hits_s),
        "controles": construir_controles(hits_s, sumas, prop, b_form, t9_json),
        "potencia": potencia,
        "escalera": construir_escalera(t9_json, tot_json, g_form, pot, locke_g, sumas_g, prop_g, t5),
        "consenso": {
            "n_quipus": None if consenso is None else int(len(consenso)),
            "n_3_apoyos": n3,
            "n_2_o_mas": n_2mas,
            "azar_3_apoyos": azar.get("azar_3_apoyos"),
            "azar_2_o_mas": azar.get("azar_2_o_mas"),
            "p_3_apoyos": azar.get("p_3_apoyos"),
            "p_2_o_mas": azar.get("p_2_o_mas"),
            "azar_fuente": azar.get("fuente"),
            "nota": "Orientativo: los métodos no son independientes (todos leen la misma estructura).",
        },
        "try3": {"candidatos_q10": n_t3, "p_global": CIFRAS_MANUALES["try3_p_global"][0]},
        "metodos": metodos,
        "candidatos": filas,
        "evidencia": {k: v for k, v in ev.items() if v},
        "huanuco": {
            "unidad1pct": CIFRAS_MANUALES["unidad1pct_qu1001"][0],
            "puruchuco_discrepancias": CIFRAS_MANUALES["puruchuco_discrepancias"][0],
        },
        "cifras_manuales": {k: {"valor": v[0], "fuente": v[1]} for k, v in CIFRAS_MANUALES.items()},
    }

    kfg = construir_kfg(k_val, k_glob, k_aud)
    if kfg:
        datos["kfg"] = kfg
    cero_d = construir_cero(cero)
    if cero_d:
        datos["cero"] = cero_d
    omm_d = construir_orden_mm(omm)
    if omm_d:
        datos["orden_mayor_menor"] = omm_d
    ocat_d = construir_orden_cat(ogl)
    if ocat_d:
        datos["orden_categorias"] = ocat_d
    linea_m = construir_linea_m(f_comp, f_ctrl)
    if linea_m:
        datos["linea_m"] = linea_m
    t5d = construir_top5(top5, metodos)
    if t5d:
        datos["top5"] = t5d
        for f5 in t5d["filas"]:  # el explorador muestra el puesto del top 5 junto a la evidencia de la ficha
            ev.setdefault(f5["id"], []).insert(0, {
                "fuente": "docs/top5_final.csv · regla de docs/hallazgos.md §9",
                "texto": f"Top 5 final, puesto {f5['puesto']}: señal en {f5['familias']} familias de evidencia independientes"
                         + (f"; advertencia: {f5['advertencias']}" if f5["advertencias"] else "") + ".",
                "tipo": "positivo"})
        datos["evidencia"] = {k: v for k, v in ev.items() if v}
    mentor = construir_mentor(kfg, cero_d, omm_d, ocat_d, (linea_m or {}).get("formas"), n_t3)
    if mentor:
        datos["mentor"] = mentor
    zonas = construir_zonas()
    if zonas:
        datos["zonas"] = zonas
    try:  # cifra clave: control externo
        if kfg:
            r2 = next(r for r in kfg["reglas"] if r["regla"] == "R2")
            datos["cifras_clave"].append({"valor": f"r = {d1(r2['spearman'])}", "texto": f"entre nuestras sumas y las del Khipu Field Guide en {r2['n_fichas']} fichas (Spearman, control externo)",
                                          "fuente": "try-12/out/validacion_resumen.csv"})
    except StopIteration:
        pass

    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(json.dumps(limpio(datos), ensure_ascii=False, indent=1, allow_nan=False), encoding="utf-8")
    print(f"Escrito {SALIDA.relative_to(ROOT)} ({SALIDA.stat().st_size / 1024:.1f} KB): "
          f"{len(filas)} candidatos, {len(datos['controles'])} controles, {len(datos['evidencia'])} fichas con evidencia"
          f"{', try-11' if cero_d or omm_d else ''}{', try-12' if kfg else ''}{', top 5' if t5d else ''}.")


if __name__ == "__main__":
    main()
