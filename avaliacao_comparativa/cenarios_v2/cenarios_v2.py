#!/usr/bin/env python3
"""Cenários sistemáticos v2: sorteio de posições simuladas e postos por ordem.

Protocolo: PROTOCOLO_cenarios_sistematicos_v2.md (registrado com SHA-256 antes
do primeiro sorteio). Só lê as saídas congeladas copiadas para `dados/`.

Unidade de análise: setor. O posto depende apenas do setor que contém a
posição; por isso, cada sorteio escolhe um setor (ou "fora do domínio") com a
probabilidade exata que o gerador atribui a esse setor.
"""
import argparse
import csv
import json
import math
import os
from collections import defaultdict

import numpy as np
from scipy.stats import norm

MI_KM = 1.609344
PROB_FAIXA = [0.25, 0.25, 0.25, 0.20]  # 5% restantes além do p95
SEMENTE_BASE = 20261126
N_SORTEIOS = 100
N_BOOT = 2000
CONTAMINACAO_G2 = 0.20

# Koester (2008), percentis 25/50/75/95 em milhas, transcritos no IGT4SAR
# (Ferguson, commit 5c7af4dd). Tabela temperada plana para domínio tropical
# (Koester, 2008, p. 91); tabela urbana no URBE-01 quando existe.
CATEGORIAS = {
    "Gatherer": {"padrao": [0.9, 2.0, 4.0, 8.0]},
    "Hunter": {"padrao": [0.4, 1.0, 1.9, 8.5]},
    "Angler": {"padrao": [0.5, 1.0, 3.4, 6.1]},
    "Hiker": {"padrao": [0.4, 1.1, 2.0, 6.1]},
    "Dementia": {"padrao": [0.2, 0.6, 1.5, 7.9], "urbano": [0.2, 0.7, 2.0, 7.8]},
    "Despondent": {"padrao": [0.2, 0.5, 1.4, 10.7], "urbano": [0.06, 0.3, 0.9, 8.1]},
}
ORDEM_CATEGORIAS = list(CATEGORIAS)

# SAREnv (Grøntved et al., 2025; código MIT, commit 0f2d344d):
# sarenv/utils/lost_person_behavior.py, FEATURE_PROBABILITIES.
PROB_FEICAO = {"linear": 0.25, "field": 0.14, "structure": 0.13, "road": 0.13,
               "drainage": 0.12, "water": 0.08, "brush": 0.02, "scrub": 0.03,
               "woodland": 0.07, "rock": 0.04}
LARGURA_LINHA_M = 30.0  # SAREnv: buffer de 15 m em cada lado da linha
WORLDCOVER = {"10": "woodland", "95": "woodland", "20": "scrub", "30": "brush",
              "40": "field", "50": "structure", "60": "rock", "80": "water",
              "90": "water"}

CAMPO = {
    "URBE-01": ("outputs/campo_urbe01/processamento_cego_v1/ranking_base_original.csv", "URBANO", True),
    "RURAL-01": ("outputs/campo_rural01/processamento_cego_v1/ranking_base_rural01.csv", "RURAL/ABERTO", False),
    "MATA-02": ("outputs/campo_mata02_mzg2/ensaio_complementar_v2_249/ranking_BASE.csv", "MATA", False),
    "MATA-03": ("outputs/campo_mata03_km21/ranking_BASE.csv", "MATA", False),
}


# ---------------------------------------------------------------- domínios
def estrato_tempo(idade_min):
    if idade_min is None:
        return "campo"
    if idade_min <= 30:
        return "ate_30min"
    if idade_min <= 90:
        return "31_a_90min"
    return "acima_90min"


def _setores(linhas):
    R = max(float(x["outer_radius_m"]) for x in linhas)
    setores = []
    for x in linhas:
        wc = json.loads(x["worldcover_class_counts"] or "{}")
        setores.append({
            "id": x["sector_id"],
            "anel": int(x["ring_index"]),
            "posto_M": int(x["rank_base_within_buffer"]),
            "area": float(x["sector_area_m2"]),
            "via_km": float(x["road_length_sector_km"] or 0) + float(x["trail_length_sector_km"] or 0),
            "hidro_km": float(x["hydro_length_sector_km"] or 0),
            "wc": {k: float(v) for k, v in wc.items()},
        })
    setores.sort(key=lambda s: s["id"])
    assert sorted(s["posto_M"] for s in setores) == list(range(1, 25))
    assert sorted(s["anel"] for s in setores) == [1] * 8 + [2] * 8 + [3] * 8
    return R, setores


def carregar_dominios(base):
    rk = os.path.join(base, "work/ext_espacial_setores_v1_1/results/sector_ranking_dev.csv")
    br = os.path.join(base, "work/ext_espacial_buffer_v1/results/buffer_results_dev.csv")
    bd = os.path.join(base, "work/ext_espacial_setores_v1_1/results/buffer_decisions_dev.csv")
    por = defaultdict(list)
    for x in csv.DictReader(open(rk, encoding="utf-8")):
        por[x["candidate_id"]].append(x)
    meta = {x["candidate_id"]: x for x in csv.DictReader(open(br, encoding="utf-8"))}
    dec = {x["candidate_id"]: x for x in csv.DictReader(open(bd, encoding="utf-8"))}
    dominios = []
    for cid in sorted(por):
        R, setores = _setores(por[cid])
        idade = float(meta[cid]["information_age_min"])
        dominios.append({"id": cid, "conjunto": "DEV-S", "R": R, "setores": setores,
                         "ambiente": meta[cid]["environment_class"], "idade_min": idade,
                         "tempo": estrato_tempo(idade), "estado": dec[cid]["decision_status"],
                         "urbano": False})
    for nome, (caminho, amb, urb) in CAMPO.items():
        R, setores = _setores(list(csv.DictReader(open(os.path.join(base, caminho), encoding="utf-8"))))
        dominios.append({"id": nome, "conjunto": "CAMPO", "R": R, "setores": setores,
                         "ambiente": amb, "idade_min": None, "tempo": "campo",
                         "estado": "REVISAR", "urbano": urb})
    return dominios


# ---------------------------------------------------------------- modelos
def percentis_km(categoria, urbano):
    t = CATEGORIAS[categoria]
    return [v * MI_KM for v in (t["urbano"] if urbano and "urbano" in t else t["padrao"])]


def raios_aneis(R):
    return [0.0] + [R * math.sqrt(i / 3) for i in (1, 2, 3)]


def massa_anel(r0, r1, perc):
    """Probabilidade do anel [r0, r1] (mesma unidade de perc) no modelo de faixas."""
    bordas = [0.0] + list(perc)
    m = 0.0
    for k in range(4):
        a, b = bordas[k], bordas[k + 1]
        lo, hi = max(a, r0), min(b, r1)
        if hi > lo:
            m += PROB_FAIXA[k] * (hi * hi - lo * lo) / (b * b - a * a)
    return m


def massas_koester(R_km, perc):
    if R_km > perc[3]:
        raise ValueError("raio do domínio além do p95: regra dos 5% externos não prevista")
    r = raios_aneis(R_km)
    return [massa_anel(r[i], r[i + 1], perc) for i in range(3)]


def faixa_por_massa(massas, anel, tol=1e-12):
    alvo = massas[anel - 1]
    maiores = sum(1 for m in massas if m > alvo + tol)
    empatados = sum(1 for m in massas if abs(m - alvo) <= tol)
    return 8 * maiores + 1, 8 * (maiores + empatados)


def faixa_distancia(anel):
    return 8 * (anel - 1) + 1, 8 * anel


def lognormal_ajuste(perc_km):
    """Como no SAREnv: log(q_i) ≈ mu + sigma·z_i por mínimos quadrados."""
    z = norm.ppf([0.25, 0.5, 0.75, 0.95])
    A = np.vstack([np.ones_like(z), z]).T
    mu, sigma = np.linalg.lstsq(A, np.log(perc_km), rcond=None)[0]
    return float(mu), float(abs(sigma))


def media_lognormal_no_anel(r0_km, r1_km, mu, sigma, n=400):
    """Média, ponderada pela área, da densidade log-normal da distância no anel."""
    r = np.linspace(max(r0_km, 1e-6), r1_km, n)
    f = np.exp(-((np.log(r) - mu) ** 2) / (2 * sigma ** 2)) / (r * sigma * math.sqrt(2 * math.pi))
    return float(np.trapezoid(f * r, r) / np.trapezoid(r, r))


def peso_feicoes(s):
    area_wc = s["area"]
    tot = sum(s["wc"].values())
    w = 0.0
    if tot > 0:
        for classe, cont in s["wc"].items():
            f = WORLDCOVER.get(classe)
            if f:
                w += PROB_FEICAO[f] * area_wc * cont / tot
    w += PROB_FEICAO["road"] * s["via_km"] * 1000.0 * LARGURA_LINHA_M
    w += PROB_FEICAO["drainage"] * s["hidro_km"] * 1000.0 * LARGURA_LINHA_M
    return w


def probabilidades(dom, gerador, categoria):
    """Vetor de 25 probabilidades: 24 setores (ordem de dom['setores']) e 'fora'."""
    setores = dom["setores"]
    areas = np.array([s["area"] for s in setores])
    if gerador == "G0":
        p = areas / areas.sum()
        return np.append(p, 0.0)
    R_km = dom["R"] / 1000.0
    perc = percentis_km(categoria, dom["urbano"])
    if gerador == "G1":
        massas = massas_koester(R_km, perc)
        p = np.array([massas[s["anel"] - 1] / 8.0 for s in setores])
        return np.append(p, max(0.0, 1.0 - p.sum()))
    if gerador == "G2":
        mu, sigma = lognormal_ajuste(perc)
        r = raios_aneis(R_km)
        dmed = [media_lognormal_no_anel(r[i], r[i + 1], mu, sigma) for i in range(3)]
        q = np.array([peso_feicoes(s) * dmed[s["anel"] - 1] for s in setores])
        if q.sum() <= 0:
            q = np.array([s["area"] * dmed[s["anel"] - 1] for s in setores])
        p = (1 - CONTAMINACAO_G2) * q / q.sum() + CONTAMINACAO_G2 * areas / areas.sum()
        return np.append(p, 0.0)
    raise ValueError(gerador)


# ---------------------------------------------------------------- leitura
def leitura(posto, faixa):
    lo, hi = faixa
    if posto < lo:
        return "adiantou"
    if posto > hi:
        return "atrasou"
    return "sem_diferenca"


def p_ate_k(faixa, k):
    lo, hi = faixa
    return min(1.0, max(0.0, (k - lo + 1) / (hi - lo + 1)))


# ---------------------------------------------------------------- execução
def combinacoes(dominios):
    for di, dom in enumerate(dominios):
        yield di, dom, "G0", "-", 0
        for ci, cat in enumerate(ORDEM_CATEGORIAS):
            yield di, dom, "G1", cat, ci + 1
            yield di, dom, "G2", cat, ci + 1


def sortear(dominios, n=N_SORTEIOS):
    linhas = []
    for di, dom, g, cat, ci in combinacoes(dominios):
        gi = {"G0": 0, "G1": 1, "G2": 2}[g]
        p = probabilidades(dom, g, cat)
        semente = [SEMENTE_BASE, di, ci, gi]
        rng = np.random.default_rng(semente)
        idx = rng.choice(25, size=n, p=p / p.sum())
        massas = massas_koester(dom["R"] / 1000.0, percentis_km(cat, dom["urbano"])) if cat != "-" else None
        for j, k in enumerate(idx):
            base = {"dominio": dom["id"], "conjunto": dom["conjunto"], "ambiente": dom["ambiente"],
                    "tempo": dom["tempo"], "estado": dom["estado"], "gerador": g, "categoria": cat,
                    "semente": "-".join(map(str, semente)), "sorteio": j + 1}
            if k == 24:
                base.update({"setor": "FORA", "anel": "", "posto_M": "", "R1_min": "", "R1_max": "",
                             "R4_min": "", "R4_max": "", "leitura_R1": "falha_cobertura",
                             "leitura_R4": "falha_cobertura"})
            else:
                s = dom["setores"][k]
                f1 = faixa_distancia(s["anel"])
                f4 = faixa_por_massa(massas, s["anel"]) if massas else (1, 24)
                base.update({"setor": s["id"], "anel": s["anel"], "posto_M": s["posto_M"],
                             "R1_min": f1[0], "R1_max": f1[1], "R4_min": f4[0], "R4_max": f4[1],
                             "leitura_R1": leitura(s["posto_M"], f1),
                             "leitura_R4": leitura(s["posto_M"], f4) if massas else ""})
            linhas.append(base)
    return linhas


def _agregar(ls):
    dentro = [x for x in ls if x["setor"] != "FORA"]
    n, nd = len(ls), len(dentro)
    out = {"n_sorteios": n, "n_dentro": nd, "pct_fora": 100.0 * (n - nd) / n if n else float("nan")}
    if nd == 0:
        return out
    pm = np.array([x["posto_M"] for x in dentro], dtype=float)
    r1 = np.array([(x["R1_min"] + x["R1_max"]) / 2 for x in dentro])
    out.update({"M_media": pm.mean(), "M_mediana": float(np.median(pm)),
                "M_q1": float(np.percentile(pm, 25)), "M_q3": float(np.percentile(pm, 75)),
                "R1_media": r1.mean()})
    if dentro[0]["leitura_R4"]:
        out["R4_media"] = float(np.mean([(x["R4_min"] + x["R4_max"]) / 2 for x in dentro]))
    for k in (3, 6, 12):
        out[f"M_ate{k}"] = 100.0 * np.mean(pm <= k)
        out[f"R1_ate{k}"] = 100.0 * np.mean([p_ate_k((x["R1_min"], x["R1_max"]), k) for x in dentro])
        out[f"R2_ate{k}"] = 100.0 * k / 24
        if dentro[0]["leitura_R4"]:
            out[f"R4_ate{k}"] = 100.0 * np.mean([p_ate_k((x["R4_min"], x["R4_max"]), k) for x in dentro])
        out[f"M_ate{k}_incl_fora"] = 100.0 * np.sum(pm <= k) / n
    for ref in ("R1", "R4"):
        lido = [x[f"leitura_{ref}"] for x in dentro if x[f"leitura_{ref}"]]
        if lido:
            a = np.mean([v == "adiantou" for v in lido])
            t = np.mean([v == "atrasou" for v in lido])
            out[f"{ref}_adiantou"], out[f"{ref}_atrasou"] = 100 * a, 100 * t
            out[f"{ref}_saldo"] = 100 * (a - t)
    return out


def _bootstrap_saldo(ls, ref, rng):
    por = defaultdict(list)
    for x in ls:
        if x["setor"] != "FORA" and x[f"leitura_{ref}"]:
            por[x["dominio"]].append(x[f"leitura_{ref}"])
    doms = list(por)
    if len(doms) < 2:
        return None
    contagem = np.array([[sum(v == "adiantou" for v in por[d]), sum(v == "atrasou" for v in por[d]),
                          len(por[d])] for d in doms], dtype=float)
    saldos = []
    for _ in range(N_BOOT):
        amostra = contagem[rng.integers(0, len(doms), len(doms))]
        saldos.append(100 * (amostra[:, 0].sum() - amostra[:, 1].sum()) / amostra[:, 2].sum())
    return float(np.percentile(saldos, 2.5)), float(np.percentile(saldos, 97.5))


def classificar(ic):
    if ic is None:
        return "sem_IC"
    if ic[0] > 0:
        return "M_supera"
    if ic[1] < 0:
        return "M_fica_atras"
    return "sem_diferenca"


def resumir(linhas):
    rng = np.random.default_rng([SEMENTE_BASE, 999])
    grupos = defaultdict(list)
    for x in linhas:
        chave = (x["gerador"], x["categoria"])
        grupos[chave + ("geral", "todos")].append(x)
        grupos[chave + ("conjunto", x["conjunto"])].append(x)
        grupos[chave + ("ambiente", x["ambiente"])].append(x)
        grupos[chave + ("tempo", x["tempo"])].append(x)
        grupos[chave + ("estado", x["estado"])].append(x)
        if x["conjunto"] == "CAMPO":
            grupos[chave + ("dominio", x["dominio"])].append(x)
    # agregados por gerador, somando as categorias
    for x in linhas:
        if x["gerador"] != "G0":
            grupos[(x["gerador"], "todas", "geral", "todos")].append(x)
            grupos[(x["gerador"], "todas", "ambiente", x["ambiente"])].append(x)
            grupos[(x["gerador"], "todas", "tempo", x["tempo"])].append(x)
            grupos[(x["gerador"], "todas", "estado", x["estado"])].append(x)
    saida = []
    for chave in sorted(grupos):
        ls = grupos[chave]
        r = {"gerador": chave[0], "categoria": chave[1], "estrato": chave[2], "valor": chave[3],
             "n_dominios": len({x["dominio"] for x in ls})}
        r.update(_agregar(ls))
        for ref in ("R1", "R4"):
            if f"{ref}_saldo" in r and chave[0] != "G0":
                ic = _bootstrap_saldo(ls, ref, rng)
                r[f"{ref}_saldo_ic95"] = "" if ic is None else f"[{ic[0]:.1f}; {ic[1]:.1f}]"
                r[f"{ref}_criterio"] = classificar(ic)
        saida.append(r)
    return saida


def escrever_csv(caminho, linhas):
    campos = []
    for x in linhas:
        for k in x:
            if k not in campos:
                campos.append(k)
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        for x in linhas:
            w.writerow({k: (f"{v:.3f}" if isinstance(v, float) else v) for k, v in x.items()})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dados", default="dados")
    ap.add_argument("--saida", default="resultados")
    a = ap.parse_args()
    os.makedirs(a.saida, exist_ok=True)
    dominios = carregar_dominios(a.dados)
    linhas = sortear(dominios)
    escrever_csv(os.path.join(a.saida, "sorteios.csv"), linhas)
    escrever_csv(os.path.join(a.saida, "resumo_estratos.csv"), resumir(linhas))
    print(f"{len(dominios)} domínios; {len(linhas)} sorteios")


if __name__ == "__main__":
    main()
