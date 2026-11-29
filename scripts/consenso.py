"""Consenso entre los diez intentos: qué quipus salen como candidatos fuertes en varios métodos.

Lee las salidas ya generadas de try-1 … try-10 (no recalcula nada) y escribe
docs/consenso_metodos.csv. Cada intento aporta un "apoyo" según su propio corte:

  t1  try-1 reglas del motivo      q_bh ≤ 0,10, los 10 de mayor score
  t2  try-2 rasgos + distancia     q_bh ≤ 0,05 en permutaciones_top.csv (versión completa)
  t3  try-3 árbol de sumas         q_bh ≤ 0,10 (4999 permutaciones por ficha, sin la regla del cierre)
  t4  try-4 TDA                    q_bh ≤ 0,05
  t5  try-5 grupos → color → valor nivel ≥ 3
  t6  try-6 firma 2 + 4            seleccionado (2 + 4 exactamente una vez)
  t7  try-7 contabilidad D1–D7     los 10 de mayor G_N3
  t8  try-8 QuipuBLAST             los 10 de menor E entre las evaluables
  t9b try-9 bloques paralelos      algún hit (suma, duplicado o reparto) con p_hit ≤ 0,05
  t9u try-9 unidad del 1 %         elegible y p_U ≤ 0,10
  t10f try-10 formato + composición candidato fuerte (preregistrado) y robusto a N1g
  t10p try-10 posición y sumas      B1 q ≤ 0,10, B2 (Locke) igualdad con p_ficha ≤ 0,05
                                    o B3 (suma interna) no débil con p_ficha ≤ 0,05

Línea base: si cada método eligiera al azar el mismo número de fichas (587), ¿cuántos
quipus tendrían 2 o 3 apoyos? Es solo orientativa: los métodos no son independientes
(todos leen la misma estructura). Se reporta también el recuento contando una sola vez
cada par de duplicados de try-9 (p_hit ≤ 0,05), como recomienda Urton (2025).

Uso, desde la raíz del repo:  python scripts/consenso.py
"""
import collections
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
N_FICHAS, R_AZAR, SEMILLA = 587, 20000, 2026


def leer(ruta):
    return pd.read_csv(ROOT / ruta)


def main():
    S = collections.defaultdict(dict)

    def add(m, ids, notas):
        for q, n in zip(ids, notas):
            S[q][m] = n

    r = leer("try-1/results/ranking.csv")
    x = r[r.q_bh <= 0.10].sort_values("score", ascending=False).head(10)
    add("t1", x.quipu_id, [f"score {s:.2f}" for s in x.score])
    r = leer("try-2/out/completa/permutaciones_top.csv")
    x = r[r.q_bh <= 0.05]
    add("t2", x.quipu_id, [f"q {q:.3f}" for q in x.q_bh])
    r = leer("try-3/out/ranking.csv")
    x = r[r.q_bh <= 0.10]
    add("t3", x.quipu_id, [f"q {q:.3f}" for q in x.q_bh])
    r = leer("try-4/out/ranking.csv")
    x = r[r.q_bh <= 0.05]
    add("t4", x.quipu_id, [f"q {q:.3f}" for q in x.q_bh])
    r = leer("try-5/out/hallazgos.csv")
    x = r[r.nivel >= 3]
    add("t5", x.quipu_id, [f"N{n}" for n in x.nivel])
    r = leer("try-6/out/hallazgos.csv")
    x = r[r.seleccionado.astype(str).str.lower().isin(["true", "1", "sí", "si"])]
    add("t6", x.quipu_id, ["2+4"] * len(x))
    r = leer("try-7/out/perfiles.csv")
    g = "G_N3" if "G_N3" in r.columns else "G"
    x = r.sort_values(g, ascending=False).head(10)
    add("t7", x.quipu_id, [f"{g} {v:.2f}" for v in x[g]])
    r = leer("try-8/out/hits.csv")
    x = r[r.evaluable == True].sort_values("E").head(10)  # noqa: E712
    add("t8", x.quipu_id, [f"E {e:.2g}" for e in x.E])
    for f in ["hits_suma", "hits_dup", "hits_prop"]:
        h = leer(f"try-9/out/bloques/{f}.csv")
        h = h[h.p_hit <= 0.05]
        for q in set(h.quipu_id) | set(h.quipu_id_objetivo):
            S[q]["t9b"] = (S[q].get("t9b", "") + " " + f.replace("hits_", "")).strip()
    r = leer("try-9/out/totales/perfiles.csv")
    x = r[(r.elegible_ranking == True) & (r.p_U <= 0.10)]  # noqa: E712
    add("t9u", x.quipu_id, [f"pU {p:.3f}" for p in x.p_U])

    r10 = leer("try-10/out/formato/perfiles.csv")
    x = r10[(r10.candidato_fuerte == True) & (r10.robusto_N1g == True)]  # noqa: E712
    add("t10f", x.quipu_id, [f"score {v:.2f}" for v in x.score])
    b1 = leer("try-10/out/posicion/proporcional.csv")
    for q in b1[b1.q <= 0.10].quipu_id:
        S[q]["t10p"] = (S[q].get("t10p", "") + " 1:2").strip()
    b2 = leer("try-10/out/posicion/locke.csv")
    for q in set(b2[(b2.coincidencia.astype(str).str.contains("exacta")) & (b2.p_ficha <= 0.05)].quipu_id):
        S[q]["t10p"] = (S[q].get("t10p", "") + " Locke").strip()
    b3 = leer("try-10/out/posicion/sumas_internas.csv")
    for q in set(b3[(b3.debil == False) & (b3.p_ficha <= 0.05)].quipu_id):  # noqa: E712
        S[q]["t10p"] = (S[q].get("t10p", "") + " suma").strip()

    meta = r.set_index("quipu_id")[["provenance", "museum"]]
    metodos = ["t1", "t2", "t3", "t4", "t5", "t6", "t7", "t8", "t9b", "t9u", "t10f", "t10p"]
    filas = []
    for q, d in S.items():
        fila = {"quipu_id": q, "apoyos": len(d),
                "provenance": meta.provenance.get(q, ""), "museum": meta.museum.get(q, "")}
        fila.update({m: d.get(m, "") for m in metodos})
        filas.append(fila)
    df = pd.DataFrame(filas).sort_values(["apoyos", "quipu_id"], ascending=[False, True])
    out = ROOT / "docs/consenso_metodos.csv"
    df.to_csv(out, index=False)

    tam = [sum(m in d for d in S.values()) for m in metodos]
    rng = np.random.default_rng(SEMILLA)
    c2, c3 = np.zeros(R_AZAR), np.zeros(R_AZAR)
    for i in range(R_AZAR):
        cnt = np.zeros(N_FICHAS, int)
        for k in tam:
            cnt[rng.choice(N_FICHAS, k, replace=False)] += 1
        c2[i], c3[i] = (cnt >= 2).sum(), (cnt >= 3).sum()
    o2, o3 = int((df.apoyos >= 2).sum()), int((df.apoyos >= 3).sum())
    print(df[df.apoyos >= 2].to_string(index=False))
    print(f"\nTamaño de cada selección: {dict(zip(metodos, tam))}")
    print(f"Con ≥ 2 apoyos: {o2} (azar: media {c2.mean():.1f}, P(≥ {o2}) = {(c2 >= o2).mean():.4f})")
    print(f"Con ≥ 3 apoyos: {o3} (azar: media {c3.mean():.2f}, P(≥ {o3}) = {(c3 >= o3).mean():.4f})")
    dup = leer("try-9/out/bloques/hits_dup.csv")
    dup = dup[dup.p_hit <= 0.05]
    ap = df.set_index("quipu_id").apoyos
    for k in (2, 3):
        ids = set(ap[ap >= k].index)
        rep = sum(1 for a, b in zip(dup.quipu_id, dup.quipu_id_objetivo) if a in ids and b in ids)
        print(f"Con ≥ {k} apoyos, contando una vez cada par duplicado: {len(ids) - rep}")
    print(f"{R_AZAR} sorteos, semilla {SEMILLA}. Escrito: {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
