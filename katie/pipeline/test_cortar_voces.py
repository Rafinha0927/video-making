

def test_marca_de_varias_palabras_no_deja_palabras_sueltas():
    from katie.pipeline.cortar_voces import grupos
    p = [["[news", 0, .02], ["anchor,", .03, .04], ["serious]", .05, .06],
         ["Hola", .1, .3], ["[pause]", .3, .5], ["mundo", .6, .9]]
    assert grupos(p) == [[["Hola", .1, .3]], [["mundo", .6, .9]]]
