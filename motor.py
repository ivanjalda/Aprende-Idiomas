# -*- coding: utf-8 -*-
"""LinguaTurbo - Motor diario (solo libreria estandar de Python).

Cada dia, en GitHub Actions:
  1. Lee los 15 idiomas (lang_XX.json), las tecnicas y la biblioteca.
  2. Revisa que todo este bien (revisor). Si un idioma tiene un fallo, NO se rompe la web:
     se sigue usando la ultima version buena de ese idioma (autocorreccion) y se avisa.
  3. Genera el contenido del dia: pildora, palabra del dia de cada idioma, tecnica del dia,
     articulo del dia y las publicaciones para redes (Instagram, Facebook, TikTok, Pinterest, X, Telegram).
  4. Envia la pildora a Telegram si estan puestas las llaves (secretos de GitHub):
       TELEGRAM_TOKEN, TELEGRAM_CHAT_ES, TELEGRAM_CHAT_EN y (opcional) TELEGRAM_CHAT_PREMIUM.
  5. Guarda el estado del motor (estado.json) para el panel del administrador.
Si encuentra un ERROR grave, termina en rojo y GitHub avisa por correo al dueno.
"""
import json
import os
import sys
import hashlib
import urllib.request
import urllib.parse
from datetime import datetime, timezone, timedelta

AQUI = os.path.dirname(os.path.abspath(__file__))
WEB = os.environ.get("WEB_URL", "https://linguaturbo.com/")
CODIGOS = ["en", "es", "fr", "de", "it", "pt", "zh", "ja", "ko", "ar", "ru", "hi", "tr", "nl", "el"]
OBLIGATORIO = ["code", "flag", "name", "native", "intro", "verbs", "phrases", "patterns",
               "numbers", "exams", "tips", "plans", "false_friends"]
MINIMOS = {"verbs": 10, "phrases": 12, "patterns": 4, "numbers": 10, "exams": 1, "tips": 3}


def ruta(n, *mas):
    return os.path.join(AQUI, n, *mas)


def leer(n, defecto=None):
    try:
        with open(ruta(n), encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return defecto


def guardar(n, datos):
    tmp = ruta(n) + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
    os.replace(tmp, ruta(n))


def elegir(lista, semilla):
    if not lista:
        return None
    h = int(hashlib.sha256(semilla.encode("utf-8")).hexdigest(), 16)
    return lista[h % len(lista)]


# ------------------------------------------------------------------ revisor
def revisar_idioma(code, d):
    errores = []
    if not isinstance(d, dict):
        return ["no se puede leer el archivo"]
    for k in OBLIGATORIO:
        if k not in d:
            errores.append("falta '%s'" % k)
    for k, m in MINIMOS.items():
        if isinstance(d.get(k), list) and len(d[k]) < m:
            errores.append("'%s' tiene %d (minimo %d)" % (k, len(d[k]), m))
    for v in d.get("verbs", []) or []:
        if not v.get("w") or not v.get("es") or not v.get("en"):
            errores.append("hay un verbo incompleto")
            break
    for e in d.get("exams", []) or []:
        if not str(e.get("url", "")).startswith("https://"):
            errores.append("examen sin web segura: %s" % e.get("name"))
    return errores


def cargar_idiomas(estado):
    buenos = leer("ultima_version_buena.json", {}) or {}
    idiomas, avisos = {}, []
    for c in CODIGOS:
        d = leer("lang_%s.json" % c)
        err = revisar_idioma(c, d)
        if err:
            avisos.append({"nivel": "error", "idioma": c, "texto": "; ".join(err)})
            if c in buenos:
                idiomas[c] = buenos[c]
                avisos.append({"nivel": "arreglado", "idioma": c,
                               "texto": "se usa la ultima version buena (la web sigue funcionando)"})
        else:
            idiomas[c] = d
            buenos[c] = d
    guardar("ultima_version_buena.json", buenos)
    return idiomas, avisos


# ------------------------------------------------------------------ contenido del dia
def contenido_del_dia(idiomas, tecnicas, hoy):
    codes = [c for c in CODIGOS if c in idiomas]
    dia_n = (hoy - datetime(2026, 1, 1).date()).days
    c = codes[dia_n % len(codes)] if codes else None
    L = idiomas.get(c, {})
    verbo = elegir(L.get("verbs", []), "v" + str(hoy))
    frase = elegir(L.get("phrases", []), "f" + str(hoy))
    truco = elegir(L.get("tips", []), "t" + str(hoy))
    tec = elegir(tecnicas, "tec" + str(hoy))
    palabras = {}
    for cc in codes:
        p = elegir(idiomas[cc].get("phrases", []) + idiomas[cc].get("verbs", []), cc + str(hoy))
        if p:
            palabras[cc] = {"w": p.get("w"), "pron": p.get("pron", ""), "es": p.get("es"), "en": p.get("en")}
            if p.get("pron_en"):
                palabras[cc]["pron_en"] = p["pron_en"]  # pronunciacion para angloparlantes (web en ingles)
    pildora = {
        "idioma": c, "flag": L.get("flag"), "nombre": L.get("name"),
        "verbo": verbo, "frase": frase, "truco": truco,
        "tecnica": {"id": tec.get("id"), "titulo": tec.get("titulo"), "resumen": tec.get("resumen")} if tec else None,
    }
    return pildora, palabras


def articulo_del_dia(idiomas, pildora, hoy):
    L = idiomas.get(pildora["idioma"], {})
    n = L.get("name", {})
    plan = L.get("plans", {})
    ex = [e.get("name") for e in L.get("exams", [])][:4]
    verbos = ", ".join(v.get("w", "") for v in L.get("verbs", [])[:5])
    es = ("%s en 3 velocidades: tu plan para empezar hoy" % n.get("es", ""),
          "%s Hoy toca %s. %s\n\nEmpieza por los verbos que más se usan: %s. Con ellos ya puedes construir cientos de frases.\n\n"
          "Plan rápido (30 días): %s\n\nPlan medio (90 días): %s\n\nPlan tranquilo (6 meses): %s\n\nExámenes oficiales: %s."
          % (L.get("flag", ""), n.get("es", ""), (L.get("intro") or {}).get("es", ""), verbos,
             (plan.get("rapido") or {}).get("es", ""), (plan.get("medio") or {}).get("es", ""),
             (plan.get("lento") or {}).get("es", ""), ", ".join(ex)))
    en = ("%s at 3 speeds: your plan to start today" % n.get("en", ""),
          "%s Today's language is %s. %s\n\nStart with the most used verbs: %s. With them you can already build hundreds of sentences.\n\n"
          "Fast plan (30 days): %s\n\nMedium plan (90 days): %s\n\nRelaxed plan (6 months): %s\n\nOfficial exams: %s."
          % (L.get("flag", ""), n.get("en", ""), (L.get("intro") or {}).get("en", ""), verbos,
             (plan.get("rapido") or {}).get("en", ""), (plan.get("medio") or {}).get("en", ""),
             (plan.get("lento") or {}).get("en", ""), ", ".join(ex)))
    return {"fecha": str(hoy), "idioma": pildora["idioma"], "flag": L.get("flag"),
            "titulo": {"es": es[0], "en": en[0]}, "texto": {"es": es[1], "en": en[1]}}


def publicaciones_base(pildora, hoy):
    """Textos de la píldora del día (también para Telegram)."""
    v, f = pildora.get("verbo") or {}, pildora.get("frase") or {}
    n = pildora.get("nombre") or {}
    fl = pildora.get("flag") or ""
    tags_es = "#AprendeIdiomas #idiomas #aprenderidiomas #%s #estudiar" % (n.get("es", "").replace(" ", ""))
    tags_en = "#LearnLanguages #languagelearning #%s #studytips" % (n.get("en", "").replace(" ", ""))
    base_es = ("%s Píldora de %s\n\n🔑 Verbo: %s (%s) = %s\n💬 Frase: %s (%s) = %s\n\nAprende más gratis en %s"
               % (fl, n.get("es", ""), v.get("w", ""), v.get("pron", ""), v.get("es", ""),
                  f.get("w", ""), f.get("pron", ""), f.get("es", ""), WEB))
    base_en = ("%s %s daily pill\n\n🔑 Verb: %s (%s) = %s\n💬 Phrase: %s (%s) = %s\n\nLearn more for free at %s"
               % (fl, n.get("en", ""), v.get("w", ""), v.get("pron", ""), v.get("en", ""),
                  f.get("w", ""), f.get("pron", ""), f.get("en", ""), WEB))
    return {
        "fecha": str(hoy),
        "instagram": {"es": base_es + "\n\n" + tags_es, "en": base_en + "\n\n" + tags_en},
        "facebook": {"es": base_es, "en": base_en},
        "tiktok": {"es": base_es[:2000] + "\n" + tags_es, "en": base_en[:2000] + "\n" + tags_en},
        "pinterest": {"titulo_es": "%s %s: verbo y frase del día" % (fl, n.get("es", "")),
                      "titulo_en": "%s %s: verb and phrase of the day" % (fl, n.get("en", "")),
                      "es": base_es, "en": base_en, "enlace": WEB},
        "x": {"es": base_es[:240], "en": base_en[:240]},
        "telegram": {"es": base_es, "en": base_en},
    }


TEMAS = ["palabras", "examen", "reto", "pensar", "falsos", "premium", "premium"]


def tema_del_dia(hoy, pildora, palabras, idiomas):
    """Cada día de la semana un tema distinto, con su página de destino en inglés y en español."""
    tema = TEMAS[hoy.weekday()]
    es = en = ""
    enl_es, enl_en = WEB + "guias/", WEB + "guides/"
    if tema == "palabras" and palabras:
        filas = list(palabras.items())[:8]
        es = "🌍 «Palabra del día» en %d idiomas:\n" % len(filas) + "\n".join("%s %s = %s" % ((idiomas.get(c) or {}).get("flag", ""), p.get("w"), p.get("es")) for c, p in filas)
        en = "🌍 Word of the day in %d languages:\n" % len(filas) + "\n".join("%s %s = %s" % ((idiomas.get(c) or {}).get("flag", ""), p.get("w"), p.get("en")) for c, p in filas)
    elif tema == "examen":
        ex = (leer("examenes_resumen.json", {}) or {}).get("examenes", [])
        if ex:
            e = ex[(hoy.toordinal() // 7) % len(ex)]
            partes_es = ", ".join("%s %s%%" % (p["nombre"]["es"], p["peso"]) for p in e.get("partes", []) if p.get("peso"))
            partes_en = ", ".join("%s %s%%" % (p["nombre"]["en"], p["peso"]) for p in e.get("partes", []) if p.get("peso"))
            es = "🎓 Así es el %s%s.%s\nGuía completa gratis 👇" % (e["nombre"], (" (%d min)" % e["duracion_min"]) if e.get("duracion_min") else "", (" Peso oficial: " + partes_es + ".") if partes_es else "")
            en = "🎓 This is the %s%s.%s\nFree full guide 👇" % (e["nombre"], (" (%d min)" % e["duracion_min"]) if e.get("duracion_min") else "", (" Official weight: " + partes_en + ".") if partes_en else "")
            enl_es, enl_en = WEB + "guias/%s.html" % e["id"], WEB + "guides/%s.html" % e["id"]
    elif tema == "reto":
        r = leer("reto.json", {}) or {}
        q = (r.get("preguntas") or [None])[0]
        if q:
            es = "🏆 Reto del día %s: ¿qué significa «%s» (%s)? Responde en comentarios; mañana la solución." % (r.get("flag", ""), q.get("w"), q.get("pron", ""))
            en = "🏆 Daily challenge %s: what does «%s» (%s) mean? Answer in the comments; solution tomorrow." % (r.get("flag", ""), q.get("w"), q.get("pron_en") or q.get("pron", ""))
            enl_es, enl_en = WEB + "?lang=es", WEB + "?lang=en"
    elif tema == "pensar":
        m = (leer("metodo_cerebro.json", {}) or {}).get("pensar", [])
        if m:
            x = m[(hoy.toordinal() // 7) % len(m)]
            es = "🧠 Piensa en el idioma: %s. %s" % (x["titulo"]["es"], x["resumen"]["es"])
            en = "🧠 Think in the language: %s. %s" % (x["titulo"]["en"], x["resumen"]["en"])
            enl_es, enl_en = WEB + "guias/pensar-en-otro-idioma.html", WEB + "guides/how-to-think-in-another-language.html"
    elif tema == "falsos":
        L = idiomas.get(pildora.get("idioma"), {})
        ff = L.get("false_friends") or []
        if ff:
            x = ff[hoy.toordinal() % len(ff)]
            es = "⚠️ Trampa en %s: «%s» parece «%s», pero significa %s." % (L["name"]["es"], x.get("w"), x.get("looks_like_es"), x.get("real_es"))
            en = "⚠️ %s trap: «%s» looks like «%s», but it means %s." % (L["name"]["en"], x.get("w"), x.get("looks_like_es"), x.get("real_en"))
    if tema == "premium" or not es:
        tema = "premium"
        es = "📄 Descarga gratis la muestra de nuestra guía Premium: verbos, frases, plan de estudio y examen oficial, con gráficos."
        en = "📄 Download the free sample of our Premium guide: verbs, phrases, study plan and official exam, with charts."
        enl_es, enl_en = WEB + "?lang=es#premium", WEB + "?lang=en#premium"
    return {"tema": tema, "es": es, "en": en, "enlace_es": enl_es, "enlace_en": enl_en}


def publicaciones(pildora, hoy, tema=None):
    """Textos listos para cada red social (salen solos tras la revisión, con botón de veto en Telegram)."""
    base = publicaciones_base(pildora, hoy)
    if tema:
        tags_es = "#AprendeIdiomas #idiomas #aprenderingles #LinguaTurbo"
        tags_en = "#LearnLanguages #languagelearning #learnspanish #LinguaTurbo"
        t_es = "%s\n\n%s" % (tema["es"], tema["enlace_es"])
        t_en = "%s\n\n%s" % (tema["en"], tema["enlace_en"])
        base["tema"] = tema["tema"]
        base["veto"] = True
        base["instagram"] = {"es": t_es + "\n\n" + tags_es, "en": t_en + "\n\n" + tags_en}
        base["facebook"] = {"es": t_es, "en": t_en}
        base["tiktok"] = {"es": t_es[:2000] + "\n" + tags_es, "en": t_en[:2000] + "\n" + tags_en}
        base["pinterest"].update({"es": t_es, "en": t_en, "enlace": tema["enlace_en"], "enlace_es": tema["enlace_es"]})
        base["x"] = {"es": t_es[:270], "en": t_en[:270]}
    return base


# ------------------------------------------------------------------ telegram
def telegram(chat, texto):
    token = os.environ.get("TELEGRAM_TOKEN", "").strip()
    if not token or not chat:
        return None
    dueno = (os.environ.get("TELEGRAM_CHAT_OWNER") or os.environ.get("TELEGRAM_CHAT_ID") or "").strip()
    if dueno and str(chat).strip() == dueno:
        # el aviso al dueño (con el boton «No publicar») lo envia el kit: un solo aviso por publicacion
        print("Telegram: ese chat es el del dueño; el aviso lo envia el kit (un solo aviso).")
        return True
    datos = urllib.parse.urlencode({"chat_id": chat, "text": texto, "disable_web_page_preview": "false"}).encode()
    try:
        with urllib.request.urlopen("https://api.telegram.org/bot%s/sendMessage" % token, data=datos, timeout=30) as r:
            return json.loads(r.read().decode()).get("ok", False)
    except Exception as ex:
        print("Telegram: no se pudo enviar (%s)" % ex.__class__.__name__)
        return False


# ------------------------------------------------------------------ paginas para Google (una por idioma)
SLUG = {"en": "ingles", "es": "espanol", "fr": "frances", "de": "aleman", "it": "italiano", "pt": "portugues",
        "zh": "chino", "ja": "japones", "ko": "coreano", "ar": "arabe", "ru": "ruso", "hi": "hindi",
        "tr": "turco", "nl": "neerlandes", "el": "griego"}


def h(s):
    return (str(s or "")).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def alternas(c, d, url):
    """Enlaza la página en español con su guía en inglés (para Google y Bing)."""
    try:
        import guias_busqueda
        en = WEB + "guides/%s.html" % guias_busqueda.slug_en(d)
        return '<link rel="alternate" hreflang="es" href="%s"><link rel="alternate" hreflang="en" href="%s">' % (url, en)
    except Exception:
        return ""


def enlace_ingles(d):
    """Enlace visible a la guía en inglés (para quien llega desde EE. UU. a la página en español)."""
    try:
        import guias_busqueda
        return ('<p style="margin:12px 0 0"><a style="color:#fff;font-weight:600;text-decoration:underline" href="guides/%s.html" hreflang="en" lang="en">🇺🇸 Read this page in English →</a></p>'
                % guias_busqueda.slug_en(d))
    except Exception:
        return ""


def pagina_idioma(c, d):
    n = d.get("name", {}).get("es", c)
    titulo = "Aprende %s rápido y gratis: verbos, frases y exámenes" % n
    if len(titulo) > 65:  # el motor de SEO pide 30-65 caracteres (p. ej. «Árabe (estándar moderno)»)
        titulo = "Aprende %s rápido y gratis: verbos, frases y exámenes" % n.split(" (")[0]
    examenes = [e.get("name", "").split(" (")[0] for e in d.get("exams", [])]
    for k in (3, 2, 1, 0):  # descripción de 70-160 caracteres (lo pide el motor de SEO)
        desc = "%s desde cero: %d verbos clave y %d frases con pronunciación, plan de estudio y exámenes oficiales%s." % (
            n, len(d.get("verbs", [])), len(d.get("phrases", [])), " (%s)" % ", ".join(examenes[:k]) if k and examenes else "")
        if len(desc) <= 160:
            break
    filas = lambda lista: "".join("<tr><td><b>%s</b></td><td>%s</td><td>%s</td></tr>" % (h(x.get("w")), h(x.get("pron")), h(x.get("es"))) for x in lista)
    pl = d.get("plans", {})
    ex = "".join("<li><b>%s</b> (%s) · %s · <a href=\"%s\" rel=\"noopener\">web oficial</a></li>" % (h(e.get("name")), h(e.get("body")), h(e.get("levels")), h(e.get("url"))) for e in d.get("exams", []))
    trucos = "".join("<li>%s</li>" % h((t or {}).get("es")) for t in d.get("tips", []))
    url = WEB + SLUG[c] + ".html"
    # imagen propia del idioma (la crea el motor og_idiomas); si aun no existe, la de siempre
    og_url = WEB + ("img/og/%s.png" % c if os.path.isfile(ruta("img", "og", "%s.png" % c)) else "og.png")
    ld = json.dumps({"@context": "https://schema.org", "@type": "Course", "name": "Aprende %s" % n, "description": desc, "inLanguage": "es",
                     "provider": {"@type": "Organization", "name": "LinguaTurbo", "url": WEB, "logo": WEB + "logo.png"},
                     "isAccessibleForFree": True}, ensure_ascii=False)
    return """<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s</title><meta name="description" content="%s"><link rel="canonical" href="%s">%s
<meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:image" content="%s"><meta property="og:url" content="%s">
<link rel="icon" type="image/svg+xml" href="logo.svg"><link rel="stylesheet" href="style.css?v=3"><script type="application/ld+json">%s</script></head>
<body><header class="top"><div class="wrap top-in"><a class="brand" href="./"><img src="logo.svg" alt="LinguaTurbo"><span>LinguaTurbo<small>Aprende rápido, directo y sencillo</small></span></a>
<nav class="menu"><a href="./">Inicio</a><a href="./#idioma/%s">Curso interactivo</a><a href="./#examenes">Exámenes</a><a href="./#entrenador/%s">Entrenador</a></nav></div></header>
<main><div class="wrap"><div class="hero"><h1>%s Aprende %s rápido y gratis</h1><p>%s</p><a class="btn acc" href="./#idioma/%s">🎧 Abrir el curso con audio</a> <a class="btn" href="./#entrenador/%s">🧠 Entrenar ahora</a>%s</div>
<div class="card" style="border-color:var(--pri);margin-bottom:18px"><h2>🚀 Empieza gratis hoy</h2><p>Gratis para siempre: los 15 idiomas, retos con rachas, entrenador con repaso inteligente, test con reloj y resúmenes de exámenes oficiales. Sin tarjeta.</p><p class="muted">Premium añade guías PDF, audios propios, plan para tu examen y Telegram personal.</p><a class="btn pri" href="./?lang=es#cuenta">Crear mi cuenta gratis</a> <a class="btn" href="./?lang=es#simulacro">⏱️ Hacer el test con reloj</a> <a class="btn" href="./?lang=es#premium">⭐ Ver Premium</a></div>
<div class="grid2"><div>
<div class="card"><h2>Por qué aprender %s</h2><p>%s</p></div>
<div class="card"><h2>Verbos clave de %s para principiantes</h2><table class="t"><tr><th>Verbo</th><th>Pronunciación</th><th>Significado</th></tr>%s</table></div>
<div class="card"><h2>Las frases más usadas en %s</h2><table class="t"><tr><th>Frase</th><th>Pronunciación</th><th>Significado</th></tr>%s</table></div>
<div class="card"><h2>Cómo aprender %s desde cero: plan de estudio</h2><p><b>⚡ Rápido (30 días):</b> %s</p><p><b>⚖️ Medio (90 días):</b> %s</p><p><b>🌱 Tranquilo (6 meses):</b> %s</p><p><a class="btn pri" href="./?lang=es#cuenta">Empezar mi plan gratis</a></p></div>
</div><aside><div class="card" style="border-color:var(--pri)"><h3>👤 Únete gratis</h3><p class="muted">Guarda favoritos, sigue tu progreso y entrena con repaso inteligente.</p><a class="btn pri" href="./?lang=es#cuenta">Crear mi cuenta gratis</a></div><div class="card"><h2>Exámenes oficiales</h2><ul>%s</ul></div><div class="card"><h2>Trucos</h2><ul>%s</ul></div>
<div class="card"><h2>Más idiomas</h2>%s</div></aside></div></div></main>
<footer><div class="wrap"><div class="copy">© Community16 LLC · 500 4th St NW, Suite 102 #1327, Albuquerque, NM 87102, USA · <a href="mailto:info@linguaturbo.com">info@linguaturbo.com</a> · <a href="privacidad.html">Privacidad</a> · <a href="legal.html">Aviso legal</a> · <a href="cookies.html">Cookies</a></div></div></footer></body></html>""" % (
        h(titulo), h(desc), url, alternas(c, d, url), h(titulo), h(desc), og_url, url, ld, c, c, d.get("flag", ""), h(n), h(desc), c, c, enlace_ingles(d),
        h(n), h((d.get("intro") or {}).get("es")), h(n), filas(d.get("verbs", [])), h(n), filas(d.get("phrases", [])), h(n),
        h((pl.get("rapido") or {}).get("es")), h((pl.get("medio") or {}).get("es")), h((pl.get("lento") or {}).get("es")), ex, trucos,
        " ".join('<a class="tag" href="%s.html">%s</a>' % (SLUG[k], h(v.get("name", {}).get("es"))) for k, v in sorted(IDIOMAS_ACT.items()) if k != c))


IDIOMAS_ACT = {}


def generar_paginas(idiomas):
    IDIOMAS_ACT.clear()
    IDIOMAS_ACT.update(idiomas)
    for c, d in idiomas.items():
        with open(ruta(SLUG[c] + ".html"), "w", encoding="utf-8") as f:
            f.write(pagina_idioma(c, d))
    return [SLUG[c] + ".html" for c in idiomas]


# ------------------------------------------------------------------ MOTOR DE MANTENIMIENTO (busca errores y los arregla solo)
import subprocess
ARCHIVOS_WEB = ["index.html", "app.js", "style.css", "logo.svg", "logo.png", "favicon.png", "icon-192.png", "og.png",
                "manifest.json", "robots.txt", "privacidad.html", "legal.html", "cookies.html", "tecnicas.json", "biblioteca.json"]


def git(*a):
    try:
        return subprocess.run(["git"] + list(a), cwd=AQUI, capture_output=True, text=True, timeout=60)
    except Exception:
        return None


def restaurar(nombre):
    """Recupera la ultima version buena de un archivo desde el historial de GitHub."""
    r = git("log", "--format=%H", "-n", "15", "--", nombre)
    if not r or r.returncode != 0:
        return False
    for sha in r.stdout.split():
        c = git("show", "%s:%s" % (sha, nombre))
        if c and c.returncode == 0 and c.stdout.strip():
            if nombre.endswith(".json"):
                try:
                    json.loads(c.stdout)
                except Exception:
                    continue
            with open(ruta(nombre), "w", encoding="utf-8") as f:
                f.write(c.stdout)
            return True
    return False


def comprobar_url(u):
    try:
        req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (AprendeIdiomas revisor)"})
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status < 400
    except urllib.error.HTTPError as e:
        return e.code in (401, 403, 405, 429)   # la web existe aunque no deje entrar a robots
    except Exception:
        return False


def mantenimiento(hoy):
    informe = {"fecha": str(hoy), "revisado": 0, "arreglado": [], "pendiente": [], "enlaces_rotos": []}
    # 1) archivos de la web: si falta uno o esta vacio, se recupera del historial
    for n in ARCHIVOS_WEB:
        informe["revisado"] += 1
        p = ruta(n)
        mal = (not os.path.exists(p)) or os.path.getsize(p) == 0
        if not mal and n.endswith(".json"):
            try:
                json.load(open(p, encoding="utf-8"))
            except Exception:
                mal = True
        if mal:
            (informe["arreglado"] if restaurar(n) else informe["pendiente"]).append(n)
    # 2) todos los datos .json deben poder leerse
    for n in sorted(os.listdir(AQUI)):
        if n.endswith(".json") and n not in ARCHIVOS_WEB:
            informe["revisado"] += 1
            try:
                json.load(open(ruta(n), encoding="utf-8"))
            except Exception:
                (informe["arreglado"] if restaurar(n) else informe["pendiente"]).append(n)
    # 3) los enlaces a webs oficiales y recursos (una vez por semana, los lunes, o si se pide)
    if hoy.weekday() == 0 or os.environ.get("REVISAR_ENLACES"):
        urls = set()
        for c in CODIGOS:
            for e in (leer("lang_%s.json" % c, {}) or {}).get("exams", []):
                urls.add(e.get("url"))
        for b in leer("biblioteca.json", []) or []:
            urls.add(b.get("url"))
        for u in sorted(x for x in urls if x):
            if not comprobar_url(u):
                informe["enlaces_rotos"].append(u)
    else:
        prev = leer("mantenimiento.json", {}) or {}
        informe["enlaces_rotos"] = prev.get("enlaces_rotos", [])
    # 4) la web publicada responde
    informe["web_en_linea"] = comprobar_url(WEB)
    guardar("mantenimiento.json", informe)
    return informe


# ------------------------------------------------------------------ MOTOR DE MEJORA DIARIA (la web crece cada dia)
def reto_del_dia(idiomas, hoy):
    """5 preguntas nuevas cada dia, de un idioma distinto."""
    codes = [c for c in CODIGOS if c in idiomas]
    c = codes[((hoy - datetime(2026, 1, 1).date()).days + 7) % len(codes)]
    L = idiomas[c]
    pool = [x for x in L.get("verbs", []) + L.get("phrases", []) if x.get("w") and x.get("es")]
    preguntas = []
    for i in range(min(5, len(pool))):
        ok = elegir(pool, "reto%s%d" % (hoy, i))
        malas = [x for x in pool if x is not ok]
        opciones = [ok] + [elegir(malas, "m%s%d%d" % (hoy, i, k)) for k in range(3)]
        vistos, ops = set(), []
        for o in opciones:
            if o and o.get("w") not in vistos:
                vistos.add(o.get("w"))
                ops.append(o)
        ops.sort(key=lambda o: hashlib.md5((o.get("w", "") + str(hoy)).encode()).hexdigest())
        q = {"w": ok.get("w"), "pron": ok.get("pron", ""),
             "opciones": [{"es": o.get("es"), "en": o.get("en"), "ok": o is ok} for o in ops]}
        if ok.get("pron_en"):
            q["pron_en"] = ok["pron_en"]  # pronunciacion para angloparlantes (web en ingles)
        preguntas.append(q)
    return {"fecha": str(hoy), "idioma": c, "flag": L.get("flag"), "nombre": L.get("name"), "preguntas": preguntas}


# Modelos de Gemini en orden (Google retira modelos para cuentas nuevas: 404). GEMINI_MODELS (separados por comas) los cambia.
MODELOS_GEMINI = ["gemini-3.5-flash-lite", "gemini-3.6-flash", "gemini-3.1-flash-lite", "gemini-flash-lite-latest", "gemini-flash-latest"]


def gemini(prompt):
    """Opcional y gratis: si existe el secreto GEMINI_API_KEY, Gemini escribe contenido nuevo cada dia."""
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        return None
    cuerpo = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode()
    for modelo in list(dict.fromkeys([m.strip() for m in [os.environ.get("GEMINI_MODEL", "")] + os.environ.get("GEMINI_MODELS", "").split(",") if m.strip()]
                         + MODELOS_GEMINI)):
        url = "https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent?key=%s" % (modelo, key)
        try:
            req = urllib.request.Request(url, data=cuerpo, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=90) as r:
                d = json.loads(r.read().decode())
            return d["candidates"][0]["content"]["parts"][0]["text"]
        except urllib.error.HTTPError as ex:
            print("Gemini %s: HTTP %s" % (modelo, ex.code))
            if ex.code in (400, 403, 404, 429, 500, 503):
                continue  # modelo retirado, sin cuota u ocupado: el siguiente
            return None
        except Exception as ex:
            print("Gemini: sin respuesta (%s)" % ex.__class__.__name__)
            return None
    return None


def crecer_contenido(idiomas, hoy):
    """Cada dia: el idioma con menos frases recibe 5 frases nuevas escritas por Gemini.
    Solo se guardan si pasan el control de calidad (campos completos, sin repetir, tamano razonable)."""
    if not os.environ.get("GEMINI_API_KEY"):
        return None
    c = min((x for x in CODIGOS if x in idiomas), key=lambda x: len(idiomas[x].get("phrases", [])))
    d = leer("lang_%s.json" % c)
    if not d or len(d.get("phrases", [])) >= 300:
        return None
    nombre = d.get("name", {}).get("es", c)
    ya = {p.get("w", "").strip().lower() for p in d.get("phrases", [])}
    txt = gemini("Eres profesor nativo de %s. Escribe 5 frases nuevas, muy útiles y frecuentes en la vida diaria "
                 "(viajes, trabajo, compras, médico, amigos), distintas de estas: %s. Devuelve SOLO una lista JSON de 5 "
                 "objetos con las claves w (frase en %s), pron (pronunciación sencilla para hispanohablantes), "
                 "es (traducción al español) y en (traducción al inglés)."
                 % (nombre, "; ".join(list(ya)[:60]), nombre))
    if not txt:
        return None
    try:
        lista = json.loads(txt[txt.find("["): txt.rfind("]") + 1])
    except Exception:
        return None
    buenas = []
    for p in lista if isinstance(lista, list) else []:
        if not isinstance(p, dict):
            continue
        p = {k: str(p.get(k, "")).strip() for k in ("w", "pron", "es", "en")}
        if p["w"] and p["es"] and p["en"] and len(p["w"]) <= 120 and p["w"].lower() not in ya:
            buenas.append(p)
            ya.add(p["w"].lower())
    if not buenas:
        return None
    d["phrases"] = d.get("phrases", []) + buenas[:5]
    if revisar_idioma(c, d):
        return None
    guardar("lang_%s.json" % c, d)
    idiomas[c] = d
    return "%d frases nuevas de %s" % (len(buenas[:5]), nombre)


def mejora_diaria(idiomas, hoy, estado_prev):
    mejoras = leer("mejoras.json", {}) or {}
    hechas = mejoras.get("hechas", [])
    nuevas = []
    # 0) la web crece: frases nuevas cada dia (con Gemini)
    crec = crecer_contenido(idiomas, hoy)
    if crec:
        nuevas.append(crec)
    # a) reto del dia (contenido nuevo cada dia)
    guardar("reto.json", reto_del_dia(idiomas, hoy))
    nuevas.append("Reto del día nuevo (5 preguntas)")
    # b) articulo extra escrito por Gemini, si esta conectado
    pildora = (leer("hoy.json", {}) or {}).get("pildora", {})
    nombre = (pildora.get("nombre") or {}).get("es", "idiomas")
    txt = gemini("Eres redactor de la web LinguaTurbo. Escribe un artículo práctico y original de unas 350 palabras "
                 "en español sobre cómo aprender %s más rápido, con consejos concretos y sin inventar datos ni cifras. "
                 "Devuelve solo JSON con las claves titulo_es, texto_es, titulo_en, texto_en (texto_en es la traducción al inglés). "
                 "Separa los párrafos con \\n\\n." % nombre)
    if txt:
        try:
            j = json.loads(txt[txt.find("{"): txt.rfind("}") + 1])
            arts = leer("articulos.json", []) or []
            arts.insert(0, {"fecha": str(hoy) + "-ia", "idioma": pildora.get("idioma"), "flag": pildora.get("flag"),
                            "titulo": {"es": j["titulo_es"], "en": j["titulo_en"]}, "texto": {"es": j["texto_es"], "en": j["texto_en"]}})
            guardar("articulos.json", arts[:90])
            nuevas.append("Artículo nuevo escrito por IA")
        except Exception:
            pass
    # c) ideas de mejora para el panel del administrador
    ideas = []
    for c in CODIGOS:
        d = idiomas.get(c, {})
        if len(d.get("phrases", [])) < 30:
            ideas.append("Ampliar las frases de %s (ahora %d)" % ((d.get("name") or {}).get("es", c), len(d.get("phrases", []))))
    m = leer("mantenimiento.json", {}) or {}
    for u in m.get("enlaces_rotos", [])[:5]:
        ideas.append("Revisar enlace que no responde: %s" % u)
    if not os.environ.get("TELEGRAM_TOKEN"):
        ideas.append("Conectar el bot de Telegram para publicar solo cada día")
    if not os.environ.get("GEMINI_API_KEY"):
        ideas.append("Conectar Gemini (gratis) para que la web escriba un artículo nuevo cada día")
    sug = gemini("Eres consultor de crecimiento de la web educativa LinguaTurbo (15 idiomas, exámenes oficiales, "
                 "entrenador, blog, plan gratis y Premium). Da 3 ideas concretas, gratuitas y realistas para conseguir más "
                 "suscriptores esta semana. Solo una línea por idea, en español, sin numerar.")
    if sug:
        ideas = [x.strip("-• ").strip() for x in sug.splitlines() if x.strip()][:3] + ideas
    hechas.insert(0, {"fecha": str(hoy), "hecho": nuevas})
    mejoras = {"fecha": str(hoy), "ideas": ideas[:12], "hechas": hechas[:30],
               "crecimiento": (mejoras.get("crecimiento", []) + [{"fecha": str(hoy), "articulos": len(leer("articulos.json", []) or [])}])[-60:]}
    guardar("mejoras.json", mejoras)
    return mejoras


# ------------------------------------------------------------------ Bing y otros buscadores (IndexNow, gratis y sin cuenta)
INDEXNOW_KEY = "7f3c9a1e5b2d48c6a0e1f4b7d9c2e8a5"


def avisar_indexnow(urls):
    """Avisa a Bing (y Yandex, Seznam...) de las paginas de la web para que las lean antes."""
    try:
        p = ruta(INDEXNOW_KEY + ".txt")
        if not os.path.exists(p):
            with open(p, "w", encoding="utf-8") as f:
                f.write(INDEXNOW_KEY)
        host = urllib.parse.urlparse(WEB).netloc
        datos = json.dumps({"host": host, "key": INDEXNOW_KEY, "keyLocation": WEB + INDEXNOW_KEY + ".txt",
                            "urlList": urls[:10000]}).encode()
        req = urllib.request.Request("https://api.indexnow.org/indexnow", data=datos,
                                     headers={"Content-Type": "application/json; charset=utf-8"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status in (200, 202)
    except Exception as ex:
        print("IndexNow: sin respuesta (%s)" % ex.__class__.__name__)
        return False


# ------------------------------------------------------------------ principal
def main():
    ahora = datetime.now(timezone.utc)
    hoy = (ahora + timedelta(hours=1)).date()   # hora de Madrid (aprox.)
    estado = leer("estado.json", {}) or {}
    mant = mantenimiento(hoy)
    idiomas, avisos = cargar_idiomas(estado)
    for n in mant["arreglado"]:
        avisos.append({"nivel": "arreglado", "idioma": "-", "texto": "%s estaba dañado y se ha recuperado solo" % n})
    for n in mant["pendiente"]:
        avisos.append({"nivel": "error", "idioma": "-", "texto": "%s esta dañado y no se pudo recuperar" % n})
    for u in mant["enlaces_rotos"]:
        avisos.append({"nivel": "pendiente", "idioma": "-", "texto": "enlace que no responde: %s" % u})
    tecnicas = leer("tecnicas.json", []) or []
    biblioteca = leer("biblioteca.json", []) or []
    if not tecnicas:
        avisos.append({"nivel": "error", "idioma": "-", "texto": "no se pudo leer tecnicas.json"})
    if not biblioteca:
        avisos.append({"nivel": "error", "idioma": "-", "texto": "no se pudo leer biblioteca.json"})

    # indice de idiomas para la portada
    indice = []
    tot = {"verbos": 0, "frases": 0, "estructuras": 0, "examenes": 0, "trucos": 0}
    for c in CODIGOS:
        d = idiomas.get(c)
        if not d:
            continue
        tot["verbos"] += len(d.get("verbs", []))
        tot["frases"] += len(d.get("phrases", []))
        tot["estructuras"] += len(d.get("patterns", []))
        tot["examenes"] += len(d.get("exams", []))
        tot["trucos"] += len(d.get("tips", []))
        indice.append({"code": c, "flag": d.get("flag"), "name": d.get("name"), "native": d.get("native"),
                       "speakers_millions": d.get("speakers_millions"), "difficulty": d.get("difficulty"),
                       "fsi_hours": d.get("fsi_hours"), "script": d.get("script"),
                       "exams": [e.get("name") for e in d.get("exams", [])]})
    guardar("idiomas.json", {"actualizado": ahora.strftime("%Y-%m-%d %H:%M UTC"), "idiomas": indice, "totales": tot})

    # contenido del dia (solo una vez al dia)
    hoy_prev = leer("hoy.json", {}) or {}
    nuevo_dia = hoy_prev.get("fecha") != str(hoy)
    pildora, palabras = contenido_del_dia(idiomas, tecnicas, hoy)
    art = articulo_del_dia(idiomas, pildora, hoy)
    guardar("hoy.json", {"fecha": str(hoy), "pildora": pildora, "palabras": palabras, "articulo": art})

    arts = leer("articulos.json", []) or []
    arts = [a for a in arts if a.get("fecha") != str(hoy)]
    arts.insert(0, art)
    guardar("articulos.json", arts[:60])

    pub = publicaciones(pildora, hoy, tema_del_dia(hoy, pildora, palabras, idiomas))
    hist = leer("publicaciones.json", {}) or {}
    pasadas = [p for p in hist.get("historial", []) if p.get("fecha") != str(hoy)]
    guardar("publicaciones.json", {"hoy": pub, "historial": ([pub] + pasadas)[:30]})

    # telegram (una vez al dia)
    tg = estado.get("telegram", {})
    if nuevo_dia or tg.get("fecha") != str(hoy):
        r_es = telegram(os.environ.get("TELEGRAM_CHAT_ES", "").strip(), pub["telegram"]["es"])
        r_en = telegram(os.environ.get("TELEGRAM_CHAT_EN", "").strip(), pub["telegram"]["en"])
        premium = os.environ.get("TELEGRAM_CHAT_PREMIUM", "").strip()
        r_pr = None
        if premium:
            L = idiomas.get(pildora["idioma"], {})
            extra = "\n\n⭐ PREMIUM\n" + "\n".join("• %s (%s) = %s" % (p.get("w"), p.get("pron", ""), p.get("es"))
                                                  for p in L.get("phrases", [])[:10])
            r_pr = telegram(premium, pub["telegram"]["es"] + extra)
        tg = {"fecha": str(hoy), "es": r_es, "en": r_en, "premium": r_pr}
        if r_es is None and r_en is None:
            avisos.append({"nivel": "pendiente", "idioma": "-",
                           "texto": "Telegram aun sin conectar (faltan las llaves del bot)"})
        elif r_es is False or r_en is False:
            avisos.append({"nivel": "error", "idioma": "-", "texto": "Telegram no acepto el envio"})

    # sitemap para Google y Bing
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    paginas = generar_paginas(idiomas)
    try:
        import guias_busqueda
        guias_busqueda.main()
    except Exception as ex:
        print("Guías de búsqueda: no se pudieron regenerar (%s)" % ex)
    for carpeta in ("guides", "guias"):
        if os.path.isdir(ruta(carpeta)):
            paginas += ["%s/%s" % (carpeta, n) if n != "index.html" else carpeta + "/" for n in sorted(os.listdir(ruta(carpeta))) if n.endswith(".html")]
            for sub in sorted(os.listdir(ruta(carpeta))):      # subcarpetas (guides/say, guias/decir: motores_extra.py)
                if os.path.isdir(ruta(carpeta, sub)):
                    paginas += ["%s/%s/%s" % (carpeta, sub, n) if n != "index.html" else "%s/%s/" % (carpeta, sub)
                                for n in sorted(os.listdir(ruta(carpeta, sub))) if n.endswith(".html")]
    for u in ["", "privacidad.html", "legal.html", "cookies.html"] + paginas:
        sm.append("<url><loc>%s%s</loc><lastmod>%s</lastmod></url>" % (WEB, u, hoy))
    sm.append("</urlset>")
    with open(ruta("sitemap.xml"), "w", encoding="utf-8") as f:
        f.write("\n".join(sm) + "\n")

    mej = mejora_diaria(idiomas, hoy, estado)

    # avisar a Bing una vez al dia con todas las paginas
    if nuevo_dia and not os.environ.get("SIN_RED"):
        estado_ix = avisar_indexnow([WEB + u for u in ["", "privacidad.html", "legal.html"] + paginas])
        print("IndexNow (Bing):", "avisado" if estado_ix else "no disponible hoy")

    # estado para el panel del administrador
    errores = [a for a in avisos if a["nivel"] == "error"]
    ejec = estado.get("ejecuciones", [])
    ejec.insert(0, {"cuando": ahora.strftime("%Y-%m-%d %H:%M UTC"), "ok": not errores, "avisos": len(avisos)})
    estado = {
        "ultima_ejecucion": ahora.strftime("%Y-%m-%d %H:%M UTC"),
        "web": WEB,
        "motores": [
            {"id": "contenido", "es": "Motor de contenido (15 idiomas)", "en": "Content engine (15 languages)",
             "ok": len(idiomas) == len(CODIGOS), "dato": "%d/%d idiomas" % (len(idiomas), len(CODIGOS))},
            {"id": "revisor", "es": "Revisor y autocorrección", "en": "Checker and self-repair",
             "ok": not errores, "dato": "%d avisos" % len(avisos)},
            {"id": "pildora", "es": "Píldora y artículo del día", "en": "Daily pill and article",
             "ok": True, "dato": str(hoy)},
            {"id": "redes", "es": "Publicaciones para redes", "en": "Social media posts",
             "ok": True, "dato": "Instagram, Facebook, TikTok, Pinterest, X"},
            {"id": "telegram", "es": "Envío a Telegram", "en": "Telegram sending",
             "ok": bool(tg.get("es") or tg.get("en")), "dato": "conectado" if (tg.get("es") or tg.get("en")) else "pendiente de llaves"},
            {"id": "mantenimiento", "es": "Mantenimiento automático", "en": "Automatic maintenance",
             "ok": not mant["pendiente"], "dato": "%d archivos revisados, %d arreglados, web %s" % (mant["revisado"], len(mant["arreglado"]), "en línea" if mant.get("web_en_linea") else "sin comprobar")},
            {"id": "mejora", "es": "Mejora diaria", "en": "Daily improvement",
             "ok": True, "dato": ", ".join((mej.get("hechas") or [{}])[0].get("hecho", []))},
            {"id": "seo", "es": "Google y Bing (mapa del sitio)", "en": "Google and Bing (sitemap)",
             "ok": True, "dato": "sitemap.xml + 15 paginas de idiomas"},
        ],
        "totales": dict(tot, idiomas=len(idiomas), tecnicas=len(tecnicas), recursos=len(biblioteca), articulos=len(arts[:60])),
        "telegram": tg,
        "avisos": avisos,
        "ejecuciones": ejec[:30],
    }
    guardar("estado.json", estado)
    print("Motor terminado: %d idiomas, %d avisos (%d errores)." % (len(idiomas), len(avisos), len(errores)))
    for a in avisos:
        print(" - [%s] %s: %s" % (a["nivel"], a["idioma"], a["texto"]))
    if errores:
        sys.exit(1)


if __name__ == "__main__":
    main()
