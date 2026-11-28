"""
Pipeline: puntúa el corpus contra la firma de QU1001, valida con permutaciones
y elige los 5 quipus que mejor representan el modelo (Pregunta 2, con 1 y 3 como secundarias).

Uso (desde try-1/):  python run.py [--perms 199] [--seed 2026]
Salidas en try-1/results/.
"""
import argparse
import csv
import json
import random
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import firma as F

OUT = Path(__file__).resolve().parent / "results"
ALFA = 0.05
MIN_COBERTURA = 0.5   # al menos la mitad de las cuerdas con valor para entrar al top 5


def permutar(ficha, rng):
    """Mezcla las cuerdas dentro de la ficha manteniendo juntos valor+color;
    los grupos (tamaños y posiciones) quedan fijos."""
    pares = list(zip(ficha.valores, ficha.colores))
    rng.shuffle(pares)
    return [p[0] for p in pares], [p[1] for p in pares]


def bh(ps):
    """Benjamini-Hochberg: q-valores."""
    idx = sorted(range(len(ps)), key=lambda i: ps[i])
    q, prev = [0.0] * len(ps), 1.0
    for rank, i in reversed(list(enumerate(idx, 1))):
        prev = min(prev, ps[i] * len(ps) / rank)
        q[i] = prev
    return q


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--perms", type=int, default=199)
    ap.add_argument("--seed", type=int, default=2026)
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    rng = random.Random(a.seed)

    ref = F.cargar_huanuco()
    ref_r = F.rasgos(ref.valores, ref.colores, F.tramos_grupo(ref.grupos))
    ref_score = F.puntuar(ref.valores, ref.colores, ref.grupos, ref_r)
    fichas = F.cargar_corpus()

    filas, perm_scores_todos = [], []
    for n, fi in enumerate(fichas):
        r = F.puntuar(fi.valores, fi.colores, fi.grupos, ref_r)
        r.update(quipu_id=fi.quipu_id, record_index=fi.record_index, okr_id=fi.okr_id)
        if r["score"] is not None:
            ps = []
            for _ in range(a.perms):
                v, c = permutar(fi, rng)
                s = F.puntuar(v, c, fi.grupos, ref_r)["score"]
                ps.append(s if s is not None else 0.0)
            r["p_perm"] = (1 + sum(s >= r["score"] for s in ps)) / (1 + a.perms)
            r["perm_media"] = sum(ps) / len(ps)
            perm_scores_todos.append(ps)
            # espaciado (solo evidencia, no puntúa: en QU1001 es ilustrativo)
            d = r["detalle"]
            g_finA = fi.grupos[d["A"][1] - 1]
            g_finB = fi.grupos[d["B"][1] - 1]
            r["esp_tras_A"] = fi.espaciado.get(g_finA)
            r["esp_tras_B"] = fi.espaciado.get(g_finB)
            vals = [x for x in fi.espaciado.values() if x is not None]
            r["esp_mediana"] = sorted(vals)[len(vals) // 2] if vals else None
        filas.append(r)
        if n % 100 == 0:
            print(f"  {n}/{len(fichas)}")

    ev = [r for r in filas if r["score"] is not None]
    for r, q in zip(ev, bh([r["p_perm"] for r in ev])):
        r["q_bh"] = q
    ev.sort(key=lambda r: -r["score"])

    # --- top 5: un registro por quipu, significativo y con cobertura suficiente
    elegibles, vistos = [], set()
    for r in ev:
        if r["quipu_id"] in vistos:
            continue
        if r["p_perm"] <= ALFA and r["cobertura_valor"] >= MIN_COBERTURA:
            elegibles.append(r)
            vistos.add(r["quipu_id"])
    top = elegibles[:6]   # 6 para poder comparar el 5.º con el 6.º

    # --- validación global (Pregunta 3): ¿cuántas fichas superan un umbral, real vs mezclado?
    umbral = sorted(r["score"] for r in ev)[int(0.9 * len(ev))]   # percentil 90 real
    real_sobre = sum(r["score"] >= umbral for r in ev)
    perm_sobre = [sum(ps[k] >= umbral for ps in perm_scores_todos) for k in range(a.perms)]
    p_global = (1 + sum(x >= real_sobre for x in perm_sobre)) / (1 + a.perms)
    n_sig = sum(r["p_perm"] <= ALFA for r in ev)
    n_sig_q = sum(r["q_bh"] <= 0.10 for r in ev)

    # --- CSV
    cols = ["quipu_id", "record_index", "okr_id", "n_cuerdas", "cobertura_valor", "score", "motivo",
            "secundario", "p_perm", "q_bh", "perm_media", "s_pares", "s_trios", "s_jaspeado", "s_grupos",
            "esp_tras_A", "esp_tras_B", "esp_mediana", "no_evaluable", "detalle"]
    with open(OUT / "ranking.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, cols, extrasaction="ignore")
        w.writeheader()
        for r in ev + [r for r in filas if r["score"] is None]:
            w.writerow({k: (json.dumps(r[k]) if k == "detalle" and r.get(k) else r.get(k)) for k in cols})

    resumen = {
        "semilla": a.seed, "permutaciones_por_ficha": a.perms,
        "fichas_total": len(fichas), "fichas_evaluables": len(ev),
        "fichas_no_evaluables": len(fichas) - len(ev),
        "no_evaluables_por_motivo": {},
        "referencia_QU1001_score": ref_score["score"],
        "significativas_p<=0.05": n_sig, "significativas_q_bh<=0.10": n_sig_q,
        "umbral_p90": umbral, "fichas_sobre_umbral_real": real_sobre,
        "fichas_sobre_umbral_perm_media": sum(perm_sobre) / len(perm_sobre),
        "p_global": p_global,
        "top5": [f'{r["quipu_id"]}/{r["okr_id"]}' for r in top[:5]],
    }
    for r in filas:
        if r["score"] is None:
            k = r["no_evaluable"]
            resumen["no_evaluables_por_motivo"][k] = resumen["no_evaluables_por_motivo"].get(k, 0) + 1
    (OUT / "resumen.json").write_text(json.dumps(resumen, indent=2, ensure_ascii=False), encoding="utf-8")

    reporte(top, ev, resumen, ref_score, fichas)
    graficos(top, ev, perm_scores_todos, perm_sobre, real_sobre, fichas, ref, ref_score)
    print(json.dumps(resumen, indent=2, ensure_ascii=False))


def f2(x):
    return "—" if x is None else (f"{x:.2f}" if isinstance(x, float) else str(x))


def reporte(top, ev, res, ref_score, fichas):
    idx = {(f.quipu_id, f.record_index): f for f in fichas}
    L = ["# Resultados try-1: los 5 quipus más compatibles con el modelo de Huánuco\n",
         f"- Fichas del corpus: {res['fichas_total']} · evaluables: {res['fichas_evaluables']} · "
         f"no evaluables: {res['fichas_no_evaluables']} ({res['no_evaluables_por_motivo']})",
         f"- Control: QU1001 contra su propia firma = **{ref_score['score']:.3f}**",
         f"- Permutaciones por ficha: {res['permutaciones_por_ficha']} (semilla {res['semilla']})",
         f"- Fichas con p ≤ 0,05: {res['significativas_p<=0.05']} · con q(BH) ≤ 0,10: {res['significativas_q_bh<=0.10']}",
         f"- Test global: fichas con score ≥ {res['umbral_p90']:.3f} → real {res['fichas_sobre_umbral_real']}, "
         f"mezclado {res['fichas_sobre_umbral_perm_media']:.1f} en promedio, p = {res['p_global']:.3f}\n",
         "| # | Quipu | Ficha | Score | Motivo | Rasgos | p | q | Cobertura | A (cuerdas: suma) | B | c1 / c2 |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(top, 1):
        d = r["detalle"]
        L.append(f"| {i} | {r['quipu_id']} | {r['okr_id']} | {r['score']:.3f} | {r['motivo']:.3f} | "
                 f"{f2(r['secundario'])} | {r['p_perm']:.3f} | {r['q_bh']:.2f} | {r['cobertura_valor']:.0%} | "
                 f"{d['A'][0]}–{d['A'][1]}: {d['A'][2]} | {d['B'][0]}–{d['B'][1]}: {d['B'][2]} | "
                 f"{d['c1'][1]} / {d['c2'][1]} (cuerdas {d['c1'][0]}, {d['c2'][0]}) |")
    L.append("\n## Evidencia por candidato\n")
    for i, r in enumerate(top, 1):
        d, fi = r["detalle"], idx[(r["quipu_id"], r["record_index"])]
        a0, b1 = d["A"][0] - 1, d["c2"][0]
        tramo = [f"{k+1}:{fi.valores[k] if fi.valores[k] is not None else '∅'}/{fi.colores[k] or '∅'}"
                 for k in range(a0, b1)]
        falt = sum(v is None for v in fi.valores)
        L += [f"### {i}. {r['quipu_id']} ({r['okr_id']}){' — 6.º, fuera del top 5' if i == 6 else ''}",
              f"- Estructura: A = cuerdas {d['A'][0]}–{d['A'][1]} (suma {d['A'][2]}), "
              f"B = {d['B'][0]}–{d['B'][1]} (suma {d['B'][2]}), cierre {d['c1'][1]} / {d['c2'][1]}. "
              f"Bloques A+c1 = {d['A'][2]+d['c1'][1]} vs B+c2 = {d['B'][2]+d['c2'][1]}.",
              f"- Componentes: cierre {d['cierre']:.2f} · dominio {d['dominio']:.2f} · proporción {d['proporcion']:.2f} · "
              f"balance {d['balance']:.2f} · sub-bloque {d['subbloque']:.2f} · relevancia {d['relevancia']:.2f}",
              f"- Rasgos vs QU1001: pares {f2(r['s_pares'])} · tríos de color {f2(r['s_trios'])} · "
              f"jaspeado gemelo {f2(r['s_jaspeado'])} · homogeneidad de grupos {f2(r['s_grupos'])}",
              f"- Espaciado (no puntúa): tras A {f2(r['esp_tras_A'])} cm, tras B {f2(r['esp_tras_B'])} cm, "
              f"mediana de la ficha {f2(r['esp_mediana'])} cm",
              f"- Permutación: score real {r['score']:.3f} vs mezcla {r['perm_media']:.3f} en promedio (p = {r['p_perm']:.3f})",
              f"- Faltantes: {falt} de {len(fi.valores)} cuerdas sin valor (no se imputaron)",
              f"- Tramo (orden:valor/color): `{' '.join(tramo[:60])}{' …' if len(tramo) > 60 else ''}`\n"]
    if len(top) == 6:
        a5, a6 = top[4], top[5]
        comp = {k: (a5["detalle"][k], a6["detalle"][k]) for k in ("cierre", "dominio", "proporcion", "balance", "subbloque", "relevancia")}
        dif = max(comp, key=lambda k: comp[k][0] - comp[k][1])
        L.append(f"## 5.º vs 6.º\n{a5['quipu_id']} supera a {a6['quipu_id']} por {a5['score']-a6['score']:.3f}; "
                 f"el componente que más los separa es **{dif}** ({comp[dif][0]:.2f} vs {comp[dif][1]:.2f}).\n")
    L.append("## Top 15 del ranking crudo (sin filtro de significancia)\n")
    L.append("| Quipu | Ficha | Score | p | Cobertura |\n|---|---|---|---|---|")
    for r in ev[:15]:
        L.append(f"| {r['quipu_id']} | {r['okr_id']} | {r['score']:.3f} | {r['p_perm']:.3f} | {r['cobertura_valor']:.0%} |")
    (OUT / "reporte.md").write_text("\n".join(L), encoding="utf-8")


def dibujar(ax, fi, det, titulo):
    vals = fi.valores
    xs = range(1, len(vals) + 1)
    colores = []
    for k in range(len(vals)):
        o = k + 1
        if det and det["A"][0] <= o <= det["A"][1]:
            colores.append("#c0392b")
        elif det and det["B"][0] <= o <= det["B"][1]:
            colores.append("#2471a3")
        elif det and o in (det["c1"][0], det["c2"][0]):
            colores.append("#d4ac0d")
        else:
            colores.append("#aab7b8")
    ax.bar(xs, [v if v is not None else 0 for v in vals], color=colores, width=0.85)
    for k, v in enumerate(vals):
        if v is None:
            ax.plot(k + 1, 0, marker="x", color="k", ms=4)
    # límites de grupo
    for a, b in F.tramos_grupo(fi.grupos)[1:]:
        ax.axvline(a + 0.5, color="#555", lw=0.4, ls=":")
    ax.set_title(titulo, fontsize=9)
    ax.tick_params(labelsize=7)


def graficos(top, ev, perm_all, perm_sobre, real_sobre, fichas, ref, ref_score):
    idx = {(f.quipu_id, f.record_index): f for f in fichas}
    # 1) distribución de scores real vs mezclado
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    allp = [s for ps in perm_all for s in ps]
    ax[0].hist(allp, bins=40, density=True, alpha=0.5, label="mezclado (permutaciones)", color="#7f8c8d")
    ax[0].hist([r["score"] for r in ev], bins=40, density=True, alpha=0.6, label="orden real", color="#c0392b")
    ax[0].set_xlabel("score de compatibilidad con QU1001")
    ax[0].legend()
    ax[0].set_title("Distribución de scores")
    ax[1].hist(perm_sobre, bins=20, color="#7f8c8d", label="mezclas")
    ax[1].axvline(real_sobre, color="#c0392b", lw=2, label=f"real = {real_sobre}")
    ax[1].set_xlabel("n.º de fichas sobre el percentil 90")
    ax[1].legend()
    ax[1].set_title("Test global de permutación")
    fig.tight_layout()
    fig.savefig(OUT / "validacion.png", dpi=130)
    plt.close(fig)
    # 2) referencia + top 6
    fig, axs = plt.subplots(len(top) + 1, 1, figsize=(11, 2.1 * (len(top) + 1)))
    dibujar(axs[0], ref, ref_score["detalle"], f"REFERENCIA QU1001 · score {ref_score['score']:.3f}")
    for ax, (i, r) in zip(axs[1:], enumerate(top, 1)):
        fi = idx[(r["quipu_id"], r["record_index"])]
        dibujar(ax, fi, r["detalle"],
                f"{i}. {r['quipu_id']} ({r['okr_id']}) · score {r['score']:.3f} · p {r['p_perm']:.3f}"
                + (" · 6.º" if i == 6 else ""))
    axs[-1].set_xlabel("orden de cuerda (rojo = bloque A, azul = bloque B, amarillo = cierre c1/c2, x = sin valor)")
    fig.tight_layout()
    fig.savefig(OUT / "top5.png", dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    main()
