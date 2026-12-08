import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from planos import actualizar, cargar, validar  # noqa: E402

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
G = os.path.join(RAIZ, "katie/guiones/01_bus_planos.json")


def guion_minimo(tmp_path, planos):
    ruta = tmp_path / "guion.json"
    ruta.write_text(json.dumps({"titulo": "prueba", "fps": 30, "escenas": [{"nombre": "Prueba", "planos": planos}]},
                               ensure_ascii=False), encoding="utf-8")
    return str(ruta)


def copia_con_cambio(tmp_path, guion, escena, plano, accion):
    datos = json.load(open(guion, encoding="utf-8"))
    datos["escenas"][escena]["planos"][plano][2] = accion
    ruta = tmp_path / "guion_cambiado.json"
    ruta.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
    return str(ruta)


def test_ids_tiempos_y_cuadros():
    p = cargar(G)
    assert len(p) == 60 and p[0]["id"] == "E1-P1" and p[5]["id"] == "E1-P6" and p[6]["id"] == "E2-P1"
    assert [x["cuadros"] for x in p[:6]] == [54, 24, 51, 30, 60, 54]
    assert p[5]["t1"] == 9.1 and sum(x["pov"] for x in p) == 9


def test_texto_en_pantalla_no_es_voz():
    p = cargar(G)
    assert [l["personaje"] for l in p[0]["lineas"]] == ["NARRADOR"]
    assert p[0]["textos_pantalla"] == ["POV: eres el conductor y Katie quiere bajarse"]


def test_acotacion_y_pitidos(tmp_path):
    g = guion_minimo(tmp_path, [[1.0, "Primer plano, Katie", "a", "KATIE (lento): «¡Usted es un [PIII]!»", "—"]])
    linea = cargar(g)[0]["lineas"][0]
    assert (linea["personaje"], linea["acotacion"], linea["id"]) == ("KATIE", "lento", "E1-P1-L1")
    assert "[PIII]" not in linea["texto_voz"] and len(linea["pitidos"]) == 1


def test_varios_textos_en_una_celda(tmp_path):
    g = guion_minimo(tmp_path, [[1.0, "Detalle", "a", "Texto: «qué grosera», «cancelada»", "—"]])
    assert cargar(g)[0]["textos_pantalla"] == ["qué grosera", "cancelada"]


def test_solo_cambia_el_plano_editado(tmp_path):
    out = tmp_path / "planos.json"
    actualizar(G, str(out))
    g2 = copia_con_cambio(tmp_path, G, escena=0, plano=2, accion="Katie aparece en el espejo, furiosa.")
    assert actualizar(g2, str(out)) == {"nuevos": [], "cambiados": ["E1-P3"], "borrados": []}


def test_validar_guion_real_con_apertura_pov_adicional():
    assert [a for a in validar(cargar(G)) if "POV" in a] == ["POV: 9 de 60 planos; el máximo es uno de cada siete"]


def test_dos_camaras_lentas_permitidas_tres_no(tmp_path):
    lenta = [1.2, "Lateral, cámara lenta", "a", "—", "—"]
    assert not [a for a in validar(cargar(G)) if "Cámara lenta" in a]
    g = guion_minimo(tmp_path, [lenta, [1.0, "Medio", "b", "—", "—"], lenta, [1.0, "Medio", "c", "—", "—"], lenta])
    assert [a for a in validar(cargar(g)) if "Cámara lenta" in a]


def test_celda_con_texto_y_voz_separados_por_barra():
    from planos import _lineas_y_textos
    lineas, textos = _lineas_y_textos("Texto: «POV: eres el conductor» | NARRADOR (en off): «Vas tarde.»", "E1-P1")
    assert textos == ["POV: eres el conductor"]
    assert lineas == [{"id": "E1-P1-L1", "personaje": "NARRADOR", "acotacion": "en off",
                       "texto_voz": "Vas tarde.", "pitidos": []}]
