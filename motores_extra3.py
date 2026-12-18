# -*- coding: utf-8 -*-
"""LinguaTurbo - Motores extra (lote 3): 10 motores mas, reutilizando las utilidades de motores_extra.py y motores_extra2.py.

Uso:  python3 motores_extra.py <motor> [--seco]      (se registran solos en motores_extra.py)

Motores: paginas_verbos, paginas_estructuras, paginas_numeros, comparativas_examenes, tarjetas_repaso,
         guion_video, video_diario, sitemap_imagenes, hreflang_pares, tipos_schema.

Igual que los lotes 1 y 2: cada motor guarda data/motores/<nombre>.json con fecha, metrica y detalle.
Todo sale de los archivos del repositorio (lang_*.json, examenes_resumen.json, audios/, img/): no se inventa ningun dato.
No usan internet y no publican nada. Ninguno toca precios, pagos, textos legales ni datos de usuarios.
"""
import csv
import hashlib
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date, timedelta
from html import escape as h
from xml.sax.saxutils import escape as xesc


def _modulo_base():
    """Devuelve el modulo motores_extra ya cargado (aunque se ejecute como script) para compartir ajustes y cache."""
    m = sys.modules.get("motores_extra")
    if m is not None and hasattr(m, "resultado"):
        return m
    principal = sys.modules.get("__main__")
    if principal is not None and hasattr(principal, "resultado") and hasattr(principal, "FUNCIONES"):
        return principal
    aqui = os.path.dirname(os.path.abspath(__file__))
    if aqui not in sys.path:
        sys.path.insert(0, aqui)
    import motores_extra
    return motores_extra


M = _modulo_base()
if M.AQUI not in sys.path:
    sys.path.insert(0, M.AQUI)
import motores_extra2 as M2  # noqa: E402  (usa el mismo modulo base)

resultado, leer, escribir, guardar_json, hoy, ruta = M.resultado, M.leer, M.escribir, M.guardar_json, M.hoy, M.ruta
WEB, CODIGOS, SLUG_ES = M.WEB, M.CODIGOS, M2.SLUG_ES
VERSION_TARJETAS = 1


# ------------------------------------------------------------------ utilidades comunes
def _existe(rel):
    return os.path.isfile(ruta(rel))


def _idiomas():
    return M2._idiomas()


def _txt(x):
    return isinstance(x, str) and bool(x.strip())


def _nombre(d, ui):
    return d["name"]["en"] if ui == "en" else d["name"]["es"].lower()


def _carpeta(ui, tipo):
    return {"verbos": ("guides/verbs", "guias/verbos"), "estructuras": ("guides/patterns", "guias/estructuras"),
            "numeros": ("guides/numbers", "guias/numeros"), "comparar": ("guides/compare", "guias/comparar"),
            "tarjetas": ("guides/flashcards", "guias/tarjetas")}[tipo][0 if ui == "en" else 1]


def _tabla(filas, cab):
    """Como gb.tabla pero las celdas ya vienen escapadas (permite enlaces)."""
    return '<table class="t"><tr>%s</tr>%s</table>' % ("".join("<th>%s</th>" % h(c) for c in cab),
                                                       "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % x for x in f) for f in filas))


def _enlace_idioma(ui, c, d, raiz):
    """(href, texto) de la pagina del idioma: la guia 'Learn X fast' en ingles o la pagina del idioma en espanol."""
    gb = M._gb()
    if ui == "en":
        rel = "guides/%s.html" % gb.slug_en(d)
        if _existe(rel):
            return raiz + rel, "Learn %s fast" % d["name"]["en"]
    else:
        rel = "%s.html" % SLUG_ES.get(c, "")
        if _existe(rel):
            return raiz + rel, "Aprender %s" % d["name"]["es"].lower()
    return None


def _botones(ui, c, d, raiz, indice="index.html", etiqueta_indice=None):
    en = ui == "en"
    out = ['<a class="btn pri" href="%s?lang=%s#simulacro">%s</a>' % (raiz, ui, "Take the free timed test" if en else "Haz el test gratis con reloj")]
    enl = _enlace_idioma(ui, c, d, raiz) if c else None
    if enl:
        out.append('<a class="btn" href="%s">%s</a>' % (h(enl[0]), h(enl[1])))
    if indice:
        out.append('<a class="btn" href="%s">%s</a>' % (indice, h(etiqueta_indice or ("All pages" if en else "Todas las páginas"))))
    return '<p>%s</p>' % " ".join(out)


def _escribir_si_cambia(rel, texto):
    try:
        if open(ruta(rel), encoding="utf-8").read() == texto:
            return False
    except Exception:
        pass
    escribir(rel, texto)
    return True


def _con_lateral(gb, ui_a_html, fn):
    """Ejecuta fn con el lateral (aside) indicado y deja gb.LATERAL como estaba."""
    guardado = dict(gb.LATERAL)
    try:
        gb.LATERAL.clear()
        gb.LATERAL.update(ui_a_html)
        return fn()
    finally:
        gb.LATERAL.clear()
        gb.LATERAL.update(guardado)


def _pagina(gb, ui, rel, titulo, desc, h1, cuerpo, faqs, alterna, tipo="Article", marca_idioma=None):
    """gb.pagina con la fecha de publicacion en el JSON-LD y una marca <!-- lt-lang --> para el enlazado."""
    extra = {"datePublished": str(hoy()), "dateModified": str(hoy()),
             "author": {"@type": "Organization", "name": "LinguaTurbo", "url": WEB}}
    if marca_idioma:
        cuerpo = "<!-- lt-lang:%s -->" % marca_idioma + cuerpo
    return gb.pagina(ui, rel, titulo, desc, h1, cuerpo, faqs, alterna=alterna, tipo=tipo, raiz="../../", extra=extra)


def _indice(gb, ui, rel, titulo, desc, h1, grupos, alterna):
    """Indice de una carpeta: grupos = [(titulo_grupo, [(href_relativo_a_la_carpeta, texto)])]."""
    cuerpo = ""
    for tg, items in grupos:
        if not items:
            continue
        cuerpo += '<h2 class="sec">%s</h2><div class="items">%s</div>' % (h(tg), "".join(
            '<a class="item" style="color:inherit;display:block" href="%s">%s</a>' % (h(hr), h(tx)) for hr, tx in items))
    return gb.pagina(ui, rel, titulo, desc, h1, cuerpo or "<p>…</p>", [], alterna=alterna, tipo="CollectionPage", raiz="../../",
                     extra={"dateModified": str(hoy())})


def _lateral_para(ui, tipo):
    en = ui == "en"
    enlaces = {"verbos": ("verbs", "guides/verbs/", "Key verbs in 15 languages", "guias/verbos/", "Verbos clave en 15 idiomas"),
               "estructuras": ("patterns", "guides/patterns/", "Grammar patterns in 15 languages", "guias/estructuras/", "Estructuras gramaticales en 15 idiomas"),
               "numeros": ("numbers", "guides/numbers/", "Numbers in 15 languages", "guias/numeros/", "Los números en 15 idiomas"),
               "comparar": ("compare", "guides/compare/", "Compare official exams", "guias/comparar/", "Compara exámenes oficiales"),
               "tarjetas": ("flashcards", "guides/flashcards/", "Free Anki flashcards", "guias/tarjetas/", "Tarjetas Anki gratis")}[tipo]
    href, txt = (enlaces[1], enlaces[2]) if en else (enlaces[3], enlaces[4])
    return '<div class="card"><h3>📑 %s</h3><p><a href="../../%s">%s</a></p></div>' % ("Guides" if en else "Guías", href, h(txt))


# ------------------------------------------------------------------ registro diario (verbos y estructuras)
def _cargar_registro(motor, claves_ruta=("en", "es")):
    prev = (leer("data/motores/%s.json" % motor, {}) or {}).get("detalle", {}) or {}
    registro = [r for r in prev.get("paginas", []) if any(r.get(u) and _existe(r[u]) for u in claves_ruta)]
    pd = prev.get("creadas_en_el_dia") or {}
    ya_hoy = pd.get("n", 0) if pd.get("fecha") == str(hoy()) else 0
    previas = prev.get("nuevas", []) if pd.get("fecha") == str(hoy()) else []
    return registro, ya_hoy, previas


def _slug_unico(base, usadas, clave):
    s = base
    if s in usadas:
        s = base[:-5] + "-" + hashlib.sha1(clave.encode("utf-8")).hexdigest()[:4] + ".html"
    return s


# ================================================================== 47. paginas_verbos
def _slug_significado(texto, maximo=40):
    s = M.slug(texto, maximo)
    s = re.sub(r"^(to-|a-|an-|the-)", "", s) or "verb"
    return s


def rutas_verbo(c, d, v):
    en = es = None
    if c != "en":
        en = "guides/verbs/%s-in-%s.html" % (_slug_significado(v["en"]), M.slug(d["name"]["en"]))
    if c != "es":
        es = "guias/verbos/%s-en-%s.html" % (M.slug(v["es"], 40) or "verbo", M.slug(d["name"]["es"]))
    return en, es


def pagina_verbo(gb, ui, c, d, v, ruta_pag, ruta_alt):
    en = ui == "en"
    raiz = "../../"
    nombre = _nombre(d, ui)
    w, pron = v["w"], ((v.get("pron_en") if en else None) or v.get("pron") or "").strip()
    sig = v["en"] if en else v["es"]
    otro = v["es"] if en else v["en"]
    ej = v["ex"]
    ej_tr = v.get("ex_en") if en else v.get("ex_es")
    if en:
        titulo = M.ajustar(["{w} in {n}: meaning, examples and pronunciation", "{w} in {n}: meaning, examples & pronunciation",
                            "{w} in {n}: meaning and examples", "{w} in {n}: meaning"], 30, 65, w=w, n=nombre)
        desc = M.ajustar(['"{w}" is a key {n} verb: it means "{m}". See its pronunciation ({p}), an example with translation and more {n} verbs. Free with LinguaTurbo.',
                          '"{w}" is a key {n} verb: "{m}". See an example with translation and more {n} verbs. Free with LinguaTurbo.',
                          '"{w}" in {n} means "{m}". Pronunciation, example and more {n} verbs, free with LinguaTurbo.',
                          '"{w}" in {n}: "{m}". Example and more {n} verbs, free.'], 70, 160, w=w, n=nombre, m=sig, p=pron or "-")
        h1 = "%s in %s: meaning, examples and pronunciation" % (w, nombre)
    else:
        titulo = M.ajustar(["{w} en {n}: significado, ejemplos y pronunciación", "{w} en {n}: significado y ejemplos", "{w} en {n}: significado"],
                           30, 65, w=w, n=nombre)
        desc = M.ajustar(['«{w}» es un verbo clave de {n}: significa «{m}». Mira su pronunciación ({p}), un ejemplo con traducción y más verbos de {n}. Gratis con LinguaTurbo.',
                          '«{w}» es un verbo clave de {n}: «{m}». Mira un ejemplo con traducción y más verbos de {n}. Gratis con LinguaTurbo.',
                          '«{w}» en {n} significa «{m}». Pronunciación, ejemplo y más verbos de {n}, gratis con LinguaTurbo.',
                          '«{w}» en {n}: «{m}». Ejemplo y más verbos de {n}, gratis.'], 70, 160, w=w, n=nombre, m=sig, p=pron or "-")
        h1 = "%s en %s: significado, ejemplos y pronunciación" % (w, nombre)
    audio = M.audio_de(c, w)
    audio_ej = M.audio_de(c, ej)
    cuerpo = '<div class="card"><h2>%s</h2><p style="font-size:2rem;margin:.2em 0"><b lang="%s">%s</b></p>' % ("Meaning" if en else "Significado", c, h(w))
    cuerpo += '<p><b>%s:</b> %s</p>' % ("In English" if en else "En español", h(sig))
    if otro and otro != sig:
        cuerpo += '<p class="muted">%s: %s</p>' % ("In Spanish" if en else "En inglés", h(otro))
    if pron:
        cuerpo += '<p class="muted">%s: %s</p>' % ("Pronunciation (approximate)" if en else "Pronunciación (aproximada)", h(pron))
    if audio:
        cuerpo += '<p><audio controls preload="none" src="%s%s"></audio></p>' % (raiz, h(audio))
    cuerpo += "</div>"
    cuerpo += '<div class="card"><h2>%s</h2><p style="font-size:1.2rem" lang="%s">%s</p>' % ("Example" if en else "Ejemplo", c, h(ej))
    if ej_tr:
        cuerpo += '<p class="muted">%s</p>' % h(ej_tr)
    if audio_ej:
        cuerpo += '<p><audio controls preload="none" src="%s%s"></audio></p>' % (raiz, h(audio_ej))
    cuerpo += "</div>"
    filas = [(h(o["w"]), h(((o.get("pron_en") if en else None) or o.get("pron") or "")), h(o["en"] if en else o["es"])) for o in d["verbs"] if o.get("w") != w]
    cuerpo += '<div class="card"><h2>%s</h2>%s</div>' % (("More %s verbs" % nombre) if en else ("Más verbos de %s" % nombre),
                                                          _tabla(filas, ["Verb", "Say it", "Meaning"] if en else ["Verbo", "Pronunciación", "Significado"]))
    cuerpo += _botones(ui, c, d, raiz, "index.html", "All verbs" if en else "Todos los verbos")
    if en:
        faqs = [('What does "%s" mean in %s?' % (w, nombre), '"%s" is a %s verb that means "%s".' % (w, nombre, sig)),
                ('How do you use "%s" in a sentence?' % w, 'For example: "%s"%s' % (ej, (' (%s)' % ej_tr) if ej_tr else ""))]
        if pron:
            faqs.insert(1, ('How do you pronounce "%s" in %s?' % (w, nombre), "An approximate pronunciation is: %s." % pron))
    else:
        faqs = [("¿Qué significa «%s» en %s?" % (w, nombre), "«%s» es un verbo de %s que significa «%s»." % (w, nombre, sig)),
                ("¿Cómo se usa «%s» en una frase?" % w, "Por ejemplo: «%s»%s" % (ej, (" (%s)" % ej_tr) if ej_tr else ""))]
        if pron:
            faqs.insert(1, ("¿Cómo se pronuncia «%s» en %s?" % (w, nombre), "Una pronunciación aproximada es: %s." % pron))
    return _con_lateral(gb, {ui: _lateral_para(ui, "verbos")},
                        lambda: _pagina(gb, ui, ruta_pag, titulo, desc, h1, cuerpo, faqs, ruta_alt, marca_idioma=c))


def _candidatos_verbos(idiomas):
    mx = max((len(d.get("verbs") or []) for d in idiomas.values()), default=0)
    for i in range(mx):
        for c in CODIGOS:
            d = idiomas.get(c)
            if d and i < len(d.get("verbs") or []):
                v = d["verbs"][i]
                if all(_txt(v.get(k)) for k in ("w", "es", "en", "ex")):
                    yield c, v


def _indices_registro(gb, registro, idiomas, tipo, titulos):
    """Crea el indice EN y ES de una carpeta a partir del registro. titulos[ui] = (titulo, desc, h1, formato_grupo)."""
    creados = []
    for ui in ("en", "es"):
        en = ui == "en"
        carpeta = _carpeta(ui, tipo)
        grupos = {}
        for r in registro:
            rp = r.get(ui)
            if rp and _existe(rp):
                grupos.setdefault(r["lang"], []).append((rp.rsplit("/", 1)[1], r.get("txt_en" if en else "txt_es") or r["w"]))
        lista = []
        for c in CODIGOS:
            if c in grupos:
                d = idiomas[c]
                lista.append(("%s %s" % (d.get("flag", ""), titulos[ui][3] % _nombre(d, ui)), grupos[c]))
        alt = _carpeta("es" if en else "en", tipo) + "/index.html"
        rel = carpeta + "/index.html"
        t, ds, h1 = titulos[ui][:3]
        _con_lateral(gb, {ui: ""}, lambda: escribir(rel, _indice(gb, ui, rel, t, ds, h1, lista, alt)))
        creados.append(rel)
    return creados


def _pide_refresco(rel, x):
    """True si la página en inglés aún no lleva la pronunciación para angloparlantes de sus datos (así no se reescribe a diario)."""
    p = (x.get("pron_en") or "").strip()
    if not p:
        return False
    try:
        return h(p) not in open(ruta(rel), encoding="utf-8").read()
    except OSError:
        return False


def paginas_verbos():
    maximo = 20
    if "--max" in sys.argv:
        maximo = int(sys.argv[sys.argv.index("--max") + 1])
    gb = M._gb()
    idiomas = {c: d for c, d in _idiomas().items() if d.get("verbs")}
    registro, ya_hoy, previas = _cargar_registro("paginas_verbos")
    cupo = max(0, maximo - ya_hoy)
    hechas = {r["k"] for r in registro}
    usadas = {r[u] for r in registro for u in ("en", "es") if r.get(u)}
    nuevas, pendientes = [], 0
    # las fichas en inglés ya creadas se rehacen con los datos de hoy (p. ej. la pronunciación para angloparlantes)
    for r in registro:
        d = idiomas.get(r.get("lang"))
        v = next((x for x in (d or {}).get("verbs", []) if x.get("w") == r.get("w")), None)
        if v and r.get("en") and _existe(r["en"]) and _pide_refresco(r["en"], v):
            escribir(r["en"], pagina_verbo(gb, "en", r["lang"], d, v, r["en"], r.get("es") if r.get("es") else None))
    for c, v in _candidatos_verbos(idiomas):
        k = "%s:%s" % (c, v["w"])
        if k in hechas:
            continue
        d = idiomas[c]
        r_en, r_es = rutas_verbo(c, d, v)
        if r_en:
            r_en = _slug_unico(r_en, usadas, k)
        if r_es:
            r_es = _slug_unico(r_es, usadas, k)
        n = (1 if r_en else 0) + (1 if r_es else 0)
        if len(nuevas) + n > cupo:
            pendientes += 1
            continue
        alt_en, alt_es = (r_es, r_en) if (r_en and r_es) else (None, None)
        if r_en:
            escribir(r_en, pagina_verbo(gb, "en", c, d, v, r_en, alt_en))
            nuevas.append(r_en)
            usadas.add(r_en)
        if r_es:
            escribir(r_es, pagina_verbo(gb, "es", c, d, v, r_es, alt_es))
            nuevas.append(r_es)
            usadas.add(r_es)
        registro.append({"k": k, "lang": c, "w": v["w"], "en": r_en, "es": r_es,
                         "txt_en": "%s: %s" % (v["w"], v["en"]), "txt_es": "%s: %s" % (v["w"], v["es"])})
        hechas.add(k)
    titulos = {"en": ("Key Verbs in 15 Languages: Meaning, Examples & Pronunciation", "The most useful verbs of French, German, Spanish, Japanese, Chinese and more, with meaning, example sentences and pronunciation. Free with LinguaTurbo.",
                      "Key verbs in 15 languages", "Key %s verbs"),
               "es": ("Verbos clave en 15 idiomas: significado, ejemplos y pronunciación", "Los verbos más útiles de inglés, francés, alemán, japonés, chino y más, con significado, ejemplos y pronunciación. Gratis con LinguaTurbo.",
                      "Verbos clave en 15 idiomas", "Verbos clave de %s")}
    indices = _indices_registro(gb, registro, idiomas, "verbos", titulos)
    todas = sorted({r[u] for r in registro for u in ("en", "es") if r.get(u)})
    en_mapa = M.actualizar_sitemap(todas + [_carpeta("en", "verbos") + "/", _carpeta("es", "verbos") + "/"])
    resultado("paginas_verbos", "paginas_totales", len(todas),
              {"nuevas_hoy": len(nuevas) + ya_hoy, "nuevas_en_esta_ejecucion": len(nuevas), "maximo_por_dia": maximo,
               "creadas_en_el_dia": {"fecha": str(hoy()), "n": len(nuevas) + ya_hoy}, "pendientes_por_crear": pendientes,
               "anadidas_al_sitemap": en_mapa, "nuevas": previas + nuevas, "paginas": registro, "indices": indices})
    return 0


# ================================================================== 48. paginas_estructuras
def rutas_estructura(c, d, p):
    base = M.slug(p["pattern"], 36)
    if len(base) < 4:
        base = M.slug(p["en"], 36) or "pattern"
    base_es = M.slug(p["pattern"], 36)
    if len(base_es) < 4:
        base_es = M.slug(p["es"], 36) or "estructura"
    en = es = None
    if c != "en":
        en = "guides/patterns/%s-in-%s.html" % (base, M.slug(d["name"]["en"]))
    if c != "es":
        es = "guias/estructuras/%s-en-%s.html" % (base_es, M.slug(d["name"]["es"]))
    return en, es


def pagina_estructura(gb, ui, c, d, p, ruta_pag, ruta_alt):
    en = ui == "en"
    raiz = "../../"
    nombre = _nombre(d, ui)
    pat, ex = p["pattern"], p["ex"]
    expl = p["en"] if en else p["es"]
    if en:
        titulo = M.ajustar(['"{p}" in {n}: grammar pattern and examples', '"{p}" in {n}: grammar pattern', '{p} in {n}: pattern'], 30, 65, p=pat, n=nombre)
        desc = M.ajustar(['{e} Example in {n}: {x} Free with LinguaTurbo.', '{e} Example: {x} Free with LinguaTurbo.',
                          '{n} grammar pattern "{p}": how to use it, with a real example. Free with LinguaTurbo.'], 70, 160, e=expl, x=ex, n=nombre, p=pat)
        h1 = '"%s" in %s: grammar pattern and examples' % (pat, nombre)
    else:
        titulo = M.ajustar(["«{p}» en {n}: estructura gramatical y ejemplos", "«{p}» en {n}: estructura gramatical", "{p} en {n}: estructura"], 30, 65, p=pat, n=nombre)
        desc = M.ajustar(["{e} Ejemplo en {n}: {x} Gratis con LinguaTurbo.", "{e} Ejemplo: {x} Gratis con LinguaTurbo.",
                          "Estructura gramatical de {n} «{p}»: cómo se usa, con un ejemplo real. Gratis con LinguaTurbo."], 70, 160, e=expl, x=ex, n=nombre, p=pat)
        h1 = "«%s» en %s: estructura gramatical y ejemplos" % (pat, nombre)
    audio = M.audio_de(c, ex)
    cuerpo = '<div class="card"><h2>%s</h2><p style="font-size:1.6rem;margin:.2em 0"><b lang="%s">%s</b></p><p>%s</p></div>' % (
        "The pattern" if en else "La estructura", c, h(pat), h(expl))
    cuerpo += '<div class="card"><h2>%s</h2><p style="font-size:1.2rem" lang="%s">%s</p>' % ("Example" if en else "Ejemplo", c, h(ex))
    if audio:
        cuerpo += '<p><audio controls preload="none" src="%s%s"></audio></p>' % (raiz, h(audio))
    cuerpo += "</div>"
    filas = [(h(o["pattern"]), h(o["en"] if en else o["es"]), h(o["ex"])) for o in d["patterns"] if o.get("pattern") != pat]
    cuerpo += '<div class="card"><h2>%s</h2>%s</div>' % (("More %s patterns" % nombre) if en else ("Más estructuras de %s" % nombre),
                                                          _tabla(filas, ["Pattern", "How to use it", "Example"] if en else ["Estructura", "Cómo se usa", "Ejemplo"]))
    cuerpo += _botones(ui, c, d, raiz, "index.html", "All patterns" if en else "Todas las estructuras")
    if en:
        faqs = [('How do you use "%s" in %s?' % (pat, nombre), "%s Example: %s" % (expl, ex)),
                ('What is a good example of "%s"?' % pat, ex)]
    else:
        faqs = [("¿Cómo se usa «%s» en %s?" % (pat, nombre), "%s Ejemplo: %s" % (expl, ex)),
                ("¿Cuál es un buen ejemplo de «%s»?" % pat, ex)]
    return _con_lateral(gb, {ui: _lateral_para(ui, "estructuras")},
                        lambda: _pagina(gb, ui, ruta_pag, titulo, desc, h1, cuerpo, faqs, ruta_alt, marca_idioma=c))


def _candidatos_estructuras(idiomas):
    mx = max((len(d.get("patterns") or []) for d in idiomas.values()), default=0)
    for i in range(mx):
        for c in CODIGOS:
            d = idiomas.get(c)
            if d and i < len(d.get("patterns") or []):
                p = d["patterns"][i]
                if all(_txt(p.get(k)) for k in ("pattern", "es", "en", "ex")):
                    yield c, p


def paginas_estructuras():
    maximo = 10
    if "--max" in sys.argv:
        maximo = int(sys.argv[sys.argv.index("--max") + 1])
    gb = M._gb()
    idiomas = {c: d for c, d in _idiomas().items() if d.get("patterns")}
    registro, ya_hoy, previas = _cargar_registro("paginas_estructuras")
    cupo = max(0, maximo - ya_hoy)
    hechas = {r["k"] for r in registro}
    usadas = {r[u] for r in registro for u in ("en", "es") if r.get(u)}
    nuevas, pendientes = [], 0
    for c, p in _candidatos_estructuras(idiomas):
        k = "%s:%s" % (c, p["pattern"])
        if k in hechas:
            continue
        d = idiomas[c]
        r_en, r_es = rutas_estructura(c, d, p)
        if r_en:
            r_en = _slug_unico(r_en, usadas, k)
        if r_es:
            r_es = _slug_unico(r_es, usadas, k)
        n = (1 if r_en else 0) + (1 if r_es else 0)
        if len(nuevas) + n > cupo:
            pendientes += 1
            continue
        alt_en, alt_es = (r_es, r_en) if (r_en and r_es) else (None, None)
        if r_en:
            escribir(r_en, pagina_estructura(gb, "en", c, d, p, r_en, alt_en))
            nuevas.append(r_en)
            usadas.add(r_en)
        if r_es:
            escribir(r_es, pagina_estructura(gb, "es", c, d, p, r_es, alt_es))
            nuevas.append(r_es)
            usadas.add(r_es)
        registro.append({"k": k, "lang": c, "w": p["pattern"], "en": r_en, "es": r_es,
                         "txt_en": p["pattern"], "txt_es": p["pattern"]})
        hechas.add(k)
    titulos = {"en": ("Grammar Patterns in 15 Languages: Structures and Examples", "Key grammar structures of French, German, Spanish, Japanese, Chinese and more, with how to use them and a real example. Free with LinguaTurbo.",
                      "Grammar patterns in 15 languages", "%s grammar patterns"),
               "es": ("Estructuras gramaticales en 15 idiomas: cómo se usan y ejemplos", "Las estructuras clave de inglés, francés, alemán, japonés, chino y más, con cómo se usan y un ejemplo real. Gratis con LinguaTurbo.",
                      "Estructuras gramaticales en 15 idiomas", "Estructuras de %s")}
    indices = _indices_registro(gb, registro, idiomas, "estructuras", titulos)
    todas = sorted({r[u] for r in registro for u in ("en", "es") if r.get(u)})
    en_mapa = M.actualizar_sitemap(todas + [_carpeta("en", "estructuras") + "/", _carpeta("es", "estructuras") + "/"])
    resultado("paginas_estructuras", "paginas_totales", len(todas),
              {"nuevas_hoy": len(nuevas) + ya_hoy, "nuevas_en_esta_ejecucion": len(nuevas), "maximo_por_dia": maximo,
               "creadas_en_el_dia": {"fecha": str(hoy()), "n": len(nuevas) + ya_hoy}, "pendientes_por_crear": pendientes,
               "anadidas_al_sitemap": en_mapa, "nuevas": previas + nuevas, "paginas": registro, "indices": indices})
    return 0


# ================================================================== 49. paginas_numeros
def _separar_numero(x):
    m = re.match(r"^(.*?)\s*\(([^()]+)\)\s*$", str(x).strip())
    return (m.group(1).strip(), m.group(2).strip()) if m else (str(x).strip(), "")


def pagina_numeros(gb, ui, c, d, ruta_pag, ruta_alt):
    en = ui == "en"
    raiz = "../../"
    nombre = _nombre(d, ui)
    nums = [_separar_numero(x) for x in d["numbers"]]
    hay_pron = any(p for _, p in nums)
    if en:
        titulo = M.ajustar(["Numbers in {n}: 1 to 10 with pronunciation", "Numbers in {n}: 1 to 10", "Numbers in {n}"], 30, 65, n=nombre)
        desc = M.ajustar(["Learn the numbers 1 to 10 in {n}: {l}. Free with LinguaTurbo.", "The numbers from 1 to 10 in {n}, with pronunciation. Free with LinguaTurbo.",
                          "Numbers 1 to 10 in {n}. Free with LinguaTurbo, with tests and daily practice."], 70, 160,
                         n=nombre, l=", ".join(w for w, _ in nums[:4]) + "...")
        h1 = "Numbers in %s" % nombre
    else:
        titulo = M.ajustar(["Los números en {n}: del 1 al 10 con pronunciación", "Los números en {n}: del 1 al 10", "Los números en {n}"], 30, 65, n=nombre)
        desc = M.ajustar(["Aprende los números del 1 al 10 en {n}: {l}. Gratis con LinguaTurbo.", "Los números del 1 al 10 en {n}, con pronunciación. Gratis con LinguaTurbo.",
                          "Números del 1 al 10 en {n}. Gratis con LinguaTurbo, con test y práctica diaria."], 70, 160,
                         n=nombre, l=", ".join(w for w, _ in nums[:4]) + "...")
        h1 = "Los números en %s" % nombre
    filas = []
    for i, (w, p) in enumerate(nums, 1):
        fila = [str(i), '<b lang="%s">%s</b>' % (c, h(w))]
        if hay_pron:
            fila.append(h(p))
        filas.append(fila)
    cab = ["#", "Number" if en else "Número"] + (["Say it" if en else "Pronunciación"] if hay_pron else [])
    cuerpo = '<div class="card"><h2>%s</h2>%s</div>' % ("1 to 10" if en else "Del 1 al 10", _tabla(filas, cab))
    cuerpo += _botones(ui, c, d, raiz, "index.html", "All languages" if en else "Todos los idiomas")
    todo = ", ".join("%d = %s%s" % (i, w, (" (%s)" % p) if p else "") for i, (w, p) in enumerate(nums, 1))
    if en:
        faqs = [("How do you count from 1 to 10 in %s?" % nombre, todo + "."),
                ("How do you say 5 in %s?" % nombre, "5 in %s is %s%s." % (nombre, nums[4][0], (" (%s)" % nums[4][1]) if nums[4][1] else ""))]
    else:
        faqs = [("¿Cómo se cuenta del 1 al 10 en %s?" % nombre, todo + "."),
                ("¿Cómo se dice 5 en %s?" % nombre, "5 en %s es %s%s." % (nombre, nums[4][0], (" (%s)" % nums[4][1]) if nums[4][1] else ""))]
    return _con_lateral(gb, {ui: _lateral_para(ui, "numeros")},
                        lambda: _pagina(gb, ui, ruta_pag, titulo, desc, h1, cuerpo, faqs, ruta_alt, marca_idioma=c))


def paginas_numeros():
    gb = M._gb()
    idiomas = {c: d for c, d in _idiomas().items() if isinstance(d.get("numbers"), list) and len(d["numbers"]) >= 5}
    registro = {}
    nuevas, existentes = [], []
    for c, d in idiomas.items():
        r_en = "guides/numbers/numbers-in-%s.html" % M.slug(d["name"]["en"]) if c != "en" else None
        r_es = "guias/numeros/los-numeros-en-%s.html" % M.slug(d["name"]["es"]) if c != "es" else None
        alt_en, alt_es = (r_es, r_en) if (r_en and r_es) else (None, None)
        for ui, r, alt in (("en", r_en, alt_en), ("es", r_es, alt_es)):
            if not r:
                continue
            if _existe(r):
                existentes.append(r)
            else:
                escribir(r, pagina_numeros(gb, ui, c, d, r, alt))
                nuevas.append(r)
        registro[c] = {"en": r_en, "es": r_es}
    titulos = {"en": ("Numbers in 15 Languages: 1 to 10 with Pronunciation", "The numbers from 1 to 10 in French, German, Spanish, Japanese, Chinese and more, with pronunciation. Free with LinguaTurbo.",
                      "Numbers in 15 languages"),
               "es": ("Los números en 15 idiomas: del 1 al 10 con pronunciación", "Los números del 1 al 10 en inglés, francés, alemán, japonés, chino y más, con pronunciación. Gratis con LinguaTurbo.",
                      "Los números en 15 idiomas")}
    indices = []
    for ui in ("en", "es"):
        items = [(registro[c][ui].rsplit("/", 1)[1], "%s %s" % (idiomas[c].get("flag", ""), ("Numbers in %s" % idiomas[c]["name"]["en"]) if ui == "en"
                                                              else ("Los números en %s" % idiomas[c]["name"]["es"].lower())))
                 for c in CODIGOS if c in registro and registro[c][ui] and _existe(registro[c][ui])]
        rel = _carpeta(ui, "numeros") + "/index.html"
        alt = _carpeta("es" if ui == "en" else "en", "numeros") + "/index.html"
        _con_lateral(gb, {ui: ""}, lambda: escribir(rel, _indice(gb, ui, rel, titulos[ui][0], titulos[ui][1], titulos[ui][2],
                                                                  [(("Pick a language" if ui == "en" else "Elige un idioma"), items)], alt)))
        indices.append(rel)
    todas = sorted({v for r in registro.values() for v in (r["en"], r["es"]) if v and _existe(v)})
    en_mapa = M.actualizar_sitemap(todas + [_carpeta("en", "numeros") + "/", _carpeta("es", "numeros") + "/"])
    resultado("paginas_numeros", "paginas_totales", len(todas),
              {"nuevas": nuevas, "nuevas_en_esta_ejecucion": len(nuevas), "ya_existian": len(existentes),
               "idiomas": len(registro), "sin_pagina_en_el_mismo_idioma": ["en (versión EN)", "es (versión ES)"],
               "anadidas_al_sitemap": en_mapa, "paginas": registro, "indices": indices})
    return 0


# ================================================================== 50. comparativas_examenes
def _nombre_examen(e, ui):
    if ui == "en":
        return M._gb().EN_NOMBRE.get(e["id"], e["nombre"])
    return e["nombre"]


def _org_examen(e, ui):
    return M._gb().EN_ORG.get(e["id"], e.get("organismo", "")) if ui == "en" else e.get("organismo", "")


def pagina_comparativa(gb, ui, a, b, ruta_pag, ruta_alt):
    en = ui == "en"
    raiz = "../../"
    P = lambda o: (o or {}).get(ui, "") if isinstance(o, dict) else ""  # noqa: E731
    na, nb = _nombre_examen(a, ui), _nombre_examen(b, ui)
    idioma = _idiomas().get(a["idioma"], {})
    nombre_idioma = _nombre(idioma, ui) if idioma else a["idioma"]
    if en:
        titulo = M.ajustar(["{a} vs {b}: Differences, Format & Which to Take", "{a} vs {b}: Differences and Format", "{a} vs {b}: Differences", "{a} vs {b}"],
                           30, 65, a=na, b=nb)
        desc = M.ajustar(["{a} vs {b}: duration, parts, scoring, level and who each one is for, with the official sources. A free {n} exam comparison by LinguaTurbo.",
                          "{a} vs {b}: duration, parts, scoring and level, with official sources. Free {n} exam comparison.",
                          "{a} vs {b}: duration, parts and scoring. Free {n} exam comparison."], 70, 160, a=na, b=nb, n=nombre_idioma)
        h1 = "%s vs %s" % (na, nb)
    else:
        titulo = M.ajustar(["{a} vs {b}: diferencias, formato y cuál elegir", "{a} vs {b}: diferencias y formato", "{a} vs {b}: diferencias", "{a} vs {b}"],
                           30, 65, a=na, b=nb)
        desc = M.ajustar(["{a} vs {b}: duración, partes, puntuación, nivel y para quién es cada uno, con sus fuentes oficiales. Comparativa gratis de exámenes de {n} de LinguaTurbo.",
                          "{a} vs {b}: duración, partes, puntuación y nivel, con fuentes oficiales. Comparativa gratis de exámenes de {n}.",
                          "{a} vs {b}: duración, partes y puntuación. Comparativa gratis de exámenes de {n}."], 70, 160, a=na, b=nb, n=nombre_idioma)
        h1 = "%s vs %s" % (na, nb)

    def partes(e):
        out = []
        for p in e.get("partes", []):
            out.append("%s%s" % (P(p.get("nombre")), (" (%s)" % ((("%g%%" % p["peso"]).replace(".", ",")) if not en else ("%g%%" % p["peso"]))) if p.get("peso") else ""))
        return ", ".join(out) or "—"

    def dur(e):
        return ("%d min" % e["duracion_min"]) if e.get("duracion_min") else "—"

    def reg(e):
        return ", ".join(e.get("region") or []) or "—"
    et = {"org": "Body" if en else "Organismo", "niv": "Level" if en else "Nivel", "reg": "Regions" if en else "Regiones",
          "dur": "Duration" if en else "Duración", "pun": "Scoring" if en else "Puntuación", "par": "Parts (official weight)" if en else "Partes (peso oficial)",
          "para": "Who needs it" if en else "Para quién", "fte": "Official source" if en else "Fuente oficial"}
    filas = [(et["org"], h(_org_examen(a, ui)), h(_org_examen(b, ui))), (et["niv"], h(str(a.get("nivel") or "—")), h(str(b.get("nivel") or "—"))),
             (et["reg"], h(reg(a)), h(reg(b))), (et["dur"], dur(a), dur(b)),
             (et["pun"], h(P(a.get("puntuacion"))), h(P(b.get("puntuacion")))), (et["par"], h(partes(a)), h(partes(b))),
             (et["para"], h(P(a.get("para_quien"))), h(P(b.get("para_quien")))),
             (et["fte"], '<a href="%s" rel="noopener">%s</a>' % (h(a.get("url", "")), h(_org_examen(a, ui))),
              '<a href="%s" rel="noopener">%s</a>' % (h(b.get("url", "")), h(_org_examen(b, ui))))]
    cuerpo = '<div class="card"><h2>%s</h2>%s</div>' % ("Side by side" if en else "Comparación", _tabla([[h(f[0])] + [f[1], f[2]] for f in filas], ["", na, nb]))
    carpeta_g = "guides/" if en else "guias/"
    cuerpo += '<p><a class="btn" href="%s%s%s.html">%s</a> <a class="btn" href="%s%s%s.html">%s</a></p>' % (
        raiz, carpeta_g, a["id"], h(("Full guide: %s" if en else "Guía completa: %s") % na), raiz, carpeta_g, b["id"], h(("Full guide: %s" if en else "Guía completa: %s") % nb))
    cuerpo += _botones(ui, a["idioma"], idioma, raiz, "index.html", "All comparisons" if en else "Todas las comparativas") if idioma else ""
    faqs = []
    if a.get("duracion_min") and b.get("duracion_min"):
        dif = abs(a["duracion_min"] - b["duracion_min"])
        corto, largo = (na, nb) if a["duracion_min"] < b["duracion_min"] else (nb, na)
        if dif:
            r = ("%s lasts %d min and %s lasts %d min: %s is %d minutes shorter." % (na, a["duracion_min"], nb, b["duracion_min"], corto, dif)) if en else \
                ("%s dura %d min y %s dura %d min: %s es %d minutos más corto." % (na, a["duracion_min"], nb, b["duracion_min"], corto, dif))
        else:
            r = ("Both last %d minutes." if en else "Los dos duran %d minutos.") % a["duracion_min"]
        faqs.append((("How long is %s compared with %s?" if en else "¿Cuánto dura %s comparado con %s?") % (na, nb), r))
    faqs.append((("Who organizes %s and %s?" if en else "¿Quién organiza %s y %s?") % (na, nb),
                 ("%s: %s. %s: %s." if en else "%s: %s. %s: %s.") % (na, _org_examen(a, ui), nb, _org_examen(b, ui))))
    if P(a.get("puntuacion")) and P(b.get("puntuacion")):
        faqs.append((("How are %s and %s scored?" if en else "¿Cómo se puntúan %s y %s?") % (na, nb), "%s: %s %s: %s" % (na, P(a["puntuacion"]), nb, P(b["puntuacion"]))))
    faqs.append((("Which one should I take, %s or %s?" if en else "¿Cuál me conviene, %s o %s?") % (na, nb),
                 ("It depends on what the institution you apply to accepts. Compare the format above and check the official sources: %s and %s." if en
                  else "Depende de lo que acepte la institución a la que te presentas. Compara el formato de arriba y mira las fuentes oficiales: %s y %s.") % (a.get("url", ""), b.get("url", ""))))
    return _con_lateral(gb, {ui: _lateral_para(ui, "comparar")},
                        lambda: _pagina(gb, ui, ruta_pag, titulo, desc, h1, cuerpo, faqs, ruta_alt, marca_idioma=a["idioma"]))


def comparativas_examenes():
    gb = M._gb()
    examenes = (leer("examenes_resumen.json", {}) or {}).get("examenes", [])
    por_idioma = {}
    for e in examenes:
        if e.get("id") and e.get("idioma") and e.get("nombre"):
            por_idioma.setdefault(e["idioma"], []).append(e)
    # parejas que ya tienen su pagina hecha a mano (guias_busqueda.py)
    ya_hechas = {frozenset(("ielts-academic", "toefl-ibt")): ("guides/ielts-vs-toefl.html", "guias/ielts-o-toefl.html")}
    paginas, nuevas, existentes = [], [], []
    for c, lista in por_idioma.items():
        for i in range(len(lista)):
            for j in range(i + 1, len(lista)):
                a, b = lista[i], lista[j]
                par = frozenset((a["id"], b["id"]))
                if par in ya_hechas and all(_existe(x) for x in ya_hechas[par]):
                    r_en, r_es = ya_hechas[par]
                    paginas.append({"a": a["id"], "b": b["id"], "idioma": c, "en": r_en, "es": r_es, "origen": "guias_busqueda.py"})
                    existentes.append(r_en)
                    continue
                r_en = "guides/compare/%s-vs-%s.html" % (a["id"], b["id"])
                r_es = "guias/comparar/%s-vs-%s.html" % (a["id"], b["id"])
                for ui, r, alt in (("en", r_en, r_es), ("es", r_es, r_en)):
                    if _existe(r):
                        existentes.append(r)
                    else:
                        escribir(r, pagina_comparativa(gb, ui, a, b, r, alt))
                        nuevas.append(r)
                paginas.append({"a": a["id"], "b": b["id"], "idioma": c, "en": r_en, "es": r_es, "origen": "comparativas_examenes"})
    idiomas = _idiomas()
    titulos = {"en": ("Official Exam Comparisons: Which One Should You Take?", "Side-by-side comparisons of official language exams of the same language: format, duration, scoring and level, with official sources. Free with LinguaTurbo.",
                      "Compare official language exams"),
               "es": ("Comparativas de exámenes oficiales: ¿cuál te conviene?", "Comparativas de exámenes oficiales de un mismo idioma: formato, duración, puntuación y nivel, con fuentes oficiales. Gratis con LinguaTurbo.",
                      "Compara exámenes oficiales de idiomas")}
    indices = []
    for ui in ("en", "es"):
        grupos = []
        for c in CODIGOS:
            items = []
            for r in paginas:
                if r["idioma"] == c:
                    ea = next(e for e in examenes if e["id"] == r["a"])
                    eb = next(e for e in examenes if e["id"] == r["b"])
                    rel = r[ui]
                    href = ("../../" + rel) if not rel.startswith(_carpeta(ui, "comparar")) else rel.rsplit("/", 1)[1]
                    items.append((href, "%s vs %s" % (_nombre_examen(ea, ui), _nombre_examen(eb, ui))))
            if items and c in idiomas:
                grupos.append(("%s %s" % (idiomas[c].get("flag", ""), (("%s exams" % idiomas[c]["name"]["en"]) if ui == "en" else ("Exámenes de %s" % idiomas[c]["name"]["es"].lower()))), items))
        rel = _carpeta(ui, "comparar") + "/index.html"
        alt = _carpeta("es" if ui == "en" else "en", "comparar") + "/index.html"
        _con_lateral(gb, {ui: ""}, lambda: escribir(rel, _indice(gb, ui, rel, titulos[ui][0], titulos[ui][1], titulos[ui][2], grupos, alt)))
        indices.append(rel)
    todas = sorted({r[u] for r in paginas for u in ("en", "es") if _existe(r[u])})
    en_mapa = M.actualizar_sitemap(todas + [_carpeta("en", "comparar") + "/", _carpeta("es", "comparar") + "/"])
    resultado("comparativas_examenes", "comparativas_totales", len(paginas),
              {"paginas_html": len(todas), "nuevas": nuevas, "nuevas_en_esta_ejecucion": len(nuevas), "ya_existian": len(existentes),
               "regla": "solo entre exámenes del mismo idioma de examenes_resumen.json; ielts-vs-toefl ya existía y no se duplica",
               "anadidas_al_sitemap": en_mapa, "comparativas": paginas, "indices": indices})
    return 0


# ================================================================== 51. tarjetas_repaso
def _huella_idioma(d):
    base = json.dumps([d.get("name"), d.get("verbs"), d.get("phrases"), d.get("patterns"), VERSION_TARJETAS], ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(base.encode("utf-8")).hexdigest()[:16]


def _he(x):
    return h(str(x), quote=False)


def _filas_tarjetas(c, d, ui):
    en = ui == "en"
    et = "verb" if en else "verbo"
    etp = "phrase" if en else "frase"
    ete = "pattern" if en else "estructura"
    filas = []
    for v in d.get("verbs") or []:
        if not (_txt(v.get("w")) and _txt(v.get("en" if en else "es"))):
            continue
        partes = [_he(v["en"] if en else v["es"])]
        if _txt(v.get("pron")):
            partes.append("[%s]" % _he(v["pron"]))
        if _txt(v.get("ex")):
            partes.append(_he(v["ex"]))
            tr = v.get("ex_en" if en else "ex_es")
            if _txt(tr):
                partes.append("<i>%s</i>" % _he(tr))
        filas.append((_he(v["w"]), "<br>".join(partes), "linguaturbo %s %s" % (c, et)))
    for p in d.get("phrases") or []:
        if not (_txt(p.get("w")) and _txt(p.get("en" if en else "es"))):
            continue
        partes = [_he(p["en"] if en else p["es"])]
        if _txt(p.get("pron")):
            partes.append("[%s]" % _he(p["pron"]))
        filas.append((_he(p["w"]), "<br>".join(partes), "linguaturbo %s %s" % (c, etp)))
    for p in d.get("patterns") or []:
        if not (_txt(p.get("pattern")) and _txt(p.get("en" if en else "es"))):
            continue
        partes = [_he(p["en" if en else "es"])]
        if _txt(p.get("ex")):
            partes.append(_he(p["ex"]))
        filas.append((_he(p["pattern"]), "<br>".join(partes), "linguaturbo %s %s" % (c, ete)))
    return filas


def _csv_anki(filas):
    buf = io.StringIO()
    buf.write("#separator:semicolon\n#html:true\n#columns:frente;reverso;etiquetas\n#tags column:3\n")
    w = csv.writer(buf, delimiter=";", lineterminator="\n", quoting=csv.QUOTE_MINIMAL)
    for f in filas:
        w.writerow(f)
    return buf.getvalue()


def _pagina_tarjetas(gb, ui, idiomas, info):
    en = ui == "en"
    raiz = "../../"
    app = raiz + ("?lang=en" if en else "?lang=es")
    titulo = "Free Anki Flashcards: Verbs, Phrases & Grammar in 15 Languages" if en else "Tarjetas Anki gratis: verbos, frases y estructuras en 15 idiomas"
    desc = ("Download free flashcard decks (CSV for Anki) with the key verbs, everyday phrases and grammar patterns of 15 languages. Free with LinguaTurbo." if en
            else "Descarga gratis mazos de tarjetas (CSV para Anki) con los verbos clave, frases de cada día y estructuras gramaticales de 15 idiomas. Gratis con LinguaTurbo.")
    h1 = "Free flashcards for 15 languages" if en else "Tarjetas gratis para 15 idiomas"
    filas = []
    for c in CODIGOS:
        if c not in info:
            continue
        d = idiomas[c]
        celdas = []
        for u in ("es", "en"):
            f = info[c].get(u)
            if f:
                celdas.append('<a class="btn sm" href="%s%s" download>%s (%d)</a>' % (raiz, h(f["ruta"]), "Spanish back" if (en and u == "es") else
                                                                                       "English back" if en else "Reverso en español" if u == "es" else "Reverso en inglés", f["tarjetas"]))
        filas.append(("%s %s" % (d.get("flag", ""), h(_nombre(d, ui).capitalize() if not en else d["name"]["en"])), " ".join(celdas)))
    pasos = ("<ol><li>Open Anki and choose <b>File → Import</b>.</li><li>Pick the CSV file you downloaded.</li><li>Anki reads the columns front, back and tags by itself. Press <b>Import</b>.</li></ol>"
             if en else "<ol><li>Abre Anki y elige <b>Archivo → Importar</b>.</li><li>Elige el archivo CSV que descargaste.</li><li>Anki lee solo las columnas frente, reverso y etiquetas. Pulsa <b>Importar</b>.</li></ol>")
    cuerpo = '<div class="card"><h2>%s</h2>%s</div>' % ("How to import them" if en else "Cómo importarlas", pasos)
    cuerpo += '<div class="card"><h2>%s</h2>%s</div>' % ("Download your deck" if en else "Descarga tu mazo",
                                                          _tabla(filas, ["Language", "Deck (cards)"] if en else ["Idioma", "Mazo (tarjetas)"]))
    cuerpo += '<div class="card" style="border-color:var(--pri)"><h3>%s</h3><p class="muted">%s</p><a class="btn pri" href="%s#cuenta">%s</a></div>' % (
        "Want the daily pill too?" if en else "¿Quieres también la píldora diaria?",
        "Create your free account to save your progress, keep your streak and get a new phrase every day." if en
        else "Crea tu cuenta gratis para guardar tu progreso, mantener tu racha y recibir una frase nueva cada día.", app, "Create my free account" if en else "Crear mi cuenta gratis")
    faqs = [("What is inside each deck?" if en else "¿Qué trae cada mazo?",
             "The real verbs, phrases and grammar patterns of that language from LinguaTurbo, with pronunciation and an example." if en
             else "Los verbos, frases y estructuras gramaticales reales de ese idioma de LinguaTurbo, con pronunciación y un ejemplo."),
            ("Are the decks free?" if en else "¿Los mazos son gratis?", "Yes, they are free to download and use." if en else "Sí, son gratis para descargar y usar.")]
    rel = _carpeta(ui, "tarjetas") + "/index.html"
    alt = _carpeta("es" if en else "en", "tarjetas") + "/index.html"
    return rel, _con_lateral(gb, {ui: _lateral_para(ui, "tarjetas")},
                             lambda: _pagina(gb, ui, rel, titulo, desc, h1, cuerpo, faqs, alt, tipo="CollectionPage"))


def tarjetas_repaso():
    gb = M._gb()
    idiomas = {c: d for c, d in _idiomas().items() if d.get("verbs") or d.get("phrases")}
    prev = (leer("data/motores/tarjetas_repaso.json", {}) or {}).get("detalle", {}) or {}
    huellas_prev = prev.get("huellas") or {}
    huellas, info, regeneradas, iguales, total_tarjetas = {}, {}, [], [], 0
    for c, d in idiomas.items():
        hu = _huella_idioma(d)
        huellas[c] = hu
        info[c] = {}
        for u in ("es", "en"):
            if (c == "es" and u == "es") or (c == "en" and u == "en"):
                continue            # un mazo cuyo reverso esta en el mismo idioma que el frente no aporta nada
            rel = "descargas/tarjetas/%s-%s.csv" % (c, u)
            filas = _filas_tarjetas(c, d, u)
            if not _existe(rel) or huellas_prev.get(c) != hu:
                escribir(rel, _csv_anki(filas))
                regeneradas.append(rel)
            else:
                iguales.append(rel)
            info[c][u] = {"ruta": rel, "tarjetas": len(filas), "bytes": os.path.getsize(ruta(rel))}
            total_tarjetas += len(filas)
    indices = []
    for ui in ("en", "es"):
        rel, html = _pagina_tarjetas(gb, ui, idiomas, info)
        if _escribir_si_cambia(rel, html):
            indices.append(rel)
    todas = [_carpeta("en", "tarjetas") + "/", _carpeta("es", "tarjetas") + "/"]
    en_mapa = M.actualizar_sitemap(todas)
    resultado("tarjetas_repaso", "mazos_disponibles", sum(len(v) for v in info.values()),
              {"tarjetas_totales": total_tarjetas, "regeneradas": regeneradas, "sin_cambios": len(iguales), "huellas": huellas,
               "mazos": info, "indices": [_carpeta("en", "tarjetas") + "/index.html", _carpeta("es", "tarjetas") + "/index.html"],
               "indices_reescritos": indices, "anadidas_al_sitemap": en_mapa,
               "formato": "CSV con punto y coma, UTF-8; columnas frente;reverso;etiquetas; cabecera #separator para Anki"})
    return 0


# ================================================================== contenido del dia (guion_video y video_diario)
def _contenido_dia(f, exigir_audio=False, max_audio_s=None, duracion=None):
    """Frase del dia (misma que pin_diario) con su idioma y su audio. Devuelve dict o None."""
    idiomas = _idiomas()
    intentos = []
    base = M2.frase_del_dia(f)
    if base:
        c, n_es, n_en, w, pron, es, en = base
        if c in idiomas:
            intentos.append((c, {"w": w, "pron": pron, "es": es, "en": en}, True))
    n = (f - date(2026, 1, 1)).days
    for j in range(len(CODIGOS)):
        c = CODIGOS[(n + j) % len(CODIGOS)]
        d = idiomas.get(c)
        if not d:
            continue
        p = M.elegir(d.get("phrases"), "f" + str(f))
        if p and p.get("w"):
            intentos.append((c, p, False))
        for p in d.get("phrases") or []:
            if p.get("w"):
                intentos.append((c, p, False))
    vistos = set()
    for c, p, es_pin in intentos:
        k = (c, p["w"])
        if k in vistos:
            continue
        vistos.add(k)
        audio = M.audio_de(c, p["w"])
        if exigir_audio and not audio:
            continue
        if exigir_audio and max_audio_s is not None and duracion is not None:
            seg = duracion(ruta(audio))
            if seg is None or seg > max_audio_s:
                continue
        d = idiomas[c]
        return {"c": c, "d": d, "p": p, "audio": audio, "es_la_del_pin": es_pin,
                "datos_pin": (c, d["name"]["es"], d["name"]["en"], p["w"], p.get("pron", ""), p.get("es", ""), p.get("en", ""))}
    return None


# ================================================================== 52. guion_video
def _segundos_habla(texto):
    palabras = len(str(texto).split())
    return palabras / 2.6


def _hashtags(d, ui):
    nom = re.sub(r"[^A-Za-z0-9]", "", M.slug(d["name"]["en" if ui == "en" else "es"]).title().replace("-", ""))
    return ["#LinguaTurbo", ("#Learn%s" % nom) if ui == "en" else ("#Aprende%s" % nom), "#LanguageLearning" if ui == "en" else "#AprenderIdiomas"]


def _guion(ui, c, d, p, verbo):
    en = ui == "en"
    nombre = d["name"]["en"] if en else d["name"]["es"]
    sig = p["en"] if en else p["es"]
    w, pron = p["w"], (p.get("pron") or "").strip()
    pasos = []

    def paso(nombre_paso, voz, pantalla, minimo):
        seg = max(minimo, int(math.ceil(_segundos_habla(voz))) + 1)
        pasos.append({"paso": nombre_paso, "voz": voz, "pantalla": pantalla, "segundos": seg})
    paso("gancho", ('How do you say "%s" in %s?' % (sig, nombre)) if en else ("¿Cómo se dice «%s» en %s?" % (sig, nombre)), sig, 3)
    paso("frase", ("It is: %s." % w) if en else ("Se dice: %s." % w), w, 4)
    if pron:
        paso("pronunciacion", ("Say it like this: %s." % pron) if en else ("Se pronuncia así: %s." % pron), "[%s]" % pron, 4)
    if verbo:
        tr = verbo.get("ex_en" if en else "ex_es")
        voz = ("And a key verb: %s means %s. Example: %s" % (verbo["w"], verbo["en"], verbo["ex"])) if en else \
            ("Y un verbo clave: %s significa %s. Ejemplo: %s" % (verbo["w"], verbo["es"], verbo["ex"]))
        if tr:
            voz += (" That is: %s" % tr) if en else (" Es decir: %s" % tr)
        paso("ejemplo", voz, "%s = %s\n%s" % (verbo["w"], verbo["en"] if en else verbo["es"], verbo["ex"]), 6)
    paso("llamada", "More free phrases at linguaturbo.com." if en else "Más frases gratis en linguaturbo.com.", "linguaturbo.com", 3)
    t = 0
    for x in pasos:
        x["desde_s"], x["hasta_s"] = t, t + x["segundos"]
        t += x["segundos"]
    return {"idioma_del_guion": ui, "titulo": ('How to say "%s" in %s' % (sig, nombre)) if en else ("Cómo se dice «%s» en %s" % (sig, nombre)),
            "duracion_estimada_s": t, "pasos": pasos, "hashtags": _hashtags(d, ui),
            "plataformas": ["TikTok", "Instagram Reels", "YouTube Shorts"], "publicado": False}


def guion_video():
    f = hoy()
    cont = _contenido_dia(f)
    if not cont:
        resultado("guion_video", "guiones_creados", 0, {"nota": "no hay frase del día en los datos"}, ok=False)
        return 0
    c, d, p = cont["c"], cont["d"], cont["p"]
    verbo = M.elegir([v for v in d.get("verbs") or [] if _txt(v.get("w")) and _txt(v.get("ex"))], "v" + str(f))
    guiones, omitidos = {}, {}
    for ui in ("es", "en"):
        if c == ui:
            omitidos[ui] = "la frase ya está en %s: ese guion no aporta nada a quien habla ese idioma" % ("español" if ui == "es" else "inglés")
            continue
        guiones[ui] = _guion(ui, c, d, p, verbo)
    malos = {ui: g["duracion_estimada_s"] for ui, g in guiones.items() if not 15 <= g["duracion_estimada_s"] <= 30}
    datos = {"fecha": str(f), "idioma": c, "nombre": d["name"], "frase": {"w": p["w"], "pron": p.get("pron", ""), "es": p.get("es", ""), "en": p.get("en", "")},
             "verbo_de_apoyo": ({k: verbo.get(k) for k in ("w", "pron", "es", "en", "ex", "ex_es", "ex_en")} if verbo else None),
             "audio": cont["audio"], "guiones": guiones, "omitidos": omitidos,
             "nota": "Solo es el guion: no se publica nada. Los datos salen de lang_%s.json." % c}
    guardar_json("data/guiones/%s.json" % f, datos)
    resultado("guion_video", "guiones_creados", len(guiones),
              {"archivo": "data/guiones/%s.json" % f, "idioma": c, "frase": p["w"], "duracion_estimada_s": {ui: g["duracion_estimada_s"] for ui, g in guiones.items()},
               "fuera_de_15_30_s": malos, "omitidos": omitidos, "guiones_guardados": len([n for n in os.listdir(ruta("data", "guiones")) if n.endswith(".json")])},
              ok=bool(guiones) and not malos)
    return 0


# ================================================================== 53. video_diario
def _ffmpeg():
    exe = shutil.which("ffmpeg")
    if not exe:
        return None, "no está instalado ffmpeg"
    try:
        r = subprocess.run([exe, "-hide_banner", "-encoders"], capture_output=True, text=True, timeout=30)
        if "libx264" not in r.stdout or " aac" not in r.stdout:
            return None, "este ffmpeg no trae libx264 o aac"
    except Exception as e:
        return None, "no se pudo ejecutar ffmpeg (%s)" % e
    return exe, ""


def _duracion(exe, archivo):
    """Segundos de un audio o video (lee la salida de ffmpeg -i; no necesita ffprobe)."""
    try:
        r = subprocess.run([exe, "-hide_banner", "-i", archivo], capture_output=True, text=True, timeout=60)
        m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", r.stderr)
        if m:
            return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
    except Exception:
        pass
    return None


def _fotograma(destino_png, pin_png):
    """Lienzo vertical 1080x1920 con el pin (1000x1500) a todo el ancho; los bordes continuan su degradado."""
    from PIL import Image
    W, H = 1080, 1920
    pin = Image.open(pin_png).convert("RGB")
    alto = int(round(pin.height * W / pin.width))
    pin = pin.resize((W, alto), Image.LANCZOS)
    lienzo = Image.new("RGB", (W, H))
    y0 = (H - alto) // 2
    lienzo.paste(pin, (0, y0))
    if y0 > 0:
        lienzo.paste(pin.crop((0, 0, W, 1)).resize((W, y0)), (0, 0))
        lienzo.paste(pin.crop((0, alto - 1, W, alto)).resize((W, H - y0 - alto)), (0, y0 + alto))
    lienzo.save(destino_png, optimize=True)
    return (W, H)


def video_diario():
    f = hoy()
    exe, motivo = _ffmpeg()
    if not exe:
        resultado("video_diario", "videos_guardados", len(_videos_guardados()),
                  {"nota": "No se crea el video: %s. El motor lo detecta y sigue (en GitHub se instala ffmpeg con apt-get)." % motivo, "ffmpeg": False}, ok=False)
        return 0
    try:
        from PIL import Image  # noqa: F401
    except ImportError:
        resultado("video_diario", "videos_guardados", len(_videos_guardados()),
                  {"nota": "No está instalado Pillow (pip install pillow).", "ffmpeg": True}, ok=False)
        return 0
    pausa_ini, pausa_mid, minimo, maximo = 0.6, 1.2, 6.0, 12.0
    max_audio = (maximo - pausa_ini - pausa_mid - 1.4) / 2.0
    cont = _contenido_dia(f, exigir_audio=True, max_audio_s=max_audio, duracion=lambda a: _duracion(exe, a))
    if not cont:
        resultado("video_diario", "videos_guardados", len(_videos_guardados()),
                  {"nota": "No hay una frase con audio MP3 real lo bastante corto (máximo %.1f s) para el video de hoy." % max_audio, "ffmpeg": True}, ok=False)
        return 0
    c, d, p = cont["c"], cont["d"], cont["p"]
    carpeta_tmp = tempfile.mkdtemp(prefix="li-video-")
    try:
        pin_rel = "img/pin/%s.png" % f
        origen_imagen = "img/pin (lote 2)"
        if cont["es_la_del_pin"]:
            if not _existe(pin_rel):
                os.makedirs(ruta("img", "pin"), exist_ok=True)
                M2.dibujar_pin(ruta(pin_rel), cont["datos_pin"])
                origen_imagen = "generada ahora (no había pin de hoy)"
            pin_png = ruta(pin_rel)
        else:
            pin_png = os.path.join(carpeta_tmp, "pin.png")
            M2.dibujar_pin(pin_png, cont["datos_pin"])
            origen_imagen = "generada ahora con la frase elegida (la del pin no tiene audio corto)"
        frame = os.path.join(carpeta_tmp, "frame.png")
        _fotograma(frame, pin_png)
        audio = ruta(cont["audio"])
        seg = _duracion(exe, audio)
        total_base = pausa_ini + seg + pausa_mid + seg
        cola = max(1.4, minimo - total_base)
        total = round(total_base + cola, 2)
        destino_rel = "video/diario/%s.mp4" % f
        destino = ruta(destino_rel)
        os.makedirs(os.path.dirname(destino), exist_ok=True)
        tmp = os.path.join(carpeta_tmp, "salida.mp4")
        filtro = ("[1:a]aresample=44100,aformat=channel_layouts=mono,asplit=2[a1][a2];"
                  "anullsrc=r=44100:cl=mono,atrim=duration=%s[s0];anullsrc=r=44100:cl=mono,atrim=duration=%s[s1];"
                  "anullsrc=r=44100:cl=mono,atrim=duration=%s[s2];[s0][a1][s1][a2][s2]concat=n=5:v=0:a=1[aout];"
                  "[0:v]format=yuv420p,fade=t=in:st=0:d=0.4[v]") % (pausa_ini, pausa_mid, round(cola, 2))
        cmd = [exe, "-y", "-hide_banner", "-loglevel", "error", "-loop", "1", "-framerate", "25", "-i", frame, "-i", audio,
               "-filter_complex", filtro, "-map", "[v]", "-map", "[aout]", "-t", str(total), "-c:v", "libx264", "-preset", "veryfast",
               "-tune", "stillimage", "-crf", "26", "-r", "25", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", tmp]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=240)
        if r.returncode != 0 or not os.path.isfile(tmp):
            resultado("video_diario", "videos_guardados", len(_videos_guardados()),
                      {"error": "ffmpeg falló", "salida": (r.stderr or "")[-400:]}, ok=False)
            return 0
        os.replace(tmp, destino) if os.path.dirname(tmp) == os.path.dirname(destino) else shutil.move(tmp, destino)
    finally:
        shutil.rmtree(carpeta_tmp, ignore_errors=True)
    dur = _duracion(exe, destino)
    tam = os.path.getsize(destino)
    guardados = _videos_guardados()
    borrados = guardados[:-7]
    for n in borrados:
        os.remove(ruta("video", "diario", n))
    guardados = guardados[-7:]
    pesos = {n: os.path.getsize(ruta("video", "diario", n)) for n in guardados}
    ok = dur is not None and minimo - 0.3 <= dur <= maximo + 0.3 and all(v < 2 * 1024 * 1024 for v in pesos.values())
    resultado("video_diario", "videos_guardados", len(guardados),
              {"video": destino_rel, "ancho": 1080, "alto": 1920, "duracion_s": round(dur, 2) if dur else None, "bytes": tam,
               "codecs": "H.264 (-preset veryfast) + AAC", "audio": cont["audio"], "audio_segundos": round(seg, 2), "repeticiones_del_audio": 2,
               "imagen": origen_imagen, "idioma": c, "frase": p["w"], "pronunciacion": p.get("pron", ""),
               "conservados": guardados, "borrados": borrados, "pesos_bytes": pesos, "limite_bytes": 2 * 1024 * 1024,
               "nota": "No publica nada: el video queda en el repositorio."}, ok=ok)
    return 0


def _videos_guardados():
    carpeta = ruta("video", "diario")
    if not os.path.isdir(carpeta):
        return []
    return sorted(n for n in os.listdir(carpeta) if re.fullmatch(r"\d{4}-\d{2}-\d{2}\.mp4", n))


# ================================================================== 54. sitemap_imagenes
def _paginas_que_usan(imagen_rel):
    """Paginas html que mencionan esta imagen (og:image, <img>...)."""
    out = []
    nombre = imagen_rel
    for rel in M.archivos_html():
        try:
            with open(ruta(rel), encoding="utf-8", errors="replace") as fh:
                if nombre in fh.read():
                    out.append(rel)
        except Exception:
            pass
    return out


def sitemap_imagenes():
    imagenes = []
    for carpeta in ("img/og", "img/pin", "img/diaria"):
        base = ruta(carpeta)
        if os.path.isdir(base):
            imagenes += ["%s/%s" % (carpeta, n) for n in sorted(os.listdir(base)) if n.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))]
    idiomas = _idiomas()
    # que pagina usa cada imagen: primero las que la mencionan de verdad, si no la pagina del idioma
    htmls = M.archivos_html()
    textos = {}
    for rel in htmls:
        try:
            textos[rel] = open(ruta(rel), encoding="utf-8", errors="replace").read()
        except Exception:
            textos[rel] = ""
    pin_json = (leer("data/motores/pin_diario.json", {}) or {}).get("detalle", {}) or {}
    dia_json = (leer("data/motores/imagen_diaria.json", {}) or {}).get("detalle", {}) or {}
    por_pagina = {}
    asociacion = {"mencionada_en_la_pagina": 0, "por_idioma_del_dia": 0, "sin_pagina": []}
    for img in imagenes:
        usan = [r for r, t in textos.items() if img in t]
        c = None
        if not usan:
            m = re.search(r"(\d{4}-\d{2}-\d{2})\.png$", img)
            if img.startswith("img/pin/") and pin_json.get("imagen") == img:
                c = pin_json.get("idioma")
            elif img.startswith("img/diaria/") and dia_json.get("imagen") == img:
                c = dia_json.get("idioma")
            elif m:
                try:
                    datos = M2.frase_del_dia(date.fromisoformat(m.group(1)))
                    c = datos[0] if datos else None
                except Exception:
                    c = None
            rel = "%s.html" % SLUG_ES.get(c, "") if c else None
            if rel and rel in textos:
                usan = [rel]
                asociacion["por_idioma_del_dia"] += 1
        else:
            asociacion["mencionada_en_la_pagina"] += 1
        if not usan:
            asociacion["sin_pagina"].append(img)
            continue
        for r in usan[:5]:
            por_pagina.setdefault(r, []).append(img)
    def titulo_imagen(img):
        m = re.search(r"img/og/([a-z]{2})\.png$", img)
        if m and m.group(1) in idiomas:
            d = idiomas[m.group(1)]
            return "LinguaTurbo: %s / %s" % (d["name"]["en"], d["name"]["es"])
        m = re.search(r"img/(pin|diaria)/(\d{4}-\d{2}-\d{2})\.png$", img)
        if m:
            return ("LinguaTurbo phrase of the day %s" if m.group(1) == "pin" else "LinguaTurbo word of the day %s") % m.group(2)
        return "LinguaTurbo"
    lineas = ['<?xml version="1.0" encoding="UTF-8"?>',
              '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
    listadas = 0
    for rel in sorted(por_pagina):
        loc = WEB + (rel if rel != "index.html" else "")
        lineas.append("<url><loc>%s</loc>" % xesc(loc))
        for img in sorted(set(por_pagina[rel])):
            lineas.append("<image:image><image:loc>%s</image:loc><image:title>%s</image:title></image:image>" % (xesc(WEB + img), xesc(titulo_imagen(img))))
            listadas += 1
        lineas.append("</url>")
    lineas.append("</urlset>")
    escribir("sitemap-imagenes.xml", "\n".join(lineas) + "\n")
    # robots.txt: la linea Sitemap del mapa de imagenes
    robots_ok = False
    if _existe("robots.txt"):
        rb = open(ruta("robots.txt"), encoding="utf-8", errors="replace").read()
        linea = "Sitemap: %ssitemap-imagenes.xml" % WEB
        if linea not in rb:
            rb = rb.rstrip("\n") + "\n" + linea + "\n"
            escribir("robots.txt", rb)
        robots_ok = True
    resultado("sitemap_imagenes", "imagenes_listadas", listadas,
              {"archivo": "sitemap-imagenes.xml", "imagenes_propias": len(imagenes), "paginas_con_imagenes": len(por_pagina),
               "asociacion": asociacion, "enlazado_en_robots_txt": robots_ok,
               "carpetas": {c: sum(1 for i in imagenes if i.startswith(c + "/")) for c in ("img/og", "img/pin", "img/diaria")}},
              ok=listadas == len(imagenes) - len(asociacion["sin_pagina"]) and robots_ok)
    return 0


# ================================================================== 55. hreflang_pares
def _alternas(rel):
    return M.pagina(rel).alternas


def _destino_alterna(rel, lang):
    """(ruta, existe) de la alterna con ese hreflang (distinta de la propia pagina) o None."""
    for lg, href in _alternas(rel):
        if lg.lower().split("-")[0] == lang:
            r = M.destino_interno(rel, href)
            if r and r[0] != rel:
                return r
    return None


def _declara(rel, destino):
    for lg, href in _alternas(rel):
        r = M.destino_interno(rel, href)
        if r and r[0] == destino:
            return True
    return False


def _parejas_conocidas(en_pags, es_pags):
    """{pagina_en: pagina_es} que no se declaran en el html: por registros de los motores y por el mismo id de examen."""
    conocidas = {}
    carpeta = ruta("data", "motores")
    for n in sorted(os.listdir(carpeta)) if os.path.isdir(carpeta) else []:
        d = (leer("data/motores/" + n, {}) or {}).get("detalle", {}) or {}
        for r in d.get("paginas", []) if isinstance(d.get("paginas"), list) else []:
            if isinstance(r, dict) and r.get("en") and r.get("es") and isinstance(r["en"], str) and isinstance(r["es"], str):
                conocidas[r["en"]] = r["es"]
        for r in d.get("comparativas", []) if isinstance(d.get("comparativas"), list) else []:
            if isinstance(r, dict) and r.get("en") and r.get("es"):
                conocidas[r["en"]] = r["es"]
    for e in en_pags:
        if e.startswith("guides/") and e.count("/") == 1:
            es = "guias/" + e.split("/", 1)[1]
            if es in es_pags:
                conocidas.setdefault(e, es)
    return conocidas


def _insertar_alternas(rel, lineas):
    with open(ruta(rel), encoding="utf-8") as fh:
        html = fh.read()
    m = re.search(r'<link\s+rel="canonical"[^>]*>', html)
    bloque = "\n".join(lineas)
    if m:
        nuevo = html[:m.end()] + "\n" + bloque + html[m.end():]
    elif "</head>" in html:
        nuevo = html.replace("</head>", bloque + "\n</head>", 1)
    else:
        return False
    escribir(rel, nuevo)
    return True


def hreflang_pares():
    htmls = M.archivos_html()
    en_pags = sorted(r for r in htmls if r.startswith("guides/"))
    es_pags = sorted(r for r in htmls if r.startswith("guias/"))
    conocidas = _parejas_conocidas(set(en_pags), set(es_pags))
    inversas = {v: k for k, v in conocidas.items()}
    pares, sin_pareja, rotos = {}, [], []
    # para cada pagina: su pareja (declarada, declarada por el otro lado o conocida)
    for rel in en_pags:
        d = _destino_alterna(rel, "es")
        if d and d[1]:
            pares[(rel, d[0])] = True
        elif d and not d[1]:
            rotos.append({"pagina": rel, "apunta_a": d[0], "motivo": "la pareja declarada no existe"})
    for rel in es_pags:
        d = _destino_alterna(rel, "en")
        if d and d[1]:
            pares[(d[0], rel)] = True
        elif d and not d[1]:
            rotos.append({"pagina": rel, "apunta_a": d[0], "motivo": "la pareja declarada no existe"})
    for en, es in list(conocidas.items()):
        if en in en_pags and es in es_pags:
            pares.setdefault((en, es), True)
    emparejadas = {x for p in pares for x in p}
    for rel in en_pags + es_pags:
        if rel not in emparejadas:
            sin_pareja.append(rel)
    # tambien cuentan las paginas de idioma de la raiz (frances.html <-> guides/learn-french.html)
    correctos, a_arreglar = [], []
    for en, es in sorted(pares):
        ok_en = _declara(en, es)
        ok_es = _declara(es, en)
        (correctos if ok_en and ok_es else a_arreglar).append((en, es, ok_en, ok_es))
    arreglados = []
    for en, es, ok_en, ok_es in a_arreglar:
        for rel, otro, lg_propio, lg_otro, ya in ((en, es, "en", "es", ok_en), (es, en, "es", "en", ok_es)):
            if ya:
                continue
            lineas = []
            propios = {lg.lower() for lg, _ in _alternas(rel)}
            if lg_propio not in propios:
                lineas.append('<link rel="alternate" hreflang="%s" href="%s%s">' % (lg_propio, WEB, rel))
            lineas.append('<link rel="alternate" hreflang="%s" href="%s%s">' % (lg_otro, WEB, otro))
            if _insertar_alternas(rel, lineas):
                arreglados.append(rel)
    M.limpiar_cache()
    # medir otra vez
    despues_ok = 0
    for en, es, _, _ in sorted(correctos + a_arreglar):
        M.limpiar_cache()
        if _declara(en, es) and _declara(es, en):
            despues_ok += 1
    total = len(pares)
    resultado("hreflang_pares", "pares_correctos", despues_ok,
              {"pares_en_total": total, "pares_correctos_antes": len(correctos), "pares_arreglados": len(a_arreglar), "paginas_modificadas": sorted(set(arreglados)),
               "paginas_con_pareja_rota": rotos, "sin_pareja_total": len(sin_pareja), "sin_pareja": sin_pareja[:200],
               "paginas_en": len(en_pags), "paginas_es": len(es_pags),
               "nota": "Sin pareja = esa página solo existe en un idioma (p. ej. una frase en inglés no tiene versión EN)."},
              ok=despues_ok == total and not rotos)
    return 0


# ================================================================== 56. tipos_schema
OBLIGATORIOS = {"Article": ["headline", "image", "publisher"], "Course": ["name", "description", "provider"], "CollectionPage": ["name"],
                "FAQPage": ["mainEntity"], "BreadcrumbList": ["itemListElement"], "ItemList": ["itemListElement"],
                "Organization": ["name", "url"], "HowTo": ["name", "step"], "WebSite": ["url"], "WebPage": ["name"]}
RECOMENDADOS = {"Article": ["datePublished", "author"], "Course": ["offers"], "Organization": ["logo"], "HowTo": ["totalTime"]}


def _vacio_ld(v):
    return v is None or v == "" or v == [] or v == {}


def _nodos_ld(dato):
    if isinstance(dato, list):
        for x in dato:
            yield from _nodos_ld(x)
    elif isinstance(dato, dict):
        if "@graph" in dato:
            yield from _nodos_ld(dato["@graph"])
        else:
            yield dato


def _faltan_en_hijos(tipo, nodo):
    f = []
    if tipo == "FAQPage":
        for i, q in enumerate(nodo.get("mainEntity") or [], 1):
            if not isinstance(q, dict) or _vacio_ld(q.get("name")) or _vacio_ld((q.get("acceptedAnswer") or {}).get("text")):
                f.append("mainEntity[%d] sin name o acceptedAnswer.text" % i)
    elif tipo == "BreadcrumbList":
        for i, q in enumerate(nodo.get("itemListElement") or [], 1):
            if not isinstance(q, dict) or any(_vacio_ld(q.get(k)) for k in ("position", "name")) or (_vacio_ld(q.get("item")) and i != len(nodo["itemListElement"])):
                f.append("itemListElement[%d] sin position, name o item" % i)
    return f


def tipos_schema():
    paginas = M.archivos_html()
    tipos, sin_ld, ilegibles, faltan, recomendados_faltan = {}, [], [], [], {}
    bloques = 0
    for rel in paginas:
        p = M.pagina(rel)
        if not p.ld:
            sin_ld.append(rel)
            continue
        for txt in p.ld:
            bloques += 1
            try:
                dato = json.loads(txt)
            except Exception as e:
                ilegibles.append({"pagina": rel, "error": str(e)[:80]})
                continue
            for nodo in _nodos_ld(dato):
                t = nodo.get("@type")
                for tipo in (t if isinstance(t, list) else [t]):
                    if not tipo:
                        continue
                    tipos[tipo] = tipos.get(tipo, 0) + 1
                    obl = [k for k in OBLIGATORIOS.get(tipo, []) if _vacio_ld(nodo.get(k))]
                    obl += _faltan_en_hijos(tipo, nodo)
                    if obl:
                        faltan.append({"pagina": rel, "tipo": tipo, "faltan": obl})
                    rec = [k for k in RECOMENDADOS.get(tipo, []) if _vacio_ld(nodo.get(k))]
                    if rec:
                        clave = "%s: %s" % (tipo, ", ".join(rec))
                        recomendados_faltan[clave] = recomendados_faltan.get(clave, 0) + 1
    problemas = {x["pagina"] for x in faltan} | {x["pagina"] for x in ilegibles}
    resultado("tipos_schema", "paginas_con_problemas", len(problemas),
              {"paginas_revisadas": len(paginas), "paginas_con_jsonld": len(paginas) - len(sin_ld), "bloques_jsonld": bloques,
               "tipos": dict(sorted(tipos.items(), key=lambda kv: -kv[1])), "sin_jsonld": sin_ld[:100], "sin_jsonld_total": len(sin_ld),
               "ilegibles": ilegibles[:100], "ilegibles_total": len(ilegibles), "campos_obligatorios_que_faltan": faltan[:150],
               "campos_obligatorios_que_faltan_total": len(faltan), "campos_recomendados_que_faltan": recomendados_faltan,
               "obligatorios_que_se_comprueban": OBLIGATORIOS, "recomendados_que_se_comprueban": RECOMENDADOS,
               "nota": "Solo informa: no cambia ninguna página."}, ok=not problemas)
    return 0


FUNCIONES_LOTE3 = {"paginas_verbos": paginas_verbos, "paginas_estructuras": paginas_estructuras, "paginas_numeros": paginas_numeros,
                   "comparativas_examenes": comparativas_examenes, "tarjetas_repaso": tarjetas_repaso, "guion_video": guion_video,
                   "video_diario": video_diario, "sitemap_imagenes": sitemap_imagenes, "hreflang_pares": hreflang_pares,
                   "tipos_schema": tipos_schema}
