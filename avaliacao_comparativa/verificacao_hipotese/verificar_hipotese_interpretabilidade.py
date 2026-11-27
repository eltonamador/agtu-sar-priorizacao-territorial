#!/usr/bin/env python3
"""Verificação independente da hipótese de interpretabilidade.

Critérios objetivos, todos medidos em 100% das unidades:
  C1  escores dos componentes GEO-02, GEO-03 e GEO-05 reconstruídos a partir
      dos atributos registrados de cada setor;
  C2  escore final de cada configuração de pesos reconstruído a partir dos
      componentes e dos pesos declarados;
  C3  posto de cada setor reconstruído a partir do escore (ranking de competição);
  C4  estado de cada domínio (PRIORIZADO/REVISAR) e lista de códigos de motivo
      reconstruídos a partir das regras declaradas;
  C5  todo estado REVISAR tem ao menos um código bloqueante, e todo PRIORIZADO
      não tem nenhum;
  C6  hashes SHA-256 das saídas iguais aos registrados no manifesto da execução.

Não importa o motor: as fórmulas e regras foram reescritas a partir da
especificação, para que a conferência seja independente do código verificado.
Usa apenas a biblioteca padrão do Python.
"""
import argparse
import csv
import hashlib
import json
import math
import os
import sys
from collections import defaultdict

PESOS = {  # configuração congelada (config_setorizacao_priorizacao_v1_1.json)
    "BASE": (0.30, 0.25, 0.20, 0.25),
    "IGUAIS": (0.25, 0.25, 0.25, 0.25),
    "SEM_BARREIRAS": (0.60, 0.00, 0.40, 0.00),
    "APENAS_ACESSO": (1.00, 0.00, 0.00, 0.00),
    "ENFASE_BARREIRAS": (0.20, 0.35, 0.15, 0.30),
}
CAMPOS = ("road_trail_access_score", "hydro_access_score", "terrain_access_score", "landcover_access_score")
WORLDCOVER = {10: 0.35, 20: 0.50, 30: 0.80, 40: 0.75, 50: 0.85, 60: 0.90, 70: 0.30,
              80: 0.05, 90: 0.20, 95: 0.15, 100: 0.45}
LIMIAR_MARGEM = 0.05
LIMIAR_ESTABILIDADE = 0.80
MIN_VITORIAS = 4
BLOQUEANTES = {"UPSTREAM_REVIEW_REQUIRED", "INCOMPLETE_GEO", "MISSING_SOURCE_PROVENANCE",
               "NO_COMPLETE_SECTOR", "LOW_MARGIN", "BASE_TOP_TIE", "NO_UNIQUE_TOP1",
               "RANKING_UNSTABLE", "POTENTIAL_BARRIER"}
TOL_COMPONENTE = 2e-5  # atributos de entrada estão arredondados (3 a 6 casas)
TOL_ESCORE = 2e-9      # escores gravados com 9 casas


def num(v):
    return None if v in ("", None, "None") else float(v)


def geo02(x):
    dr, dt = num(x["road_distance_m"]), num(x["trail_distance_m"])
    pr = math.exp(-dr / 2000.0) if dr is not None else 0.0
    pt = math.exp(-dt / 1500.0) if dt is not None else 0.0
    dens = min(1.0, (float(x["road_density_km_km2"]) + float(x["trail_density_km_km2"])) / 4.0)
    return 0.50 * pr + 0.25 * pt + 0.25 * dens


def geo03(x):
    dw, sev = num(x["water_distance_m"]), num(x["nearest_water_severity"]) or 0.0
    prox = math.exp(-dw / 1500.0) * sev if dw is not None else 0.0
    dens = min(1.0, float(x["hydro_density_km_km2"]) / 3.0)
    return max(0.0, 1.0 - min(1.0, 0.75 * prox + 0.25 * dens))


def geo05(x):
    cont = {int(k): v for k, v in json.loads(x["worldcover_class_counts"]).items()}
    n = sum(cont.values())
    return sum(WORLDCOVER[k] * v for k, v in cont.items()) / n if n else None


def regras(setores):
    """Reconstrói escores por configuração, postos, margem, estabilidade, estado e códigos."""
    setores = sorted(setores, key=lambda s: s["sector_id"])
    escores = {}
    topo = {}
    for nome, w in PESOS.items():
        esc = {s["sector_id"]: round(sum(wi * float(s[c]) for wi, c in zip(w, CAMPOS)), 9) for s in setores}
        escores[nome] = esc
        mx = max(esc.values())
        topo[nome] = sorted(k for k, v in esc.items() if v == mx)
    base = escores["BASE"]
    postos = {k: 1 + sum(1 for o in base.values() if o > v) for k, v in base.items()}
    suporte, vitorias = defaultdict(float), defaultdict(int)
    for ids in topo.values():
        for i in ids:
            suporte[i] += 1.0 / len(ids)
        if len(ids) == 1:
            vitorias[ids[0]] += 1
    ordem = sorted(base.items(), key=lambda kv: (-kv[1], kv[0]))
    margem = 0.0 if len(topo["BASE"]) > 1 else ordem[0][1] - ordem[1][1]
    lider = topo["BASE"][0] if len(topo["BASE"]) == 1 else None
    estab = suporte[lider] / len(PESOS) if lider else None
    lid_row = next((s for s in setores if s["sector_id"] == lider), None)
    cod = []
    if any(s.get("upstream_review_status") == "REVISAR" for s in setores):
        cod.append("UPSTREAM_REVIEW_REQUIRED")
    if any(int(float(s.get("missing_module_count") or 0)) > 0 or float(s["geo_completeness"]) < 1 for s in setores):
        cod.append("INCOMPLETE_GEO")
    if any(not s.get("source_provenance", "").strip() for s in setores):
        cod.append("MISSING_SOURCE_PROVENANCE")
    if margem < LIMIAR_MARGEM:
        cod.append("LOW_MARGIN")
    if len(topo["BASE"]) > 1:
        cod += ["BASE_TOP_TIE", "NO_UNIQUE_TOP1"]
    if any(len(v) > 1 for k, v in topo.items() if k != "BASE"):
        cod.append("SENSITIVITY_TOP_TIE")
    if lider and (estab < LIMIAR_ESTABILIDADE or vitorias[lider] < MIN_VITORIAS):
        cod.append("RANKING_UNSTABLE")
    if lid_row is not None and lid_row["barrier_flags"] != "NAO_SINALIZADA":
        cod.append("POTENTIAL_BARRIER")
    estado = "REVISAR" if any(c in BLOQUEANTES for c in cod) else "PRIORIZADO"
    return {"escores": escores, "postos": postos, "margem": margem, "estab": estab,
            "vitorias": vitorias[lider] if lider else 0, "lider": lider, "estado": estado,
            "codigos": cod or ["NONE"]}


def sha256(caminho):
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def verificar(arquivos, manifesto=None, raiz_manifesto=None):
    cont = defaultdict(lambda: [0, 0])  # critério -> [aprovados, total]
    falhas = defaultdict(list)
    dominios = defaultdict(list)
    for arq in arquivos:
        for x in csv.DictReader(open(arq, encoding="utf-8")):
            dominios[(arq, x["candidate_id"])].append(x)
    resumo_estados = defaultdict(int)
    for (arq, cid), setores in sorted(dominios.items()):
        for s in setores:
            for nome, f, campo in (("C1_GEO02", geo02, "road_trail_access_score"),
                                   ("C1_GEO03", geo03, "hydro_access_score"),
                                   ("C1_GEO05", geo05, "landcover_access_score")):
                ok = abs(f(s) - float(s[campo])) <= TOL_COMPONENTE
                cont[nome][0] += ok
                cont[nome][1] += 1
                if not ok:
                    falhas[nome].append(s["sector_id"])
        r = regras(setores)
        gravados = {s["sector_id"]: s for s in setores}
        for sid, s in gravados.items():
            gr = json.loads(s["scores_by_weight_set"])
            ok = all(abs(r["escores"][k][sid] - float(gr[k])) <= TOL_ESCORE for k in PESOS) and \
                abs(r["escores"]["BASE"][sid] - float(s["score_base"])) <= TOL_ESCORE
            cont["C2_escore_final"][0] += ok
            cont["C2_escore_final"][1] += 1
            if not ok:
                falhas["C2_escore_final"].append(sid)
            ok = r["postos"][sid] == int(s["rank_base_within_buffer"])
            cont["C3_posto"][0] += ok
            cont["C3_posto"][1] += 1
            if not ok:
                falhas["C3_posto"].append(sid)
        s0 = setores[0]
        cod_grav = s0["buffer_warning_codes"].split(";")
        ok = r["estado"] == s0["buffer_decision_status"] and r["codigos"] == cod_grav
        cont["C4_estado_e_codigos"][0] += ok
        cont["C4_estado_e_codigos"][1] += 1
        if not ok:
            falhas["C4_estado_e_codigos"].append(f"{cid}: {r['estado']} {r['codigos']} x {s0['buffer_decision_status']} {cod_grav}")
        bloq = [c for c in cod_grav if c in BLOQUEANTES]
        ok = (s0["buffer_decision_status"] == "REVISAR" and len(bloq) > 0) or \
             (s0["buffer_decision_status"] == "PRIORIZADO" and not bloq)
        cont["C5_estado_com_motivo"][0] += ok
        cont["C5_estado_com_motivo"][1] += 1
        if not ok:
            falhas["C5_estado_com_motivo"].append(cid)
        resumo_estados[s0["buffer_decision_status"]] += 1
    if manifesto:
        m = json.load(open(manifesto, encoding="utf-8"))
        for f in m["files"]:
            if f["role"] != "output":
                continue
            nome = os.path.basename(f["path"])
            local = os.path.join(raiz_manifesto, nome)
            if os.path.exists(local):
                ok = sha256(local) == f["sha256"]
                cont["C6_hash_saidas"][0] += ok
                cont["C6_hash_saidas"][1] += 1
                if not ok:
                    falhas["C6_hash_saidas"].append(nome)
    return cont, falhas, resumo_estados, len(dominios)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rankings", nargs="+", help="CSVs de ranking (DEV-S e casos de campo)")
    ap.add_argument("--manifesto", help="manifest_setorizacao_dev.json")
    ap.add_argument("--raiz-saidas", help="pasta com as saídas listadas no manifesto")
    ap.add_argument("--json", help="grava o relatório em JSON")
    a = ap.parse_args()
    cont, falhas, estados, n_dom = verificar(a.rankings, a.manifesto, a.raiz_saidas)
    print(f"Domínios: {n_dom}; estados gravados: {dict(estados)}")
    aprovado = True
    for k in sorted(cont):
        ok, tot = cont[k]
        st = "PASS" if ok == tot else "FAIL"
        aprovado &= ok == tot
        print(f"{st}  {k}: {ok}/{tot} ({100 * ok / tot:.1f}%)")
        for f in falhas[k][:5]:
            print(f"      falha: {f}")
    print("RESULTADO:", "HIPÓTESE SUSTENTADA NOS CRITÉRIOS" if aprovado else "HIPÓTESE NÃO SUSTENTADA")
    if a.json:
        json.dump({"dominios": n_dom, "estados": estados,
                   "criterios": {k: {"aprovados": v[0], "total": v[1]} for k, v in cont.items()},
                   "falhas": falhas, "resultado": "PASS" if aprovado else "FAIL"},
                  open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return 0 if aprovado else 1


if __name__ == "__main__":
    sys.exit(main())
