"""O verificador precisa reprovar quando os dados gravados são adulterados."""
import csv
import os
import tempfile

import verificar_hipotese_interpretabilidade as v

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FONTE = os.path.join(RAIZ, "outputs", "campo_mata03_km21", "ranking_BASE.csv")


def _rodar(mutacao):
    linhas = list(csv.DictReader(open(FONTE, encoding="utf-8")))
    campos = list(linhas[0].keys())
    mutacao(linhas)
    fd, caminho = tempfile.mkstemp(suffix=".csv")
    with os.fdopen(fd, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(linhas)
    cont, _, _, _ = v.verificar([caminho])
    os.remove(caminho)
    return {k for k, (ok, tot) in cont.items() if ok != tot}


def test_sem_adulteracao_passa():
    assert _rodar(lambda ls: None) == set()


def test_atributo_de_via():
    assert "C1_GEO02" in _rodar(lambda ls: ls[0].__setitem__("road_distance_m", str(float(ls[0]["road_distance_m"] or 0) + 300)))


def test_escore_final():
    assert "C2_escore_final" in _rodar(lambda ls: ls[3].__setitem__("score_base", str(float(ls[3]["score_base"]) + 0.001)))


def test_posto():
    assert "C3_posto" in _rodar(lambda ls: ls[5].__setitem__("rank_base_within_buffer", "1"))


def test_estado():
    falhas = _rodar(lambda ls: [r.__setitem__("buffer_decision_status", "PRIORIZADO") for r in ls])
    assert {"C4_estado_e_codigos", "C5_estado_com_motivo"} <= falhas


def test_codigos():
    assert "C4_estado_e_codigos" in _rodar(lambda ls: [r.__setitem__("buffer_warning_codes", "LOW_MARGIN") for r in ls])
