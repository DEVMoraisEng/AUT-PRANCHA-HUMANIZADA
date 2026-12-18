"""Piso fora do terreno (faixa de grama da calçada) não entra na prancha. Roda sem rede."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app"))
import render  # noqa: E402


def ret(x0, y0, x1, y1):
    return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]


def ficha_lote_6x25():
    """Lote 6 x 25 com muro nos quatro lados; casa de 3,6 m de largura;
    jardim lateral dentro do muro e faixa de grama da calçada 2 m à frente."""
    muros = [ret(0, 0, 0.15, 25), ret(5.85, 0, 6, 25), ret(0, 24.85, 6, 25), ret(0, 0, 4.4, 0.15)]
    return {
        "ambientes": [
            {"nome": "SALA", "area": 30.0, "contorno": [ret(0.15, 8, 3.6, 16.7)]},
            {"nome": "GARAGEM", "area": 20.0, "contorno": [ret(0.15, 0.15, 5.85, 8)]},
        ],
        "paredes": muros + [ret(3.6, 8, 3.75, 24.85)],
        "pisos": [
            {"texto": "GRAMA", "categoria": "Floors", "contorno": [ret(4.0, 10, 5.85, 24.85)]},   # jardim do lote
            {"texto": "GRAMA", "categoria": "Floors", "contorno": [ret(0.3, -2.9, 3.8, -2.25)]},  # calçada
        ],
    }


def test_limite_do_lote_vem_dos_muros():
    lim = render.limite_do_lote(ficha_lote_6x25())
    xs = [p[0] for p in lim]
    ys = [p[1] for p in lim]
    assert min(xs) == 0 and max(xs) == 6 and min(ys) == 0 and max(ys) == 25


def test_grama_da_calcada_sai_e_jardim_do_lote_fica():
    f = render.recortar_ao_lote(ficha_lote_6x25())
    assert len(f["pisos"]) == 1
    assert f["pisos"][0]["contorno"] == [ret(4.0, 10, 5.85, 24.85)]


def test_calcada_nao_estica_o_enquadramento():
    f = ficha_lote_6x25()
    assert render._limites(f)[1] < -2.5                       # antes: a folha descia até a calçada
    assert render._limites(render.recortar_ao_lote(f))[1] > -0.5


def test_regiao_solta_do_mesmo_piso_sai_sozinha():
    f = ficha_lote_6x25()
    f["pisos"] = [{"texto": "GRAMA", "categoria": "Floors",
                   "contorno": [ret(4.0, 10, 5.85, 24.85), ret(0.3, -2.9, 3.8, -2.25)]}]
    g = render.recortar_ao_lote(f)
    assert g["pisos"][0]["contorno"] == [ret(4.0, 10, 5.85, 24.85)]


def test_ficha_sem_nada_fora_volta_igual():
    f = ficha_lote_6x25()
    f["pisos"] = f["pisos"][:1]
    assert render.recortar_ao_lote(f) is f


def test_torneira_do_lavatorio_nao_vira_cuba():
    torneira = {"categoria": "PlumbingFixtures", "familia": "TORNEIRA LAVATÓRIO",
                "tipo": "TORNEIRA BM LAVATORIO C-60 14VOLTA METROX"}
    cuba = {"categoria": "PlumbingFixtures", "familia": "Cuba Tramontina Lavínia 47 BL",
            "tipo": "CUBA RETANGULAR 47 X 30,5"}
    assert render.tipo_do_objeto(torneira)[0] != "cuba"
    assert render.tipo_do_objeto(cuba)[0] == "cuba"
