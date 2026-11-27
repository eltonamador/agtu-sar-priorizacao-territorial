"""Testes do gerador dos cenários sistemáticos v2 (executar: python3 -m pytest -q)."""
import math

import numpy as np

import cenarios_v2 as c

DADOS = "dados"


def test_faixas_somam_95_por_cento_ate_p95():
    perc = c.percentis_km("Gatherer", False)
    assert abs(c.massa_anel(0, perc[3], perc) - 0.95) < 1e-12


def test_reproduz_registro_v1():
    # URBE-01 (R = 2,5 km; posição no anel 2), MATA-02 (R = 6 km; anel 2)
    m = c.massas_koester(2.5, c.percentis_km("Dementia", True))
    assert c.faixa_por_massa(m, 2) == (9, 24)
    m = c.massas_koester(2.5, c.percentis_km("Angler", True))
    assert c.faixa_por_massa(m, 2) == (9, 16)
    m = c.massas_koester(6.0, c.percentis_km("Gatherer", False))
    assert c.faixa_por_massa(m, 2) == (9, 24)


def test_leitura_e_p_ate_k():
    assert c.leitura(18, (9, 16)) == "atrasou"
    assert c.leitura(2, (17, 24)) == "adiantou"
    assert c.leitura(22, (9, 24)) == "sem_diferenca"
    assert c.p_ate_k((1, 8), 3) == 3 / 8
    assert c.p_ate_k((9, 16), 6) == 0
    assert c.p_ate_k((1, 24), 12) == 0.5


def test_lognormal_igual_ao_sarenv():
    # Mesma regressão do SAREnv para a tabela temperada plana agregada.
    mu, sigma = c.lognormal_ajuste(np.array([0.6, 1.8, 3.2, 9.9]))
    z = c.norm.ppf([0.25, 0.5, 0.75, 0.95])
    resid = np.log([0.6, 1.8, 3.2, 9.9]) - (mu + sigma * z)
    assert abs(resid.sum()) < 1e-9  # resíduos de MQ com intercepto somam zero


def test_dominios_e_probabilidades():
    doms = c.carregar_dominios(DADOS)
    assert len(doms) == 94
    assert sum(d["conjunto"] == "DEV-S" for d in doms) == 90
    assert sum(d["estado"] == "PRIORIZADO" for d in doms) == 2
    for d in doms:
        for g, cat in [("G0", "-")] + [(g, k) for g in ("G1", "G2") for k in c.ORDEM_CATEGORIAS]:
            p = c.probabilidades(d, g, cat)
            assert len(p) == 25 and (p >= 0).all() and abs(p.sum() - 1) < 1e-9
        p0 = c.probabilidades(d, "G0", "-")
        assert np.allclose(p0[:24], 1 / 24, rtol=1e-6)


def test_g0_posto_medio_exato_12_5():
    doms = c.carregar_dominios(DADOS)
    for d in doms:
        p = c.probabilidades(d, "G0", "-")[:24]
        postos = np.array([s["posto_M"] for s in d["setores"]])
        assert abs((p * postos).sum() - 12.5) < 1e-6
        r1 = np.array([sum(c.faixa_distancia(s["anel"])) / 2 for s in d["setores"]])
        assert abs((p * r1).sum() - 12.5) < 1e-6


def test_postos_dos_casos_de_campo():
    doms = {d["id"]: d for d in c.carregar_dominios(DADOS)}
    alvo = {"URBE-01": ("R02::S", 18), "MATA-02": ("R02::W", 22), "MATA-03": ("R03::NE", 2)}
    for caso, (suf, posto) in alvo.items():
        s = [x for x in doms[caso]["setores"] if x["id"].endswith(suf)][0]
        assert s["posto_M"] == posto


def test_sorteio_reprodutivel():
    doms = c.carregar_dominios(DADOS)[:2]
    a = c.sortear(doms, n=20)
    b = c.sortear(doms, n=20)
    assert [x["setor"] for x in a] == [x["setor"] for x in b]
