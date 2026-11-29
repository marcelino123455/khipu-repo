"""Top 5 final con la regla preregistrada de docs/hallazgos.md §9 (escrita a las 03:55 del 29-nov,
antes de ver try-11 y try-12). No recalcula nada: lee las salidas versionadas.

Uso, desde la raíz del repo:  python scripts/top5.py   → docs/top5_final.csv

1. Universo: ≥ 2 apoyos en docs/consenso_metodos.csv, q ≤ 0,10 en try-11 (R2, hueco medido) y las
   10 primeras de try-12 (R2, por p frente al nulo de orden mayor).
2. Fuera: los controles positivos publicados y QU1001.
3. Auditoría: cada familia de duplicados cuenta una vez (se unen sus evidencias en el miembro de
   menor quipu_id); con más de la mitad de las cuerdas rotas solo cuenta la evidencia estructural
   (try-6, try-1-m y la forma de grupos de try-11), no la de valores.
4. Orden: n.º de familias de evidencia con señal (forma y orden · contabilidad · sumas del KFG);
   desempates: señal robusta a R3 o al nulo de orden mayor, menos NULL, más apoyos.
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CONTROLES = {"QU0131", "QU0287", "QU0297", "QU0288", "QU0292", "QU0290", "QU0291", "QU0067", "QU0048",
             "QU1001"}
FAMILIAS = [("QU0118", "QU0458"), ("QU0269", "QU0434")]
FORMA = ["t5", "t6", "t10f", "t5mD", "t11"]          # + try-1-m
CONTA = ["t3", "t7", "t9b", "t9u", "t10p", "t12"]
ESTRUCTURALES = {"t6", "t1m", "t11"}                 # no dependen de los valores (t11 = forma de grupos)


def leer(r):
    return pd.read_csv(ROOT / r, encoding="utf-8-sig")


def main():
    con = leer("docs/consenso_metodos.csv").fillna("")
    met = [c for c in con.columns if c.startswith("t")]
    ev = {q: {m for m in met if str(row[m]).strip()} for q, row in con.set_index("quipu_id").iterrows()}

    t1m = leer("try-1-m/out/hallazgos.csv")
    t1m = t1m[(~t1m.duplicado.astype(bool)) & (t1m.faltantes == 0) & (~t1m.tamaños_iguales.astype(bool))]
    for q in set(t1m.quipu_id):
        ev.setdefault(q, set()).add("t1m")

    r11 = leer("try-11/out/ranking.csv")
    r11 = r11[(r11.regla == "R2") & (r11.analisis_hueco == "principal")].set_index("quipu_id")
    f12 = leer("try-12/out/fichas.csv")
    f12r2 = f12[f12.regla == "R2"].set_index("quipu_id")
    f12r3 = f12[f12.regla == "R3"].set_index("quipu_id")
    top12 = f12r2.sort_values(["p_N_orden_mayor", "n_sumas"], ascending=[True, False]).head(10).index

    universo = set(con[con.apoyos >= 2].quipu_id) | set(r11[r11.q <= 0.10].index) | set(top12)
    universo -= CONTROLES

    # familias de duplicados: se unen en el miembro de menor id
    alias = {}
    for a, b in FAMILIAS:
        keep, drop = sorted((a, b))
        alias[drop] = keep
        if drop in universo or keep in universo:
            universo.discard(drop)
            universo.add(keep)
            ev[keep] = ev.get(keep, set()) | ev.get(drop, set())

    aud = leer("try-12/out/auditoria.csv").set_index("quipu_id")
    cruce = leer("try-12/out/kfg_cruce.csv")
    kcols = [c for c in ("kfg_pp", "kfg_indexed", "kfg_colored", "kfg_subsidiary", "kfg_top_cords", "kfg_group_group") if c in cruce.columns]
    filas = []
    for q in sorted(universo):
        e = ev.get(q, set())
        rot = r11.frac_rotas.get(q, np.nan)
        mas_mitad_rotas = bool(rot > 0.5) if not pd.isna(rot) else False
        if mas_mitad_rotas:
            e = {m for m in e if m in ESTRUCTURALES}
        forma = sorted(m for m in e if m in FORMA or m == "t1m")
        conta = sorted(m for m in e if m in CONTA)
        kfg_n = np.nan
        sub = cruce[cruce.quipu_id == q] if "quipu_id" in cruce.columns else pd.DataFrame()
        if len(sub) and kcols:
            kfg_n = float(pd.to_numeric(sub[kcols].iloc[0], errors="coerce").fillna(0).sum())
        kfg = (not mas_mitad_rotas) and (kfg_n > 0 if not pd.isna(kfg_n) else False)
        robusto = bool(r11.robusto_R3.get(q, False) and r11.q.get(q, 1) <= 0.10) or \
            bool(f12r3.p_N_orden_mayor.get(q, 1) <= 0.05)
        n_cu = f12r2.n_cuerdas.get(q, np.nan)
        frac_null = 1 - f12r2.n_conocidas.get(q, np.nan) / n_cu if n_cu else np.nan
        filas.append({
            "quipu_id": q, "familias": int(bool(forma)) + int(bool(conta)) + int(kfg),
            "forma_orden": " ".join(forma), "contabilidad": " ".join(conta), "kfg_sumas": kfg_n,
            "robusto_R3_u_orden_mayor": robusto, "frac_null_R2": round(frac_null, 3) if not pd.isna(frac_null) else np.nan,
            "frac_rotas": rot, "solo_estructura_por_roturas": mas_mitad_rotas,
            "apoyos_consenso": int(con.set_index("quipu_id").apoyos.get(q, 0)),
            "duplicado_de": ", ".join(d for d, k in alias.items() if k == q),
            "region": r11.region.get(q, ""), "provenance": r11.provenance.get(q, ""),
            "alias": r11.alias.get(q, ""),
            "advertencias": aud.advertencias.get(q, "") if q in aud.index else "",
        })
    df = pd.DataFrame(filas).sort_values(
        ["familias", "robusto_R3_u_orden_mayor", "frac_null_R2", "apoyos_consenso"],
        ascending=[False, False, True, False], na_position="last")
    df.insert(0, "puesto", range(1, len(df) + 1))
    out = ROOT / "docs/top5_final.csv"
    df.to_csv(out, index=False, encoding="utf-8-sig")
    pd.set_option("display.width", 220)
    print(df.head(12).drop(columns=["provenance", "advertencias"]).to_string(index=False))
    print(f"\nUniverso: {len(df)} quipus. Escrito: {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
