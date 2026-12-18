# -*- coding: utf-8 -*-
"""LinguaTurbo · Páginas de búsqueda (SEO) en inglés y español para EE. UU. y España.

Genera páginas estáticas que Google y Bing leen sin JavaScript, a partir SOLO de los datos reales
de la web (lang_XX.json, examenes_resumen.json, metodo_cerebro.json). No inventa cifras.
  guides/  -> inglés (EE. UU.)      guias/ -> español
Cada página: título y descripción pensados para lo que busca la gente, enlace a su versión en el
otro idioma (hreflang), datos estructurados (Course/Article + FAQPage + BreadcrumbList) y botones
para empezar gratis. Uso: python3 guias_busqueda.py
"""
import json
import os
from html import escape as h

AQUI = os.path.dirname(os.path.abspath(__file__))
WEB = "https://linguaturbo.com/"
CODIGOS = ["en", "es", "fr", "de", "it", "pt", "zh", "ja", "ko", "ar", "ru", "hi", "tr", "nl", "el"]
SLUG_ES = {"en": "ingles", "es": "espanol", "fr": "frances", "de": "aleman", "it": "italiano", "pt": "portugues",
           "zh": "chino", "ja": "japones", "ko": "coreano", "ar": "arabe", "ru": "ruso", "hi": "hindi",
           "tr": "turco", "nl": "neerlandes", "el": "griego"}


# Los datos de exámenes de lang_*.json están en español; en las guías en inglés se traducen aquí
# (solo nombres de organismos y niveles, sin cambiar ningún dato).
EXAMEN_EN = {
    "Certificado de la Escuela Oficial de Idiomas (EOI)": "Spain's Official Language School (EOI) Certificate",
    "Escuelas Oficiales de Idiomas (Ministerio de Educación y comunidades autónomas de España)": "Spain's Official Language Schools (Ministry of Education and regional governments)",
    "Escuelas Oficiales de Idiomas (Ministerio de Educación, Formación Profesional y Deportes y comunidades autónomas)": "Spain's Official Language Schools (Ministry of Education, Vocational Training and Sports, and regional governments)",
    "A2, B1, B2, C1, C2 (según idioma y escuela)": "A2, B1, B2, C1, C2 (depending on language and school)",
    "A2, B1, B2, C1 y C2 (según la escuela)": "A2, B1, B2, C1 and C2 (depending on the school)",
    "Puntuación 1-5 / Score 1-5": "Score 1-5",
    "Bandas 1-9 / Bands 1-9": "Bands 1-9",
    "Certificado de Griego (Πιστοποιητικό Ελληνομάθειας / Certificate of Attainment in Greek)": "Certificate of Attainment in Greek (Πιστοποιητικό Ελληνομάθειας)",
    "Centro de la Lengua Griega (Κέντρο Ελληνικής Γλώσσας), Ministerio de Educación de Grecia": "Centre for the Greek Language (Κέντρο Ελληνικής Γλώσσας), Greek Ministry of Education",
    "Certificado de griego moderno de la Escuela Oficial de Idiomas (EOI)": "Spain's Official Language School (EOI) Certificate - Modern Greek",
    "British Council, IDP IELTS y Cambridge University Press & Assessment": "British Council, IDP IELTS and Cambridge University Press & Assessment",
    "DELE (Diplomas de Español como Lengua Extranjera)": "DELE (Diplomas of Spanish as a Foreign Language)",
    "Instituto Cervantes (en nombre del Ministerio de Educación, Formación Profesional y Deportes de España)": "Instituto Cervantes (on behalf of Spain's Ministry of Education, Vocational Training and Sports)",
    "SIELE (Servicio Internacional de Evaluación de la Lengua Española)": "SIELE (International Spanish Language Assessment Service)",
    "Instituto Cervantes, UNAM, Universidad de Salamanca y Universidad de Buenos Aires": "Instituto Cervantes, UNAM, University of Salamanca and University of Buenos Aires",
    "France Éducation international (Ministerio de Educación de Francia)": "France Éducation international (French Ministry of Education)",
    "The Japan Foundation y Japan Educational Exchanges and Services (JEES)": "The Japan Foundation and Japan Educational Exchanges and Services (JEES)",
    "N5–N1 (N1 es el más alto)": "N5–N1 (N1 is the highest)",
    "National Institute for International Education (NIIED), Ministerio de Educación de Corea": "National Institute for International Education (NIIED), Korean Ministry of Education",
    "TOPIK I (niveles 1–2), TOPIK II (niveles 3–6)": "TOPIK I (levels 1–2), TOPIK II (levels 3–6)",
    "CNaVT (KU Leuven), por encargo de la Unión de la Lengua Neerlandesa (Nederlandse Taalunie)": "CNaVT (KU Leuven), on behalf of the Dutch Language Union (Nederlandse Taalunie)",
    "Gobierno de los Países Bajos (DUO y College voor Toetsen en Examens)": "Government of the Netherlands (DUO and College voor Toetsen en Examens)",
    "Programa I (B1) y Programa II (B2)": "Programme I (B1) and Programme II (B2)",
    "Certificado de neerlandés de la Escuela Oficial de Idiomas (EOI)": "Spain's Official Language School (EOI) Certificate - Dutch",
    "CAPLE – Faculdade de Letras da Universidade de Lisboa (con Camões, I.P.)": "CAPLE – Faculdade de Letras da Universidade de Lisboa (with Camões, I.P.)",
    "INEP – Ministério da Educação do Brasil": "INEP – Brazilian Ministry of Education",
    "Intermediário, Intermediário Superior, Avançado, Avançado Superior": "Intermediate, Upper Intermediate, Advanced, Upper Advanced (Intermediário … Avançado Superior)",
    "Sistema estatal de certificación de ruso de la Federación de Rusia, aplicado por universidades autorizadas como el Instituto Estatal Pushkin de la Lengua Rusa": "Russian Federation state certification system, run by authorized universities such as the Pushkin State Russian Language Institute",
    "Certificado de ruso de la Escuela Oficial de Idiomas (EOI)": "Spain's Official Language School (EOI) Certificate - Russian",
    "Instituto Yunus Emre (Yunus Emre Enstitüsü)": "Yunus Emre Institute (Yunus Emre Enstitüsü)",
    "Niveles del MCER": "CEFR levels",
    "Certificado de turco de la Escuela Oficial de Idiomas (EOI)": "Spain's Official Language School (EOI) Certificate - Turkish",
    "HSK 1–6 (nuevo formato HSK 3.0: niveles 1–9)": "HSK 1–6 (new HSK 3.0 format: levels 1–9)",
}
EOI_IDIOMA_EN = {"Alemán": "German", "Inglés": "English", "Español para extranjeros": "Spanish for foreigners",
                 "Francés": "French", "Italiano": "Italian"}

def examen_en(t):
    t = t or ""
    if t in EXAMEN_EN:
        return EXAMEN_EN[t]
    pre = "Certificado de la Escuela Oficial de Idiomas (EOI) - "
    if t.startswith(pre):
        resto = t[len(pre):]
        return EXAMEN_EN[pre[:-3]] + " - " + EOI_IDIOMA_EN.get(resto, resto)
    return t.replace("(MCER)", "(CEFR)")


def leer(n, d=None):
    try:
        return json.load(open(os.path.join(AQUI, n), encoding="utf-8"))
    except Exception:
        return d


def slug_en(d):
    return "learn-" + d["name"]["en"].lower().replace(" ", "-").replace("(", "").replace(")", "")


T = {
    "en": {"home": "Home", "guides": "Guides", "start": "Start free — no card needed", "premium": "Get the daily pill",
           "train": "Train now", "other": "Other guides", "faq": "Frequently asked questions",
           "cta_t": "Learn faster with LinguaTurbo", "cta_p": "Daily challenges and streaks, key verbs and phrases with audio, a smart trainer and official exam summaries. Free to start.",
           "langname": "Español", "lema": "Learn fast, direct and simple", "legal": "Legal notice", "priv": "Privacy",
           "hub_t": "Free language and exam guides", "hub_d": "Free guides to learn 15 languages and pass official exams (TOEFL, IELTS, Duolingo English Test, DELE, DELF, Goethe, JLPT, HSK…). By LinguaTurbo.",
           "hub_h1": "Free guides: languages and official exams", "langs": "Learn a language", "exams": "Official exam guides", "topics": "Study smarter"},
    "es": {"home": "Inicio", "guides": "Guías", "start": "Empieza gratis, sin tarjeta", "premium": "Recibe la píldora diaria",
           "train": "Entrenar ahora", "other": "Otras guías", "faq": "Preguntas frecuentes",
           "cta_t": "Aprende más rápido con LinguaTurbo", "cta_p": "Retos diarios y rachas, verbos y frases clave con audio, entrenador inteligente y resúmenes de exámenes oficiales. Gratis para empezar.",
           "langname": "English", "lema": "Aprende rápido, directo y sencillo", "legal": "Aviso legal", "priv": "Privacidad",
           "hub_t": "Guías gratis de idiomas y exámenes oficiales", "hub_d": "Guías gratis para aprender 15 idiomas y aprobar exámenes oficiales (EOI, Cambridge, TOEFL, IELTS, DELE, DELF, Goethe, JLPT, HSK…). De LinguaTurbo.",
           "hub_h1": "Guías gratis: idiomas y exámenes oficiales", "langs": "Aprende un idioma", "exams": "Guías de exámenes oficiales", "topics": "Estudia mejor"},
}


_FECHAS = {}


def _fechas_paginas():
    """{pagina: {publicada, modificada}} que deja el motor schema_completar (vacio si no existe)."""
    if not _FECHAS:
        try:
            _FECHAS.update(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "fechas_paginas.json"), encoding="utf-8")))
        except Exception:
            _FECHAS["_"] = {}
    return _FECHAS


def pagina(ui, ruta, titulo, desc, h1, cuerpo, faqs, alterna=None, tipo="Article", migas=None, raiz="../", extra=None):
    """ruta: 'guides/x.html'. alterna: ruta de la versión en el otro idioma."""
    t = T[ui]
    url = WEB + ruta
    ld = [{"@context": "https://schema.org", "@type": tipo, "name": h1, "headline": h1, "description": desc,
           "inLanguage": ui, "url": url, "image": WEB + "og.png",
           ("provider" if tipo == "Course" else "publisher"): {"@type": "Organization", "name": "LinguaTurbo", "url": WEB, "logo": WEB + "logo.png"}}]
    if tipo == "Article":     # autor y fechas de los Article: las fechas las fija el motor schema_completar en data/fechas_paginas.json
        ld[0]["author"] = {"@type": "Organization", "name": "LinguaTurbo", "url": WEB}
        fe = _fechas_paginas().get(ruta) or {}
        if fe.get("publicada"):
            ld[0]["datePublished"] = fe["publicada"]
        if fe.get("modificada"):
            ld[0]["dateModified"] = fe["modificada"]
    if extra:                 # campos opcionales del primer bloque (p. ej. datePublished, author)
        ld[0].update(extra)
    if tipo == "Course":
        ld[0]["isAccessibleForFree"] = True
        ld[0]["hasCourseInstance"] = {"@type": "CourseInstance", "courseMode": "online", "courseWorkload": "PT15M"}
        ld[0]["offers"] = {"@type": "Offer", "price": "0", "priceCurrency": "USD", "category": "Free"}
    if faqs:
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]})
    hub = "guides/" if ui == "en" else "guias/"
    ld.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "LinguaTurbo", "item": WEB},
        {"@type": "ListItem", "position": 2, "name": t["guides"], "item": WEB + hub},
        {"@type": "ListItem", "position": 3, "name": h1, "item": url}]})
    alt = ""
    if alterna:
        alt = '<link rel="alternate" hreflang="%s" href="%s">\n<link rel="alternate" hreflang="%s" href="%s">\n' % (
            ui, url, "es" if ui == "en" else "en", WEB + alterna)
    faq_html = ""
    if faqs:
        faq_html = '<div class="card"><h2>%s</h2>%s</div>' % (t["faq"], "".join(
            '<details class="faq"><summary>%s</summary><p>%s</p></details>' % (h(q), h(a)) for q, a in faqs))
    if ruta in ("guides/index.html", "guias/index.html"):      # feed.xml lo crea motores_extra.py (motor feed)
        alt += '<link rel="alternate" type="application/atom+xml" title="LinguaTurbo" href="%sfeed.xml">\n' % WEB
    otro = ('<a class="btn sm" href="%s%s" hreflang="%s">%s</a>' % (raiz, alterna, "es" if ui == "en" else "en", t["langname"])) if alterna else ""
    app = raiz + ("?lang=en" if ui == "en" else "?lang=es")
    return """<!DOCTYPE html>
<html lang="%(ui)s">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>%(titulo)s</title>
<meta name="description" content="%(desc)s">
<link rel="canonical" href="%(url)s">
%(alt)s<meta property="og:type" content="article"><meta property="og:site_name" content="LinguaTurbo">
<meta property="og:title" content="%(titulo)s"><meta property="og:description" content="%(desc)s">
<meta property="og:image" content="%(web)sog.png"><meta property="og:url" content="%(url)s">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/svg+xml" href="%(raiz)slogo.svg">
<link rel="stylesheet" href="%(raiz)sstyle.css?v=8">
<script type="application/ld+json">%(ld)s</script>
</head>
<body>
<header class="top"><div class="wrap top-in">
 <a class="brand" href="%(app)s"><img src="%(raiz)slogo.svg" alt="LinguaTurbo"><span>LinguaTurbo<small>%(lema)s</small></span></a>
 <nav class="menu sub"><a href="%(app)s">%(home)s</a><a href="%(raiz)s%(hub)s">%(guides)s</a><a href="%(app)s#premium">⭐ Premium</a></nav>
 <div class="tools">%(otro)s<a class="btn sm pri" href="%(app)s#cuenta">%(start)s</a></div>
</div></header>
<main><div class="wrap">
<nav class="migas"><a href="%(app)s">LinguaTurbo</a> › <a href="%(raiz)s%(hub)s">%(guides)s</a> › %(h1)s</nav>
<div class="hero"><h1>%(h1)s</h1><p>%(desc)s</p><a class="btn acc" href="%(app)s#cuenta">%(start)s</a> <a class="btn" href="%(app)s#premium">%(premium)s</a></div>
<div class="grid2"><div>%(cuerpo)s%(faq)s</div>
<aside><div class="card" style="border-color:var(--pri)"><h3>🚀 %(cta_t)s</h3><p class="muted">%(cta_p)s</p><a class="btn pri" href="%(app)s#cuenta">%(start)s</a></div>%(laterales)s</aside></div>
</div></main>
<footer><div class="wrap"><div class="copy">© 2026 Community16 LLC · 500 4th St NW, Suite 102 #1327, Albuquerque, NM 87102, USA · <a href="mailto:info@linguaturbo.com">info@linguaturbo.com</a> · <a href="%(raiz)slegal.html">%(legal)s</a> · <a href="%(raiz)sprivacidad.html">%(priv)s</a></div></div></footer>
</body>
</html>
""" % {"ui": ui, "titulo": h(titulo), "desc": h(desc), "url": url, "alt": alt, "web": WEB, "raiz": raiz,
       "ld": json.dumps(ld, ensure_ascii=False).replace("</", "<\\/"), "app": app, "lema": t["lema"], "home": t["home"],
       "hub": hub, "guides": t["guides"], "otro": otro, "start": t["start"], "h1": h(h1), "premium": t["premium"],
       "cuerpo": cuerpo, "faq": faq_html, "cta_t": t["cta_t"], "cta_p": t["cta_p"], "laterales": LATERAL.get(ui, ""),
       "legal": t["legal"], "priv": t["priv"]}


LATERAL = {}


def pct(peso, ui):
    """Peso en %: entero como siempre (20%); con decimales, 7.5% en inglés y 7,5% en español."""
    t = "%g%%" % peso
    return t.replace(".", ",") if ui == "es" else t


def tabla(filas, cab):
    return '<table class="t"><tr>%s</tr>%s</table>' % ("".join("<th>%s</th>" % h(c) for c in cab),
                                                       "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % h(str(x or "")) for x in f) for f in filas))


# ---------------------------------------------------------------- páginas de idioma (inglés, para EE. UU.)
def paginas_idioma(langs, salida):
    for c, d in langs.items():
        n = d["name"]["en"]
        ruta = "guides/%s.html" % slug_en(d)
        alt = "%s.html" % SLUG_ES[c]
        fsi = d.get("fsi_hours")
        titulo = "How to Learn %s Fast: Key Verbs, Phrases & a 30-Day Plan (Free)" % n
        exa = [e.get("name", "").split(" (")[0] for e in d.get("exams", [])]
        desc = "Learn %s fast: %d key verbs and %d phrases with pronunciation%s%s." % (
            n, len(d.get("verbs", [])), len(d.get("phrases", [])),
            (", about %d FSI class hours" % fsi) if fsi else "", (", and the %s exam" % exa[0]) if exa else "")
        if len(desc) > 160:
            desc = desc[:157].rsplit(" ", 1)[0] + "…"
        pl = d.get("plans", {})
        cuerpo = '<div class="card"><h2>Why learn %s</h2><p>%s</p>%s</div>' % (h(n), h(d["intro"]["en"]),
            ('<p><b>How long does it take?</b> The US Foreign Service Institute (FSI) estimates about <b>%d class hours</b> for an English speaker to reach professional working proficiency.</p>' % fsi) if fsi else "")
        cuerpo += '<div class="card"><h2>The %d %s verbs beginners need first</h2>%s</div>' % (len(d.get("verbs", [])), h(n),
            tabla([(v.get("w"), v.get("pron_en") or v.get("pron"), v.get("en"), v.get("ex")) for v in d.get("verbs", [])], ["Verb", "Say it", "Meaning", "Example"]))
        cuerpo += '<div class="card"><h2>The most used everyday %s phrases</h2>%s</div>' % (h(n),
            tabla([(p.get("w"), p.get("pron_en") or p.get("pron"), p.get("en")) for p in d.get("phrases", [])], ["Phrase", "Say it", "Meaning"]))
        cuerpo += '<div class="card"><h2>How to learn %s from scratch: your study plan</h2><p><b>⚡ Fast (30 days):</b> %s</p><p><b>⚖️ Medium (90 days):</b> %s</p><p><b>🌱 Relaxed (6 months):</b> %s</p></div>' % (
            h(n), h((pl.get("rapido") or {}).get("en", "")), h((pl.get("medio") or {}).get("en", "")), h((pl.get("lento") or {}).get("en", "")))
        tips = d.get("tips", [])
        if tips:
            cuerpo += '<div class="card"><h2>Tips to learn %s faster</h2><ul>%s</ul></div>' % (h(n), "".join("<li>%s</li>" % h(x.get("en", "")) for x in tips))
        ex = d.get("exams", [])
        if ex:
            cuerpo += '<div class="card"><h2>Official %s exams</h2>%s</div>' % (h(n), tabla([(e.get("name_en") or examen_en(e.get("name")), e.get("body_en") or examen_en(e.get("body")), e.get("levels_en") or examen_en(e.get("levels"))) for e in ex], ["Exam", "Body", "Levels"]))
        faqs = []
        if fsi:
            faqs.append(("How long does it take to learn %s?" % n, "The US Foreign Service Institute estimates about %d class hours for an English speaker to reach professional working proficiency. With 15 minutes a day of the most frequent words you can hold basic conversations much sooner." % fsi))
        faqs.append(("What is the fastest way to learn %s?" % n, "Start with the most frequent verbs and phrases, review them with spaced repetition and speak from day one. Fast plan: %s" % (pl.get("rapido") or {}).get("en", "")))
        if ex:
            faqs.append(("Which official exams certify my %s?" % n, ", ".join(e.get("name", "") for e in ex) + "."))
        faqs.append(("Is LinguaTurbo free?", "Yes. All 15 languages, daily challenges, the trainer and exam summaries are free. Premium (coming soon) adds downloadable PDF guides, our own audio and a personal Telegram."))
        open(os.path.join(salida, ruta), "w", encoding="utf-8").write(
            pagina("en", ruta, titulo, desc, "Learn %s fast" % n, cuerpo, faqs, alterna=alt, tipo="Course"))
        yield ruta, "Learn %s" % n, d.get("flag", "")


# ---------------------------------------------------------------- páginas de examen (inglés y español)
EN_NOMBRE = {"toefl-ibt": "TOEFL iBT (2026 format)", "eoi-certificado": "Spain's EOI Certificate (B1, B2, C1, C2)",
             "hsk-4-hsk30": "HSK 4 (HSK 3.0 format)", "actfl-opi-opic": "ACTFL OPI and OPIc"}
EN_ORG = {"ielts-academic": "British Council, IDP IELTS and Cambridge University Press & Assessment",
          "eoi-certificado": "Spain's Official Language Schools (Escuelas Oficiales de Idiomas)",
          "siele-global": "Instituto Cervantes, UNAM, University of Salamanca and University of Buenos Aires",
          "delf-b2": "France Éducation international (French Ministry of Education)", "dalf-c1": "France Éducation international (French Ministry of Education)", "jlpt-n3": "Japan Foundation and JEES",
          "actfl-opi-opic": "ACTFL (delivered by LTI, Language Testing International)", "topik-ii": "NIIED (National Institute for International Education, Korea)", "celpe-bras": "Inep (Brazilian Ministry of Education)"}

def paginas_examen(examenes, salida):
    out = {"en": [], "es": []}
    for e in examenes:
        for ui in ("en", "es"):
            ruta = ("guides/%s.html" if ui == "en" else "guias/%s.html") % e["id"]
            alt = ("guias/%s.html" if ui == "en" else "guides/%s.html") % e["id"]
            nom = EN_NOMBRE.get(e["id"], e["nombre"]) if ui == "en" else e["nombre"]
            org = EN_ORG.get(e["id"], e.get("organismo", "")) if ui == "en" else e.get("organismo", "")
            if ui == "en":
                titulo = "%s Preparation: 4-Week Study Plan, Format, Scoring & Tips" % nom
                desc = "How to prepare for the %s by %s: each part and its official weight, timing, scoring, common mistakes and a 4-week plan to pass." % (nom, org)
                h1 = "%s preparation: complete guide" % nom
            else:
                titulo = "Preparación del %s: plan de 4 semanas, partes, puntuación y consejos" % nom
                desc = "Cómo preparar el %s de %s: cada parte y su peso oficial, tiempos, puntuación, errores típicos y un plan de 4 semanas para aprobar." % (nom, e.get("organismo", ""))
                h1 = "Preparación del %s: guía completa" % nom
            P = lambda o: (o or {}).get(ui, "")
            partes = e.get("partes", [])
            cuerpo = '<div class="card"><p>%s</p><div class="facts">%s%s</div></div>' % (h(P(e.get("para_quien"))),
                ('<span class="tag">⏱️ %s: %d min</span>' % ("Duration" if ui == "en" else "Duración", e["duracion_min"])) if e.get("duracion_min") else "",
                ('<span class="tag">🎯 %s</span>' % h(P(e.get("puntuacion")))) if e.get("puntuacion") else "")
            app = "../?lang=en" if ui == "en" else "../?lang=es"
            sim = "#simulacro/%s" % e["idioma"] if e.get("idioma") else "#simulacro"
            if ui == "en":
                cuerpo += ('<div class="card" style="border-color:var(--pri)"><h2>🎯 Prepare for the %s free</h2><p>Free forever: the timed practice test, '
                           'a smart trainer with spaced review, key verbs and phrases with audio and official exam summaries. No card needed.</p>'
                           '<p class="muted">Premium adds a study plan for your exam, PDF guides, our own audio and a personal Telegram.</p>'
                           '<a class="btn pri" href="%s%s">⏱️ Take the timed practice test</a> <a class="btn" href="%s#cuenta">Create my free account</a> '
                           '<a class="btn" href="%s#premium">⭐ See Premium</a></div>') % (h(nom), app, sim, app, app)
            else:
                cuerpo += ('<div class="card" style="border-color:var(--pri)"><h2>🎯 Prepara el %s gratis</h2><p>Gratis para siempre: test con reloj, '
                           'entrenador con repaso inteligente, verbos y frases clave con audio y resúmenes de exámenes oficiales. Sin tarjeta.</p>'
                           '<p class="muted">Premium añade plan para tu examen, guías PDF, audios propios y Telegram personal.</p>'
                           '<a class="btn pri" href="%s%s">⏱️ Hacer el test con reloj</a> <a class="btn" href="%s#cuenta">Crear mi cuenta gratis</a> '
                           '<a class="btn" href="%s#premium">⭐ Ver Premium</a></div>') % (h(nom), app, sim, app, app)
            cuerpo += '<div class="card"><h2>%s</h2>%s</div>' % ("Exam parts and official weight" if ui == "en" else "Partes del examen y peso oficial",
                tabla([(P(p.get("nombre")), pct(p["peso"], ui) if p.get("peso") else "—", p.get("minutos") or "—", P(p.get("tareas"))) for p in partes],
                      ["Part", "Weight", "Min", "Tasks"] if ui == "en" else ["Parte", "Peso", "Min", "Tareas"]))
            for k, tit in (("consejos", ("Tips to pass", "Consejos para aprobar")), ("errores", ("Common mistakes", "Errores típicos"))):
                lst = (e.get(k) or {}).get(ui, [])
                if lst:
                    cuerpo += '<div class="card"><h2>%s</h2><ul>%s</ul></div>' % (tit[0] if ui == "en" else tit[1], "".join("<li>%s</li>" % h(x) for x in lst))
            plan = (e.get("plan_4_semanas") or {}).get(ui, [])
            if plan:
                cuerpo += '<div class="card"><h2>%s</h2><ol>%s</ol></div>' % ("4-week preparation plan" if ui == "en" else "Plan de preparación de 4 semanas", "".join("<li>%s</li>" % h(x) for x in plan))
            cuerpo += '<p class="muted">%s <a href="%s" rel="noopener">%s</a>.</p>' % ("Source:" if ui == "en" else "Fuente:", h(e.get("url", "")), h(org))
            faqs = []
            if e.get("duracion_min"):
                faqs.append((("How long is the %s?" if ui == "en" else "¿Cuánto dura el %s?") % nom, ("About %d minutes of testing." if ui == "en" else "Unos %d minutos de examen.") % e["duracion_min"]))
            if e.get("puntuacion"):
                faqs.append((("How is the %s scored?" if ui == "en" else "¿Cómo se puntúa el %s?") % nom, P(e.get("puntuacion"))))
            if partes:
                faqs.append((("What are the parts of the %s?" if ui == "en" else "¿Qué partes tiene el %s?") % nom,
                             "; ".join("%s%s" % (P(p.get("nombre")), (" (%s)" % pct(p["peso"], ui)) if p.get("peso") else "") for p in partes) + "."))
            if (e.get("consejos") or {}).get(ui):
                faqs.append((("How do I prepare for the %s?" if ui == "en" else "¿Cómo preparo el %s?") % nom, " ".join(e["consejos"][ui][:3])))
            open(os.path.join(salida, ruta), "w", encoding="utf-8").write(pagina(ui, ruta, titulo, desc, h1, cuerpo, faqs, alterna=alt, tipo="Course"))
            out[ui].append((ruta, nom))
    return out


# ---------------------------------------------------------------- páginas de temas
def paginas_temas(langs, examenes, metodo, salida):
    out = {"en": [], "es": []}
    # Idiomas más fáciles
    con_fsi = sorted([d for d in langs.values() if d.get("fsi_hours")], key=lambda d: d["fsi_hours"])
    por_dif = sorted(langs.values(), key=lambda d: d.get("difficulty") or 9)
    c_en = '<div class="card"><h2>Ranked by official FSI class hours (for English speakers)</h2><p class="muted">Source: US Foreign Service Institute estimates of class hours to reach professional working proficiency.</p>%s</div>' % tabla(
        [(d["name"]["en"], d["fsi_hours"], "●" * (d.get("difficulty") or 0)) for d in con_fsi], ["Language", "FSI hours", "Difficulty for Spanish speakers"])
    c_es = '<div class="card"><h2>Ordenados por dificultad para hispanohablantes</h2>%s<p class="muted">Horas FSI: estimación oficial del Foreign Service Institute de EE. UU. para anglohablantes.</p></div>' % tabla(
        [(d["name"]["es"], "●" * (d.get("difficulty") or 0), d.get("fsi_hours") or "—") for d in por_dif], ["Idioma", "Dificultad", "Horas FSI"])
    f_en = [("What is the easiest language to learn for English speakers?", "According to the US Foreign Service Institute, the fastest ones in our list are %s (about %d class hours)." % (
        ", ".join(d["name"]["en"] for d in con_fsi if d["fsi_hours"] == con_fsi[0]["fsi_hours"]), con_fsi[0]["fsi_hours"])),
            ("What is the hardest language to learn?", "Among our 15 languages, the FSI gives the most class hours to %s (about %d hours)." % (
        ", ".join(d["name"]["en"] for d in con_fsi if d["fsi_hours"] == con_fsi[-1]["fsi_hours"]), con_fsi[-1]["fsi_hours"]))]
    faciles_es = [d for d in por_dif if d.get("difficulty") == por_dif[0].get("difficulty")]
    f_es = [("¿Cuál es el idioma más fácil para un hispanohablante?", "En nuestra lista, los más fáciles son %s, por su cercanía al español." % ", ".join(d["name"]["es"] for d in faciles_es))]
    open(os.path.join(salida, "guides/easiest-languages-to-learn.html"), "w", encoding="utf-8").write(pagina("en", "guides/easiest-languages-to-learn.html",
        "Easiest Languages to Learn for English Speakers (FSI Official Hours)", "The 15 most spoken languages ranked by the official FSI class hours, with a free plan to start each one today.",
        "Easiest languages to learn", c_en, f_en, alterna="guias/idiomas-mas-faciles.html"))
    open(os.path.join(salida, "guias/idiomas-mas-faciles.html"), "w", encoding="utf-8").write(pagina("es", "guias/idiomas-mas-faciles.html",
        "Los idiomas más fáciles de aprender para hispanohablantes", "Los 15 idiomas más hablados ordenados por dificultad para hispanohablantes, con las horas oficiales del FSI y un plan gratis para empezar.",
        "Idiomas más fáciles de aprender", c_es, f_es, alterna="guides/easiest-languages-to-learn.html"))
    out["en"].append(("guides/easiest-languages-to-learn.html", "Easiest languages to learn"))
    out["es"].append(("guias/idiomas-mas-faciles.html", "Idiomas más fáciles de aprender"))
    # IELTS vs TOEFL
    ex = {e["id"]: e for e in examenes}
    a, b = ex.get("ielts-academic"), ex.get("toefl-ibt")
    if a and b:
        for ui in ("en", "es"):
            P = lambda o: (o or {}).get(ui, "")
            na, nb = (EN_NOMBRE.get(a["id"], a["nombre"]), EN_NOMBRE.get(b["id"], b["nombre"])) if ui == "en" else (a["nombre"], b["nombre"])
            filas = [(("Body" if ui == "en" else "Organismo"), EN_ORG.get(a["id"], a.get("organismo")) if ui == "en" else a.get("organismo"), b.get("organismo")),
                     (("Duration" if ui == "en" else "Duración"), "%s min" % (a.get("duracion_min") or "—"), "%s min" % (b.get("duracion_min") or "—")),
                     (("Scoring" if ui == "en" else "Puntuación"), P(a.get("puntuacion")), P(b.get("puntuacion"))),
                     (("Parts" if ui == "en" else "Partes"), ", ".join(P(p.get("nombre")) for p in a.get("partes", [])), ", ".join(P(p.get("nombre")) for p in b.get("partes", []))),
                     (("Who needs it" if ui == "en" else "Para quién"), P(a.get("para_quien")), P(b.get("para_quien")))]
            cuerpo = '<div class="card"><h2>%s</h2>%s</div>' % ("Side by side" if ui == "en" else "Comparación", tabla(filas, ["", na, nb]))
            r_en, r_es = "guides/ielts-vs-toefl.html", "guias/ielts-o-toefl.html"
            ruta, alt = (r_en, r_es) if ui == "en" else (r_es, r_en)
            cuerpo += '<p><a class="btn" href="../%s">%s</a> <a class="btn" href="../%s">%s</a></p>' % (
                ("guides/" if ui == "en" else "guias/") + "ielts-academic.html", na, ("guides/" if ui == "en" else "guias/") + "toefl-ibt.html", nb)
            faqs = [(("Is IELTS or TOEFL easier?" if ui == "en" else "¿Qué es más fácil, IELTS o TOEFL?"),
                     ("Neither is easier for everyone: compare the format above (TOEFL is shorter since its 2026 change; IELTS includes a face-to-face speaking test) and check which one your university or visa accepts." if ui == "en"
                      else "Ninguno es más fácil para todos: compara el formato (el TOEFL es más corto desde su cambio de 2026; el IELTS tiene la prueba oral cara a cara) y mira cuál acepta tu universidad o tu visado."))]
            open(os.path.join(salida, ruta), "w", encoding="utf-8").write(pagina(ui, ruta,
                "IELTS vs TOEFL (2026): Which One Should You Take?" if ui == "en" else "IELTS o TOEFL (2026): ¿cuál te conviene?",
                ("IELTS Academic vs the new TOEFL iBT: format, duration, scoring and who accepts each one, with official sources." if ui == "en"
                 else "IELTS Academic frente al nuevo TOEFL iBT: formato, duración, puntuación y quién acepta cada uno, con fuentes oficiales."),
                "IELTS vs TOEFL" if ui == "en" else "IELTS o TOEFL", cuerpo, faqs, alterna=alt))
            out[ui].append((ruta, "IELTS vs TOEFL" if ui == "en" else "IELTS o TOEFL"))
    # Cómo aprender idiomas: técnicas reales de tecnicas.json y la rutina y consejos de metodo_cerebro.json
    tecnicas = leer("tecnicas.json", []) or []
    if tecnicas and metodo.get("rutina"):
        r_en, r_es = "guides/how-to-learn-a-language.html", "guias/como-aprender-idiomas.html"
        for ui in ("en", "es"):
            P = lambda o: (o or {}).get(ui, "")
            es = ui == "es"
            app = "../?lang=es" if es else "../?lang=en"
            ruta, alt = (r_es, r_en) if es else (r_en, r_es)
            n = len(tecnicas)
            rut = metodo["rutina"]
            nombres = (("directo", "Mínimo eficaz", "Minimum effective dose"), ("lento", "Poco tiempo", "Little time"),
                       ("medio", "Ritmo medio", "Steady pace"), ("rapido", "Ritmo intensivo", "Intensive pace"))
            cuerpo = '<div class="card" style="border-color:var(--pri)"><h2>%s</h2><p>%s</p><a class="btn pri" href="%s#cuenta">%s</a> <a class="btn" href="%s#simulacro">⏱️ %s</a> <a class="btn" href="%s#premium">⭐ %s</a></div>' % (
                "🚀 Empieza gratis hoy" if es else "🚀 Start free today",
                ("Gratis para siempre: los 15 idiomas, retos con rachas, entrenador con repaso inteligente, test con reloj y resúmenes de exámenes oficiales. Sin tarjeta." if es
                 else "Free forever: all 15 languages, daily challenges with streaks, a smart trainer with spaced review, a timed test and official exam summaries. No card needed."),
                app, "Crear mi cuenta gratis" if es else "Create my free account", app, "Hacer el test con reloj" if es else "Take the timed test",
                app, "Ver Premium" if es else "See Premium")
            cuerpo += '<div class="card"><h2>%s</h2><p class="muted">%s</p><ul>%s</ul></div>' % (
                "Tu rutina diaria según el tiempo que tienes" if es else "Your daily routine, based on the time you have",
                "Elige el ritmo que puedas mantener: lo que más cuenta es no romper la racha." if es else "Pick the pace you can keep: what matters most is not breaking the streak.",
                "".join("<li><b>%s.</b> %s</li>" % (h(a if es else b), h(P(rut.get(k)))) for k, a, b in nombres if P(rut.get(k))))
            cuerpo += '<h2 class="sec">%s</h2>' % (("🧠 Las %d técnicas que usamos (y por qué funcionan)" % n) if es else ("🧠 The %d techniques we use (and why they work)" % n))
            cuerpo += "".join('<div class="card"><h3>%s %s</h3><p>%s</p><ol>%s</ol><p class="muted">%s %s</p></div>' % (
                x.get("icono", ""), h(P(x.get("titulo"))), h(P(x.get("resumen"))), "".join("<li>%s</li>" % h(z) for z in (x.get("pasos") or {}).get(ui, [])),
                "🔬" , h(P(x.get("ciencia")))) for x in tecnicas)
            if metodo.get("poliglota"):
                cuerpo += '<div class="card"><h2>%s</h2><ul>%s</ul></div>' % ("Si aprendes varios idiomas a la vez" if es else "If you learn several languages at once",
                    "".join("<li><b>%s %s.</b> %s</li>" % (x.get("icono", ""), h(P(x.get("titulo"))), h(P(x.get("resumen")))) for x in metodo["poliglota"]))
            cuerpo += '<div class="card"><h2>%s</h2><p>%s</p></div>' % ("Sigue leyendo" if es else "Keep reading", (
                '<a href="pensar-en-otro-idioma.html">Cómo pensar en otro idioma</a> · <a href="idiomas-mas-faciles.html">Idiomas más fáciles de aprender</a> · <a href="ielts-o-toefl.html">IELTS o TOEFL</a> · <a href="index.html">Todas las guías</a>' if es else
                '<a href="how-to-think-in-another-language.html">How to think in another language</a> · <a href="easiest-languages-to-learn.html">Easiest languages to learn</a> · <a href="ielts-vs-toefl.html">IELTS vs TOEFL</a> · <a href="index.html">All guides</a>'))
            t_sr = next((x for x in tecnicas if x.get("id") == "repeticion-espaciada"), tecnicas[0])
            faqs = [(("¿Cuál es la mejor forma de aprender un idioma?" if es else "What is the best way to learn a language?"),
                     ("Combinar repaso espaciado, recuerdo activo, lo más usado primero y hablar desde el primer día, poco cada día. %s" % P(rut.get("directo"))) if es else
                     ("Combine spaced review, active recall, the most frequent words first and speaking from day one, a little every day. %s" % P(rut.get("directo")))),
                    (("¿Cuánto tiempo al día hay que estudiar?" if es else "How much time a day should I study?"),
                     " ".join("%s: %s" % ((a if es else b), P(rut.get(k)).split(":")[0]) for k, a, b in nombres if P(rut.get(k))) + "."),
                    (("¿Qué es la repetición espaciada?" if es else "What is spaced repetition?"), "%s %s" % (P(t_sr.get("resumen")), P(t_sr.get("ciencia")))),
                    (("¿LinguaTurbo es gratis?" if es else "Is LinguaTurbo free?"),
                     ("Sí. Los 15 idiomas, los retos diarios, el entrenador y los resúmenes de exámenes son gratis. Premium (próximamente) añade guías PDF, audios propios y Telegram personal." if es else
                      "Yes. All 15 languages, daily challenges, the trainer and exam summaries are free. Premium (coming soon) adds downloadable PDF guides, our own audio and a personal Telegram."))]
            open(os.path.join(salida, ruta), "w", encoding="utf-8").write(pagina(ui, ruta,
                ("Cómo aprender idiomas: %d técnicas con base científica y tu rutina diaria" % n) if es else ("How to Learn a Language: %d Science-Backed Techniques and a Daily Routine" % n),
                ("Cómo aprender un idioma rápido y gratis: %d técnicas que funcionan (repetición espaciada, recuerdo activo, shadowing…), una rutina de 10 a 90 minutos y consejos para varios idiomas." % n) if es else
                ("How to learn a language fast and free: %d techniques that work (spaced repetition, active recall, shadowing…), a 10 to 90-minute daily routine and tips for several languages." % n),
                "Cómo aprender idiomas" if es else "How to learn a language", cuerpo, faqs, alterna=alt))
            out[ui].append((ruta, "Cómo aprender idiomas" if es else "How to learn a language"))
    # Pensar en otro idioma
    if metodo.get("pensar"):
        for ui in ("en", "es"):
            P = lambda o: (o or {}).get(ui, "")
            cuerpo = "".join('<div class="card"><h2>%s %s</h2><p>%s</p><ol>%s</ol><p class="muted">%s</p></div>' % (
                x.get("icono", ""), h(P(x.get("titulo"))), h(P(x.get("resumen"))), "".join("<li>%s</li>" % h(s) for s in (x.get("pasos") or {}).get(ui, [])),
                h(P(x.get("por_que")))) for x in metodo["pensar"])
            r_en, r_es = "guides/how-to-think-in-another-language.html", "guias/pensar-en-otro-idioma.html"
            ruta, alt = (r_en, r_es) if ui == "en" else (r_es, r_en)
            faqs = [(("How do I start thinking in another language?" if ui == "en" else "¿Cómo empiezo a pensar en otro idioma?"),
                     " ".join(P(x.get("resumen")) for x in metodo["pensar"][:2]))]
            open(os.path.join(salida, ruta), "w", encoding="utf-8").write(pagina(ui, ruta,
                "How to Think in Another Language: 8 Proven Techniques" if ui == "en" else "Cómo pensar en otro idioma: 8 técnicas que funcionan",
                ("Stop translating in your head: 8 practical techniques, a few minutes a day, to start thinking in the language you are learning." if ui == "en"
                 else "Deja de traducir en tu cabeza: 8 técnicas prácticas, unos minutos al día, para empezar a pensar en el idioma que aprendes."),
                "How to think in another language" if ui == "en" else "Cómo pensar en otro idioma", cuerpo, faqs, alterna=alt))
            out[ui].append((ruta, "How to think in another language" if ui == "en" else "Cómo pensar en otro idioma"))
    return out


def lista(items):
    return "".join('<a class="item" style="color:inherit;display:block" href="../%s">%s</a>' % (r, h(n)) for r, n in items)


def main():
    langs = {c: leer("lang_%s.json" % c) for c in CODIGOS}
    langs = {c: d for c, d in langs.items() if d}
    examenes = (leer("examenes_resumen.json", {}) or {}).get("examenes", [])
    metodo = leer("metodo_cerebro.json", {}) or {}
    for carpeta in ("guides", "guias"):
        os.makedirs(os.path.join(AQUI, carpeta), exist_ok=True)
    LATERAL["en"] = '<div class="card"><h3>📑 Popular guides</h3><p><a href="../guides/toefl-ibt.html">TOEFL 2026</a><br><a href="../guides/ielts-vs-toefl.html">IELTS vs TOEFL</a><br><a href="../guides/learn-spanish.html">Learn Spanish fast</a><br><a href="../guides/easiest-languages-to-learn.html">Easiest languages</a><br><a href="../guides/how-to-learn-a-language.html">How to learn a language</a></p></div>'
    LATERAL["es"] = '<div class="card"><h3>📑 Guías más vistas</h3><p><a href="../guias/eoi-certificado.html">Certificado EOI</a><br><a href="../guias/cambridge-b2-first.html">Cambridge B2 First</a><br><a href="../guias/ielts-o-toefl.html">IELTS o TOEFL</a><br><a href="../guias/idiomas-mas-faciles.html">Idiomas más fáciles</a><br><a href="../guias/como-aprender-idiomas.html">Cómo aprender idiomas</a></p></div>'
    idiomas_en = list(paginas_idioma(langs, AQUI))
    exam = paginas_examen(examenes, AQUI)
    temas = paginas_temas(langs, examenes, metodo, AQUI)
    # portadas de las guías
    for ui, carpeta in (("en", "guides"), ("es", "guias")):
        t = T[ui]
        cuerpo = ""
        if ui == "en":
            cuerpo += '<h2 class="sec">🌍 %s</h2><div class="items">%s</div>' % (t["langs"], lista([(r, "%s" % n) for r, n, f in idiomas_en]))
        else:
            cuerpo += '<h2 class="sec">🌍 %s</h2><div class="items">%s</div>' % (t["langs"], "".join(
                '<a class="item" style="color:inherit;display:block" href="../%s.html">Aprender %s</a>' % (SLUG_ES[c], h(d["name"]["es"].lower())) for c, d in langs.items()))
        cuerpo += '<h2 class="sec">🎓 %s</h2><div class="items">%s</div>' % (t["exams"], lista(exam[ui]))
        # indices que crean los motores (motores_extra*.py): frases, verbos, estructuras, numeros, comparativas y tarjetas
        for extra_idx, t_en, t_es in (("%s/say/index.html", "How to say it in 14 languages", "Cómo se dice en 14 idiomas"),
                                      ("%s/verbs/index.html", "Key verbs in 15 languages", "Verbos clave en 15 idiomas"),
                                      ("%s/patterns/index.html", "Grammar patterns in 15 languages", "Estructuras gramaticales en 15 idiomas"),
                                      ("%s/numbers/index.html", "Numbers in 15 languages", "Los números en 15 idiomas"),
                                      ("%s/compare/index.html", "Compare official exams", "Compara exámenes oficiales"),
                                      ("%s/flashcards/index.html", "Free Anki flashcards", "Tarjetas Anki gratis"),
                                      ("%s/free-pdfs/index.html", "Free PDFs: 20 phrases per language", "PDF gratis: 20 frases por idioma"),
                                      ("%s/quiz/index.html", "Weekly language quiz", "Test semanal de idiomas"),
                                      ("%s/word-of-the-day/index.html", "Word of the day archive", "Archivo de la palabra del día")):
            rel_idx = (extra_idx % "guides") if ui == "en" else (extra_idx % "guias").replace("/say/", "/decir/").replace("/verbs/", "/verbos/").replace(
                "/patterns/", "/estructuras/").replace("/numbers/", "/numeros/").replace("/compare/", "/comparar/").replace("/flashcards/", "/tarjetas/").replace("/free-pdfs/", "/pdf-gratis/").replace("/quiz/", "/test/").replace("/word-of-the-day/", "/palabra-del-dia/")
            if os.path.isfile(os.path.join(AQUI, rel_idx)):
                temas[ui] = temas[ui] + [(rel_idx, t_en if ui == "en" else t_es)]
        cuerpo += '<h2 class="sec">🧠 %s</h2><div class="items">%s</div>' % (t["topics"], lista(temas[ui]))
        ruta = carpeta + "/index.html"
        open(os.path.join(AQUI, ruta), "w", encoding="utf-8").write(pagina(ui, ruta, t["hub_t"], t["hub_d"], t["hub_h1"], cuerpo, [],
                                                                          alterna=("guias/index.html" if ui == "en" else "guides/index.html"), tipo="CollectionPage"))
    total = len(idiomas_en) + len(exam["en"]) + len(exam["es"]) + len(temas["en"]) + len(temas["es"]) + 2
    print("Páginas de búsqueda creadas: %d" % total)
    return total


if __name__ == "__main__":
    main()
