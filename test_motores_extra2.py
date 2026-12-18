# -*- coding: utf-8 -*-
"""Pruebas en seco de los 10 motores del lote 2 (motores_extra2.py). Trabajan en una copia temporal
del repositorio: no ensucian nada. Fallan (codigo 1) si algo va mal.   Uso: python3 test_motores_extra2.py"""
import datetime as dt
import json
import os
import re
import shutil
import sys
import tempfile
import xml.etree.ElementTree as ET
from html.parser import HTMLParser

import test_motores_extra as base
from test_motores_extra import AQUI, FECHA, copia, correr, escribir, leer, res

VOID = {"meta", "link", "img", "br", "hr", "input", "source", "area", "base", "col", "embed", "track", "wbr"}


class Equilibrio(HTMLParser):
    """Comprueba que las etiquetas abren y cierran bien (HTML no roto)."""

    def __init__(self):
        super().__init__()
        self.pila, self.errores = [], []

    def handle_starttag(self, tag, attrs):
        if tag not in VOID:
            self.pila.append(tag)

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.pila or self.pila[-1] != tag:
            self.errores.append(tag)
        else:
            self.pila.pop()


def html_ok(texto):
    p = Equilibrio()
    p.feed(texto)
    p.close()
    assert not p.errores and not p.pila, (p.errores[:3], p.pila[:3])


def res_f(raiz, motor):
    """Como res(), pero para pruebas que ejecutan el motor con otra fecha."""
    with open(os.path.join(raiz, "data", "motores", motor + ".json"), encoding="utf-8") as f:
        return json.load(f)


# ------------------------------------------------------------------ pruebas
def prueba_boletin():
    r = copia()
    correr(r, "boletin")
    d = res(r, "boletin")
    assert d["metrica"]["nombre"] == "boletines_listos" and d["metrica"]["valor"] == 2 and d["ok"], d
    sem = d["detalle"]["semana"]
    assert sem == "2026-W50", sem
    for ui in ("es", "en"):
        t = leer(r, "data/boletin/%s-%s.html" % (sem, ui))
        html_ok(t)
        assert 'lang="%s"' % ui in t and "https://linguaturbo.com/img/logo-512.png" in t
        assert "#simulacro" in t and "{{unsubscribe}}" in t
        assert t.count('<div style="font-size:22px;font-weight:bold;color:#1e1b4b"') == 5, "deben ser 5 frases"
        assert re.search(r'href="https://linguaturbo\.com/(guides|guias)/[^"]+\.html"|href="https://linguaturbo\.com/[a-z]+\.html"', t), "falta guía"
    # las frases son reales y la traduccion esta en su idioma
    for fr in d["detalle"]["frases"]:
        lang = json.loads(leer(r, "lang_%s.json" % fr["idioma"]))
        assert any(p["w"] == fr["frase"] and p["es"] == fr["es"] and p["en"] == fr["en"] for p in lang["phrases"]), fr
        assert fr["es"] in leer(r, "data/boletin/%s-es.html" % sem) or fr["es"].replace("&", "&amp;") in leer(r, "data/boletin/%s-es.html" % sem)
    # un dia que no es lunes no reescribe el de esta semana; el lunes si
    marca = os.path.join(r, "data", "boletin", sem + "-es.html")
    with open(marca, "a", encoding="utf-8") as f:
        f.write("<!--marca-->")
    correr(r, "boletin", fecha="2026-12-09")
    assert "<!--marca-->" in leer(r, "data/boletin/%s-es.html" % sem)
    assert res_f(r, "boletin")["detalle"]["creado_hoy"] is False
    correr(r, "boletin", fecha="2026-12-14")        # lunes de la semana siguiente
    d2 = res_f(r, "boletin")
    assert d2["detalle"]["semana"] == "2026-W51" and d2["detalle"]["creado_hoy"] and d2["detalle"]["total_boletines_guardados"] == 4
    correr(r, "boletin", fecha="2026-12-07")        # lunes de la semana 50: se reescribe sin la marca
    assert "<!--marca-->" not in leer(r, "data/boletin/%s-es.html" % sem)


def prueba_enlazado():
    r = copia()
    correr(r, "como_se_dice")           # crea las paginas guides/say y guias/decir en la copia
    antes = {}
    paginas = [os.path.join(c, n) for c in ("guides/say", "guias/decir") for n in sorted(os.listdir(os.path.join(r, c)))
               if n.endswith(".html") and n != "index.html"]
    assert len(paginas) >= 10, paginas
    escribir(r, "guides/say/huerfana.html", leer(r, paginas[0]))        # una pagina que nadie enlaza
    correr(r, "enlazado")
    d = res(r, "enlazado")
    det = d["detalle"]
    assert d["metrica"]["nombre"] == "enlaces_internos_anadidos" and d["metrica"]["valor"] >= 5 * len(paginas), d
    assert det["huerfanas_antes"] >= 1 and det["huerfanas_despues"] < det["huerfanas_antes"], det
    paginas.append("guides/say/huerfana.html")
    primera = {}
    for rel in paginas:
        t = leer(r, rel)
        assert t.count("<!-- enlazado -->") == 1 and t.count("<!-- /enlazado -->") == 1, rel
        html_ok(t)
        bloque = t.split("<!-- enlazado -->")[1].split("<!-- /enlazado -->")[0]
        hrefs = re.findall(r'href="([^"]+)"', bloque)
        assert 4 <= len(hrefs) <= 5, (rel, hrefs)
        for hr in hrefs:
            destino = os.path.normpath(os.path.join(os.path.dirname(os.path.join(r, rel)), hr))
            assert os.path.isfile(destino), (rel, hr)
        primera[rel] = t
    correr(r, "enlazado")              # idempotente: el bloque se reemplaza, no se duplica
    for rel in paginas:
        assert leer(r, rel) == primera[rel], rel
    assert res(r, "enlazado")["detalle"]["huerfanas_despues"] == 0


def prueba_huecos():
    r = copia()
    correr(r, "huecos")
    d = res(r, "huecos")
    assert d["metrica"]["nombre"] == "huecos" and d["detalle"]["idiomas"] == 15
    # un idioma con menos verbos y una pronunciacion vacia sale en la lista
    lj = json.loads(leer(r, "lang_fr.json"))
    lj["verbs"] = lj["verbs"][:5]
    lj["phrases"][0]["pron"] = ""
    escribir(r, "lang_fr.json", json.dumps(lj, ensure_ascii=False))
    correr(r, "huecos")
    d = res(r, "huecos")
    assert "fr" in d["detalle"]["por_apartado"]["verbs"] and "fr" in d["detalle"]["por_apartado"]["pron_vacias"], d["detalle"]["por_apartado"]
    assert d["metrica"]["valor"] == sum(len(v) for v in d["detalle"]["por_apartado"].values()) >= 2


def prueba_revision_tecnica():
    r = copia()
    for c in ("guides/say", "guias/decir"):        # el sitemap real lista estas paginas: se dejan como estan en el repositorio
        shutil.copytree(os.path.join(AQUI, c), os.path.join(r, c), dirs_exist_ok=True)
    correr(r, "revision_tecnica")
    d = res(r, "revision_tecnica")
    assert d["metrica"]["nombre"] == "comprobaciones_ok" and d["ok"] and d["metrica"]["valor"] == d["detalle"]["total"], d["detalle"]["fallos"]
    assert "404.html" in d["detalle"]["creados"] and os.path.isfile(os.path.join(r, "404.html"))
    t404 = leer(r, "404.html")
    html_ok(t404)
    assert 'href="/' in t404 and "Page not found" in t404 and "no existe" in t404
    # robots.txt que falta se crea con la linea Sitemap
    os.remove(os.path.join(r, "robots.txt"))
    correr(r, "revision_tecnica")
    rb = leer(r, "robots.txt")
    assert "Allow: /" in rb and "Sitemap: https://linguaturbo.com/sitemap.xml" in rb
    assert "robots.txt" in res(r, "revision_tecnica")["detalle"]["creados"]
    # fallos detectados
    escribir(r, "CNAME", "otro.com\n")
    escribir(r, "manifest.json", "{ no es json")
    sm = leer(r, "sitemap.xml").replace("</urlset>", "<url><loc>https://linguaturbo.com/no-existe-nada.html</loc></url></urlset>")
    escribir(r, "sitemap.xml", sm)
    correr(r, "revision_tecnica")
    d = res(r, "revision_tecnica")
    nombres = " | ".join(f["comprobacion"] for f in d["detalle"]["fallos"])
    assert not d["ok"] and "CNAME" in nombres and "manifest" in nombres and "sitemap.xml sin URLs" in nombres, nombres
    escribir(r, "sitemap.xml", "<urlset><url><loc>x</url>")
    correr(r, "revision_tecnica")
    assert "bien formado" in " | ".join(f["comprobacion"] for f in res(r, "revision_tecnica")["detalle"]["fallos"])


def prueba_feed():
    r = copia()
    # fechas distintas por archivo (la copia no tiene git: se usa la fecha del archivo)
    paginas = []
    for c in ("guides", "guias"):
        for base_, _, fs in os.walk(os.path.join(r, c)):
            for n in fs:
                if n.endswith(".html") and n != "index.html":
                    paginas.append(os.path.join(base_, n))
    paginas.sort()
    for i, p in enumerate(paginas):
        os.utime(p, (1700000000 + i * 1000, 1700000000 + i * 1000))
    correr(r, "feed")
    d = res(r, "feed")
    assert d["metrica"]["nombre"] == "entradas" and d["metrica"]["valor"] == 30 and d["ok"], d
    ns = "{http://www.w3.org/2005/Atom}"
    raiz = ET.parse(os.path.join(r, "feed.xml")).getroot()
    assert raiz.tag == ns + "feed"
    entradas = raiz.findall(ns + "entry")
    assert len(entradas) == 30
    upd = [e.find(ns + "updated").text for e in entradas]
    assert upd == sorted(upd, reverse=True)
    ultima = os.path.relpath(paginas[-1], r).replace(os.sep, "/")
    assert entradas[0].find(ns + "link").get("href") == "https://linguaturbo.com/" + ultima, entradas[0].find(ns + "link").get("href")
    for e in entradas:
        assert e.find(ns + "title").text and e.find(ns + "id").text.startswith("https://linguaturbo.com/")
    for rel in ("guides/index.html", "guias/index.html"):
        t = leer(r, rel)
        assert t.count('rel="alternate" type="application/atom+xml"') == 1 and "feed.xml" in t, rel
    correr(r, "feed")        # sin duplicar el enlace
    assert leer(r, "guides/index.html").count("application/atom+xml") == 1
    # guias_busqueda.py tambien lo pone al regenerar las portadas
    sys.path.insert(0, AQUI)
    import guias_busqueda as gb
    h1 = gb.pagina("en", "guides/index.html", "t", "d", "h", "", [])
    assert "application/atom+xml" in h1 and "application/atom+xml" not in gb.pagina("en", "guides/x.html", "t", "d", "h", "", [])


def prueba_pin():
    r = copia()
    correr(r, "pin_diario")
    d = res(r, "pin_diario")
    assert d["metrica"]["valor"] == 1 and d["ok"], d
    from PIL import Image
    png = os.path.join(r, "img", "pin", FECHA + ".png")
    with Image.open(png) as im:
        assert im.size == (1000, 1500) and im.format == "PNG"
        im = im.convert("RGB")
        fondo = im.getpixel((20, 700))
        assert im.getpixel((500, 190)) != fondo, "no se ve el logo"           # centro del logo
        assert len(im.crop((100, 650, 900, 850)).getcolors(maxcolors=100000)) > 20, "no se ve la frase"
    ini = dt.date.fromisoformat(FECHA)
    for i in range(1, 20):
        correr(r, "pin_diario", fecha=str(ini + dt.timedelta(days=i)))
    fotos = sorted(os.listdir(os.path.join(r, "img", "pin")))
    assert len(fotos) == 14 and fotos[-1] == str(ini + dt.timedelta(days=19)) + ".png", fotos


def prueba_og():
    r = copia()
    correr(r, "og_idiomas")
    d = res(r, "og_idiomas")
    assert d["metrica"]["valor"] == 15 and d["ok"] and d["detalle"]["paginas_con_og_propia"] == 15, d["detalle"]
    from PIL import Image
    for c in ("en", "es", "ja", "ar", "hi"):
        with Image.open(os.path.join(r, "img", "og", c + ".png")) as im:
            assert im.size == (1200, 630), c
    assert 'content="https://linguaturbo.com/img/og/ja.png"' in leer(r, "japones.html")
    # solo regenera las que faltan
    antes = os.path.getmtime(os.path.join(r, "img", "og", "en.png"))
    os.remove(os.path.join(r, "img", "og", "fr.png"))
    correr(r, "og_idiomas")
    d = res(r, "og_idiomas")
    assert d["detalle"]["creadas_hoy"] == ["fr"] and len(d["detalle"]["ya_existian"]) == 14, d["detalle"]
    assert os.path.getmtime(os.path.join(r, "img", "og", "en.png")) == antes
    # motor.py: la pagina de idioma usa la og propia si existe y la de siempre si no
    sys.path.insert(0, AQUI)
    import motor
    guardado = motor.AQUI
    try:
        motor.AQUI = r
        lj = json.loads(leer(r, "lang_de.json"))
        motor.IDIOMAS_ACT.clear()
        motor.IDIOMAS_ACT["de"] = lj
        assert 'property="og:image" content="https://linguaturbo.com/img/og/de.png"' in motor.pagina_idioma("de", lj)
        os.remove(os.path.join(r, "img", "og", "de.png"))
        assert 'property="og:image" content="https://linguaturbo.com/og.png"' in motor.pagina_idioma("de", lj)
    finally:
        motor.AQUI = guardado
    # sin tipografia de emojis tambien funciona (insignia con el codigo del idioma)
    import importlib
    os.environ["MOTORES_RAIZ"] = r
    os.environ["MOTORES_FECHA"] = FECHA
    if "motores_extra" in sys.modules:
        del sys.modules["motores_extra"]
    if "motores_extra2" in sys.modules:
        del sys.modules["motores_extra2"]
    m2 = importlib.import_module("motores_extra2")
    m2._fuente_emoji = lambda ImageFont: None
    destino = os.path.join(r, "img", "og", "prueba.png")
    assert m2.dibujar_og(destino, "ko", json.loads(leer(r, "lang_ko.json"))) is False and os.path.isfile(destino)


def prueba_duplicados():
    r = copia()
    correr(r, "duplicados")
    base_n = res(r, "duplicados")["metrica"]["valor"]
    pag = lambda t, d: '<html lang="es"><head><title>%s</title><meta name="description" content="%s"></head><body><h1>x</h1></body></html>' % (t, d)  # noqa: E731
    escribir(r, "guias/rep1.html", pag("Cómo aprender italiano rápido en casa", "Una descripción única número uno que nadie más tiene en la web de prueba."))
    escribir(r, "guias/rep2.html", pag("COMO APRENDER ITALIANO, RAPIDO EN CASA!", "Otra descripción totalmente distinta para esta página de prueba dos."))
    escribir(r, "guias/rep3.html", pag("Guía de la prueba casi igual número uno de la serie larga", "Texto raro de descripción casi igual numero uno de la serie de pruebas largas."))
    escribir(r, "guias/rep4.html", pag("Guía de la pruebas casi igual número uno de la serie larga", "Texto raro de descripción casi igual numero uno de la series de pruebas largas."))
    correr(r, "duplicados")
    d = res(r, "duplicados")
    assert d["metrica"]["nombre"] == "grupos_de_duplicados" and d["metrica"]["valor"] >= base_n + 3, (base_n, d["metrica"])
    grupos = d["detalle"]["grupos"]
    assert any(g["clase"] == "igual" and g["tipo"] == "titulo" and set(g["paginas"]) == {"guias/rep1.html", "guias/rep2.html"} for g in grupos), grupos[:3]
    assert any(g["clase"] == "casi igual" and g["tipo"] == "titulo" and set(g["paginas"]) == {"guias/rep3.html", "guias/rep4.html"} for g in grupos)
    assert any(g["clase"] == "casi igual" and g["tipo"] == "descripcion" and set(g["paginas"]) == {"guias/rep3.html", "guias/rep4.html"} for g in grupos)


def prueba_claves():
    r = tempfile.mkdtemp(prefix="li-test-")
    escribir(r, "app.js", 'const T = {\n es:{a:"1",b:"x, {y}",c:`t ${1+1} {`,"d-e":"z", f:["a","b"], g:function(){return "}"}},\n'
                          ' en:{a:"1",b:"x",c:"t",f:[]}\n};\nconst otro = {es:{zzz:1}};\n')
    escribir(r, "turbo.js", 'Object.assign(T.en, {"d-e":"z", g:1, h:"solo en"});\nObject.assign(T.es, {i:"si", j:{k:1}});\n'
                            'T.es.chips = ["a"]; T.en.chips = ["b"]; T.en.extra = "e"; if (T.es.a == 1) {}\n')
    correr(r, "claves_traduccion")
    d = res(r, "claves_traduccion")
    det = d["detalle"]
    assert det["faltan_en_ingles"] == ["i", "j"], det
    assert det["faltan_en_espanol"] == ["extra", "h"], det
    assert d["metrica"]["nombre"] == "claves_que_faltan" and d["metrica"]["valor"] == 4 and not d["ok"]
    if det["node"].get("disponible"):
        assert det["node"]["trozos_evaluados"] >= 3 and not det["node"]["difieren_del_analisis_de_texto"], det["node"]
    # en el repositorio real: el motor funciona y deja un numero
    r2 = copia()
    correr(r2, "claves_traduccion")
    d2 = res(r2, "claves_traduccion")
    assert isinstance(d2["metrica"]["valor"], int) and d2["detalle"]["claves_es"] > 100, d2["detalle"]
    shutil.rmtree(r, ignore_errors=True)


def prueba_tamano():
    r = copia()
    os.environ["MOTORES_PRESUPUESTO_MB"] = "100"
    try:
        correr(r, "tamano_repo")
        d = res_f(r, "tamano_repo")
        det = d["detalle"]
        assert d["metrica"]["nombre"] == "mb_totales" and d["metrica"]["valor"] > 1 and d["ok"], d
        assert set(det["carpetas_mb"]) >= {"audios", "img", "guides", "guias", "data"}, det["carpetas_mb"]
        assert det["crecimiento_mb_por_dia"] is None and len(det["historial"]) == 1
        with open(os.path.join(r, "audios", "relleno.bin"), "wb") as f:           # +5 MB en un dia
            f.write(b"0" * 5 * 1048576)
        correr(r, "tamano_repo", fecha="2026-12-09")
        d = res_f(r, "tamano_repo")
        det = d["detalle"]
        assert 4.5 < det["crecimiento_mb_por_dia"] < 5.5, det["crecimiento_mb_por_dia"]
        assert isinstance(det["dias_hasta_el_limite"], int) and det["dias_hasta_el_limite"] < 90 and det["aviso"] and not d["ok"], det
        # presupuesto holgado: sin aviso
        os.environ["MOTORES_PRESUPUESTO_MB"] = "800"
        correr(r, "tamano_repo", fecha="2026-12-09")
        d = res_f(r, "tamano_repo")
        assert d["detalle"]["dias_hasta_el_limite"] > 90 and d["ok"] and len(d["detalle"]["historial"]) == 2
    finally:
        os.environ.pop("MOTORES_PRESUPUESTO_MB", None)


def prueba_registro():
    """Los 10 estan en motores_extra.py, en el catalogo y en el bucle del workflow."""
    sys.path.insert(0, AQUI)
    os.environ.pop("MOTORES_RAIZ", None)
    import importlib
    for n in ("motores_extra", "motores_extra2"):
        sys.modules.pop(n, None)
    me = importlib.import_module("motores_extra")
    esperados = ["boletin", "enlazado", "huecos", "revision_tecnica", "feed", "pin_diario", "og_idiomas", "duplicados",
                 "claves_traduccion", "tamano_repo"]
    assert sorted(me.MOTORES_LOTE2) == sorted(esperados) and me.MOTORES[-1] == "resumen" and len(me.MOTORES) == 44
    assert set(esperados) <= set(me._todas_las_funciones())
    cat = open(os.path.join(AQUI, "MOTORES.md"), encoding="utf-8").read()
    wf = open(os.path.join(AQUI, ".github", "workflows", "motores-extra.yml"), encoding="utf-8").read()
    for n in esperados:
        assert "`%s`" % n in cat, n
        assert re.search(r"\b%s\b" % n, wf), n
    assert wf.index("test_motores_extra.py") < wf.index("Ejecutar los 44 motores")
    assert "test_motores_extra2.py" in wf
    total = re.search(r"Total de motores:\s*\*\*(\d+)\*\*", cat)
    assert total and int(total.group(1)) == 70


PRUEBAS = [prueba_boletin, prueba_enlazado, prueba_huecos, prueba_revision_tecnica, prueba_feed, prueba_pin, prueba_og,
           prueba_duplicados, prueba_claves, prueba_tamano, prueba_registro]

if __name__ == "__main__":
    malas = 0
    for f in PRUEBAS:
        try:
            f()
            print("OK   ", f.__name__)
        except Exception:
            import traceback
            malas += 1
            print("FALLA", f.__name__)
            traceback.print_exc()
    for d in [x for x in os.listdir(tempfile.gettempdir()) if x.startswith("li-test-")]:
        shutil.rmtree(os.path.join(tempfile.gettempdir(), d), ignore_errors=True)
    print("Pruebas lote 2: %d correctas, %d con fallo" % (len(PRUEBAS) - malas, malas))
    sys.exit(1 if malas else 0)
