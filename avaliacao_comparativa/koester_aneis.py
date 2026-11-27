#!/usr/bin/env python3
"""Linha de base por perfil (Koester) sobre os 24 setores de igual área.

Modelo de anéis (Sava, Twardy, Koester e Sonwalkar, 2016): 25% da probabilidade
entre o IPP e o percentil 25, 25% entre p25 e p50, 25% entre p50 e p75 e 20%
entre p75 e p95, com densidade constante dentro de cada faixa.
Percentis em milhas (Koester, 2008), conforme transcritos no script IGT4SAR de
D. Ferguson (commit 5c7af4dd); a tabela de demência foi conferida contra a
página 164 publicada pela dbS Productions. Domínio tropical -> tabela temperada
(Koester, 2008, p. 91). Só leitura; não usa nenhum arquivo de outputs/.
"""
import json
import math

MI_KM = 1.609344

# categoria: (fonte_coluna, [p25, p50, p75, p95] em milhas)
TABELAS = {
    "Dementia/Urban": [0.2, 0.7, 2.0, 7.8],
    "Despondent/Urban": [0.06, 0.3, 0.9, 8.1],
    "Angler/Temperate-flat": [0.5, 1.0, 3.4, 6.1],
    "Gatherer/Temperate": [0.9, 2.0, 4.0, 8.0],
}
PROB = [0.25, 0.25, 0.25, 0.20]

CASOS = {
    # caso: raio do domínio (m), distância da posição ao centro (m), posto BASE
    "URBE-01": {"R": 2500.0, "d": 1518.618, "base": 18,
                 "categorias": ["Dementia/Urban", "Despondent/Urban", "Angler/Temperate-flat"]},
    "MATA-02": {"R": 6000.0, "d": 4112.59, "base": 22,
                 "categorias": ["Gatherer/Temperate"]},
    "MATA-03": {"R": 7000.0, "d": 6100.0, "base": 2,
                 "categorias": []},  # Worker: tabela não disponível nesta versão
}


def massa_anel(r0, r1, perc_km):
    """Probabilidade do anel [r0, r1] (km) no modelo de faixas."""
    bordas = [0.0] + perc_km
    m = 0.0
    for k in range(4):
        a, b = bordas[k], bordas[k + 1]
        lo, hi = max(a, r0), min(b, r1)
        if hi > lo:
            m += PROB[k] * (hi * hi - lo * lo) / (b * b - a * a)
    return m


def faixa_posto(massas, anel_pos, tol=1e-12):
    alvo = massas[anel_pos]
    maiores = sum(1 for m in massas if m > alvo + tol)
    empatados = sum(1 for m in massas if abs(m - alvo) <= tol)
    return 8 * maiores + 1, 8 * (maiores + empatados)


def leitura(base, faixa):
    lo, hi = faixa
    if base < lo:
        return "M adiantou"
    if base > hi:
        return "M atrasou"
    return "sem diferença decidível"


def main():
    saida = []
    for caso, c in CASOS.items():
        R = c["R"] / 1000.0
        raios = [0.0] + [R * math.sqrt(i / 3) for i in (1, 2, 3)]
        d = c["d"] / 1000.0
        anel = next(i for i in range(3) if raios[i] <= d < raios[i + 1])
        linha = {"caso": caso, "raios_km": [round(x, 3) for x in raios[1:]],
                 "anel_posicao": f"R0{anel + 1}", "posto_base": c["base"],
                 "distancia": [8 * anel + 1, 8 * anel + 8], "koester": {}}
        for cat in c["categorias"]:
            p = [x * MI_KM for x in TABELAS[cat]]
            massas = [massa_anel(raios[i], raios[i + 1], p) for i in range(3)]
            fx = faixa_posto(massas, anel)
            linha["koester"][cat] = {
                "percentis_km": [round(x, 2) for x in p],
                "massa_aneis": [round(m, 5) for m in massas],
                "faixa_posto": fx,
                "fracao_area": [round(fx[0] / 24, 3), round(fx[1] / 24, 3)],
                "leitura_BASE": leitura(c["base"], fx),
            }
        linha["leitura_BASE_vs_distancia"] = leitura(c["base"], linha["distancia"])
        saida.append(linha)
    print(json.dumps(saida, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
