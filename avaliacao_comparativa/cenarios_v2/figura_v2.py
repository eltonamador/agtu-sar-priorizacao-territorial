#!/usr/bin/env python3
"""Figura: proporção de posições alcançadas × fração da área examinada (G1 e G2)."""
import csv
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import cenarios_v2 as c

SERIES = [  # (rótulo, cor, estilo)
    ("Modelo (BASE)", "#2a78d6", "-"),
    ("Distância ao ponto inicial", "#eb6834", "--"),
    ("Koester por perfil", "#1baf7a", "-."),
    ("Sem preferência", "#8a8a85", ":"),
]


def curvas(linhas, gerador):
    d = [x for x in linhas if x["gerador"] == gerador and x["setor"] != "FORA"]
    ks = np.arange(0, 25)
    pm = np.array([int(x["posto_M"]) for x in d])
    f1 = [(int(x["R1_min"]), int(x["R1_max"])) for x in d]
    f4 = [(int(x["R4_min"]), int(x["R4_max"])) for x in d]
    M = [100 * np.mean(pm <= k) for k in ks]
    R1 = [100 * np.mean([c.p_ate_k(f, k) for f in f1]) if k else 0 for k in ks]
    R4 = [100 * np.mean([c.p_ate_k(f, k) for f in f4]) if k else 0 for k in ks]
    R2 = [100 * k / 24 for k in ks]
    return 100 * ks / 24, [M, R1, R4, R2], len(d)


def main(arquivo="resultados/sorteios.csv", saida="resultados/figura_curvas_v2.png"):
    linhas = list(csv.DictReader(open(arquivo, encoding="utf-8")))
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.5), sharey=True)
    titulos = {"G1": "a) Posição sorteada pela distância do perfil (G1)",
               "G2": "b) Posição sorteada por feição e distância (G2)"}
    for ax, g in zip(axes, ("G1", "G2")):
        x, ys, n = curvas(linhas, g)
        for (rot, cor, est), y in zip(SERIES, ys):
            ax.plot(x, y, color=cor, linestyle=est, linewidth=2 if rot.startswith("Modelo") else 1.6)
        ax.set_title(titulos[g], fontsize=9, loc="left")
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 100)
        ax.set_xticks([0, 25, 50, 75, 100])
        ax.set_xlabel("Área do domínio examinada (%)")
        ax.grid(color="#e6e6e3", linewidth=0.6)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.text(98, 3, f"n = {n:,} sorteios no domínio".replace(",", "."), ha="right",
                fontsize=7.5, color="#55554f")
    axes[0].set_ylabel("Posições alcançadas (%)")
    handles = [plt.Line2D([0], [0], color=cor, linestyle=est, linewidth=2) for _, cor, est in SERIES]
    fig.legend(handles, [s[0] for s in SERIES], loc="lower center", ncol=4, frameon=False,
               fontsize=8, bbox_to_anchor=(0.5, -0.01))
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(saida, dpi=220)
    print(saida)


if __name__ == "__main__":
    main(*sys.argv[1:])
