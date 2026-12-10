# -*- coding: utf-8 -*-
"""Motores b01-b13 del Equipo Babel: sacan partido a los datos propios de LinguaTurbo (15 idiomas, exámenes, audios, podcast, Premium)."""
import glob, json, os, re, threading, unicodedata
from collections import Counter, defaultdict
from nucleo import *
from base2 import *
from ventas_seo import _cubre

_L = threading.Lock()


def _langs():
    with _L:
        if not hasattr(_langs, "c"):
            c = {}
            for f in sorted(glob.glob(str(RAIZ / "lang_*.json"))):
                j = leer(f)
                if isinstance(j, dict) and j.get("code"): c[j["code"]] = j
            _langs.c = c
    return _langs.c


def _exam_res():
    return (leer(RAIZ / "examenes_resumen.json", {}) or {}).get("examenes", [])


def _asc(t):
    return re.sub(r"[^a-z0-9]+", "", unicodedata.normalize("NFD", t.lower()).encode("ascii", "ignore").decode())


def _pag_idioma(l, idi):
    """Página propia del idioma en español (raíz) o inglés (guides/learn-*), si existe."""
    ps = {p.ruta: p for p in indexables()}
    if idi == "es":
        return ps.get(f"{_asc(l['name']['es'])}.html")
    n = l["name"]["en"].lower().split()[0]
    return next((p for r, p in sorted(ps.items()) if r.startswith("guides/learn-") and n in r), None)


def _top_idiomas(n):
    return sorted(_langs().values(), key=lambda l: (-l.get("speakers_millions", 0), l["code"]))[:n]


@motor("b01_examenes_sin_guia", "Exámenes sin guía propia", "contenido", venta=True, desc="Cruza los exámenes oficiales de los 15 idiomas con las guías publicadas y lista los que no tienen página, por número de hablantes del idioma.")
def b01():
    ps = indexables(); falta = []; total = 0
    for l in _langs().values():
        for e in l.get("exams", []):
            total += 1; corto = re.sub(r"\s*\(.*", "", e["name"]).strip()
            mejor = max((_cubre(p, corto) for p in ps), default=0)
            if mejor < 0.6: falta.append((l.get("speakers_millions", 0), l["name"]["es"], e["name"], e.get("levels", ""), e.get("url", ""), round(mejor * 100)))
    falta.sort(key=lambda x: (-x[0], x[2]))
    w("contenido", "examenes_sin_guia.md", "Exámenes sin guía propia", f"Exámenes en los datos de idiomas: {total}; sin página que los cubra: {len(falta)}.\n\n" + "\n".join(f"- {n} · {e} ({lv}) → fuente: {u} (cobertura actual {c} %)" for _, n, e, lv, u, c in falta[:60]) + "\n")
    if falta: accion(3, f"{len(falta)} exámenes oficiales sin guía propia; empezar por {falta[0][2][:50]}.", venta=True, motor_id="b01")
    return R(f"{len(falta)} exámenes sin guía de {total}", len(falta), 1 if falta else 0)


def _tabla(cab, filas):
    return "<table><tr>" + "".join(f"<th>{esc(c)}</th>" for c in cab) + "</tr>" + "".join("<tr>" + "".join(f"<td>{esc(x)}</td>" for x in f) + "</tr>" for f in filas) + "</table>"


@motor("b02_frases_viaje_landing", "Páginas de frases de viaje", "seo", venta=True, desc="Escribe el borrador de la página «frases de viaje en <idioma>» (20 frases con pronunciación y traducción) para los idiomas más hablados, 2 por día, en español e inglés.")
def b02():
    top = rota(_top_idiomas(10), 2, 2); n = 0
    for l in top:
        fr = l.get("phrases", [])[:20]
        if len(fr) < 10: continue
        for idi in ("es", "en"):
            nom = l["name"][idi]; rel = _pag_idioma(l, idi)
            t = f"Frases de viaje en {nom.lower()}: 20 imprescindibles con pronunciación" if idi == "es" else f"Essential {nom} travel phrases: 20 must-know with pronunciation"
            cuerpo = ("<p>Las frases que más se usan al viajar, con su pronunciación figurada y su significado.</p>" if idi == "es" else "<p>The most useful phrases for travelling, with a simple pronunciation guide and their meaning.</p>") + _tabla([l["native"], "Pronunciación" if idi == "es" else "Pronunciation", "Significado" if idi == "es" else "Meaning"], [(x["w"], x.get("pron", ""), x[idi]) for x in fr])
            escribir(PROP / "landings" / f"frases-viaje-{l['code']}-{idi}.html", borrador_html(t, idi, cuerpo, [(rel.ruta, rel.h1[0])] if rel and rel.h1 else None)); n += 1
    return R(f"{n} borradores de frases de viaje ({', '.join(l['code'] for l in top)})", n, 1 if n else 0)


@motor("b03_horas_para_aprender", "Página «cuántas horas cuesta aprender cada idioma»", "seo", venta=True, desc="Con las horas FSI y la dificultad de los 15 idiomas escribe el borrador de la página de ranking, con las semanas que cuesta a 1 hora al día.")
def b03():
    ls = [l for l in _langs().values() if l.get("fsi_hours")]; ls.sort(key=lambda l: (l["fsi_hours"], l["code"]))
    if not ls: return R("sin horas FSI en los datos", 0, 0, estado="aviso")
    for idi in ("es", "en"):
        cab = ["Idioma", "Horas de clase aprox.", "Semanas a 1 h/día", "Dificultad (1-5)"] if idi == "es" else ["Language", "Approx. class hours", "Weeks at 1 h/day", "Difficulty (1-5)"]
        filas = [(l["name"][idi], l["fsi_hours"], round(l["fsi_hours"] / 7), l.get("difficulty", "")) for l in ls]
        intro = "<p>Estimación del Foreign Service Institute de EE. UU. para un hablante de inglés. Es orientativa: cada persona avanza a su ritmo.</p>" if idi == "es" else "<p>Estimate by the U.S. Foreign Service Institute for English speakers. It is only a guide: everyone learns at their own pace.</p>"
        t = "¿Cuántas horas cuesta aprender cada idioma?" if idi == "es" else "How many hours does it take to learn each language?"
        escribir(PROP / "landings" / f"horas-aprender-idioma-{idi}.html", borrador_html(t, idi, intro + _tabla(cab, filas)))
    return R(f"borradores ES/EN con {len(ls)} idiomas", 2, 1)


@motor("b04_falsos_amigos_pagina", "Páginas de falsos amigos", "seo", venta=True, desc="Convierte los falsos amigos de los datos de cada idioma en el borrador de una página por idioma (2 por día), búsqueda con mucha intención y poca competencia.")
def b04():
    n = 0; hechos = []
    for l in rota(sorted(_langs().values(), key=lambda l: l["code"]), 2, 2):
        ff = [x for x in l.get("false_friends", []) if x.get("looks_like_es")]
        if len(ff) < 4: continue
        for idi in ("es", "en"):
            nom = l["name"][idi]
            cab = [nom, "Parece que significa" if idi == "es" else "Looks like", "Significa en realidad" if idi == "es" else "Really means"]
            filas = [(x["w"], x["looks_like_es"], x["real_es"] if idi == "es" else x["real_en"]) for x in ff]
            t = f"Falsos amigos entre el español y el {nom.lower()}" if idi == "es" else f"{nom} false friends for Spanish speakers"
            rel = _pag_idioma(l, idi)
            escribir(PROP / "landings" / f"falsos-amigos-{l['code']}-{idi}.html", borrador_html(t, idi, _tabla(cab, filas), [(rel.ruta, rel.h1[0])] if rel and rel.h1 else None)); n += 1
        hechos.append(l["code"])
    return R(f"{n} borradores de falsos amigos ({', '.join(hechos)})", n, 1 if n else 0)


@motor("b05_planes_30_dias", "Páginas de plan de 30, 90 y 180 días", "seo", venta=True, desc="Convierte los planes de estudio de los datos de cada idioma en el borrador de una página «plan para aprender X» (2 por día) con el paso natural hacia Premium.")
def b05():
    n = 0; hechos = []; inc, _ = premium_info()
    for l in rota(sorted(_langs().values(), key=lambda l: l["code"]), 2, 2):
        pl = l.get("plans") or {}
        if not pl: continue
        for idi in ("es", "en"):
            nom = l["name"][idi]; nombres = {"rapido": "30 días" if idi == "es" else "30 days", "medio": "90 días" if idi == "es" else "90 days", "lento": "180 días" if idi == "es" else "180 days"}
            cuerpo = "".join(f"<h2>{esc(nombres.get(k, k))}</h2><p>{esc(v[idi])}</p>" for k, v in pl.items() if isinstance(v, dict))
            if inc: cuerpo += "<p>" + ("Premium incluye: " if idi == "es" else "Premium includes: ") + esc("; ".join(inc[:4])) + ".</p>"
            t = f"Plan para aprender {nom.lower()}: 30, 90 y 180 días" if idi == "es" else f"How to learn {nom}: 30, 90 and 180-day plans"
            rel = _pag_idioma(l, idi)
            escribir(PROP / "landings" / f"plan-{l['code']}-{idi}.html", borrador_html(t, idi, cuerpo, [(rel.ruta, rel.h1[0])] if rel and rel.h1 else None)); n += 1
        hechos.append(l["code"])
    return R(f"{n} borradores de plan de estudio ({', '.join(hechos)})", n, 1 if n else 0)


@motor("b06_hashtags_idiomas", "Banco de hashtags por idioma", "social", venta=True, desc="Genera por idioma los hashtags en español e inglés a partir del nombre del idioma y de sus exámenes oficiales, para no repetir siempre los mismos.")
def b06():
    L = []
    for l in sorted(_langs().values(), key=lambda l: l["code"]):
        es, en = _asc(l["name"]["es"]), _asc(l["name"]["en"]); ex = [re.sub(r"[^A-Za-z0-9]", "", re.split(r"[ (]", e["name"])[0]) for e in l.get("exams", [])][:3]
        L.append(f"- {l['flag']} {l['name']['es']}: #Aprender{es.capitalize()} #{es.capitalize()} #Idiomas · EN #Learn{en.capitalize()} #{en.capitalize()}Learning " + " ".join(f"#{x}" for x in ex if x) + " #LinguaTurbo")
    w("social", "hashtags_idiomas.md", "Hashtags por idioma", "\n".join(L) + "\n\nRegla: 3 a 5 por publicación; rotar para no repetir el mismo bloque.\n")
    return R(f"{len(L)} bancos de hashtags", len(L), 1)


@motor("b07_reto_racha_reactivacion", "Reactivación de rachas perdidas", "email", venta=True, desc="Redacta los 3 mensajes (correo y Telegram) para quien pierde la racha del reto diario, usando la palabra del día real; solo borrador, nunca se envía.")
def b07():
    h = leer(RAIZ / "hoy.json", {}) or {}; v = (h.get("pildora") or {}).get("verbo") or {}; nom = ((h.get("pildora") or {}).get("nombre") or {})
    ej = f"{v.get('w', '')} = {v.get('es', '')}" if v else "una palabra nueva"
    es = [("Día 2 sin reto", "Tu racha te echa de menos", f"Hoy solo son 3 minutos. Tu palabra: {ej}. Vuelve al reto: {con_utm(CFG.get('cta_url', '/'), 'racha_dia2', 'email', 'linguaturbo')}"),
          ("Día 5", "Retómalo sin empezar de cero", "Guardamos tu nivel. Una frase útil al día y recuperas el ritmo."),
          ("Día 14", "¿Seguimos juntos?", "Si ya no te encaja, responde «baja» y te quitamos de la lista; si sí, aquí tienes el reto de hoy.")]
    w("email", "racha_reactivacion.md", "Reactivación de rachas", "\n".join(f"## {d}\nAsunto: {a}\nCuerpo: {c}\nTelegram: misma idea en 2 líneas, botón «🚫 No enviar»\n" for d, a, c in es) + "\nReglas: baja visible, sin culpa ni presión, sin urgencias falsas. Solo a quien dio su permiso.\n")
    return R("3 mensajes de reactivación preparados", 3, 1)


@motor("b08_selector_examen_landing", "Página «qué examen necesito»", "seo", venta=True, desc="Con los datos de «para quién es» de los exámenes oficiales de cada idioma escribe el borrador de la página que ayuda a elegir examen (búsqueda con intención de compra).")
def b08():
    por = defaultdict(list)
    for e in _exam_res(): por[e["idioma"]].append(e)
    n = 0; L = _langs()
    for code, ex in por.items():
        if len(ex) < 2 or code not in L: continue
        for idi in ("es", "en"):
            nom = L[code]["name"][idi]
            cuerpo = "".join(f"<h2>{esc(e['nombre'])} ({esc(e['nivel'])})</h2><p>{esc((e.get('para_quien') or {}).get(idi, ''))}</p><p>{esc(e['organismo'])} · {e.get('duracion_min', '')} min</p>" for e in ex)
            t = f"¿Qué examen de {nom.lower()} necesito?" if idi == "es" else f"Which {nom} exam do I need?"
            escribir(PROP / "landings" / f"que-examen-{code}-{idi}.html", borrador_html(t, idi, cuerpo + ("<p>Información orientativa: confirma siempre los requisitos con quien te lo pide.</p>" if idi == "es" else "<p>For guidance only: always confirm the requirement with whoever asks for it.</p>"))); n += 1
    return R(f"{n} borradores de selector de examen", n, 1 if n else 0)


@motor("b09_podcast_listo_distribucion", "Podcast listo para directorios", "seo", venta=True, desc="Valida podcast.xml para Apple Podcasts y Spotify (portada de 1400 px, categoría, explícito, correo de la marca, audios que existen) y lista los directorios gratuitos donde darlo de alta.")
def b09():
    f = RAIZ / "podcast.xml"
    if not f.exists(): return R("no hay podcast.xml", 1, 1, estado="aviso")
    t = f.read_text(encoding="utf-8", errors="replace"); prob = []
    for tag in ("title", "description", "language", "itunes:category", "itunes:explicit", "itunes:owner"):
        if f"<{tag}" not in t: prob.append(f"falta <{tag}>")
    m = re.search(r'<itunes:image href="https://[^/]+/([^"]+)"', t)
    if m:
        d = img_dims(RAIZ / m.group(1))
        if not d: prob.append("la portada no existe o no se puede leer")
        elif min(d) < 1400 or max(d) > 3000: prob.append(f"portada de {d[0]}x{d[1]}: debe estar entre 1400 y 3000 px")
    else: prob.append("falta itunes:image")
    mail = re.findall(r"<itunes:email>([^<]+)<", t)
    if any(a in x for x in mail for a, b in CFG.get("correos_prohibidos", [])): prob.append("el correo del podcast es el personal del dueño")
    its = re.findall(r"(?is)<item>.*?</item>", t); sin_audio = 0
    for it in its:
        u = re.search(r'<enclosure url="https://[^/]+/([^"]+)"', it)
        if not u or not (RAIZ / u.group(1)).exists(): sin_audio += 1
    if sin_audio: prob.append(f"{sin_audio} episodios con audio que no existe en el repositorio")
    w("seo", "podcast_directorios.md", "Podcast listo para directorios", f"Episodios: {len(its)}\n" + ("Problemas:\n" + "\n".join(f"- {x}" for x in prob) if prob else "Sin problemas de formato.") + f"\n\nDirectorios gratuitos donde dar de alta {dominio()}/podcast.xml (lo hace el dueño una vez): Apple Podcasts Connect, Spotify for Creators, Amazon Music for Podcasters, YouTube Music (RSS), Podcast Index.\n")
    if not prob: accion(4, "El podcast ya cumple el formato: darlo de alta en Apple Podcasts, Spotify y Amazon (propuestas/seo/podcast_directorios.md).", venta=True, dueno=True, motor_id="b09")
    return R(f"{len(prob)} problemas de formato en {len(its)} episodios", len(prob), 1)


@motor("b10_premium_inventario", "Premium: lo prometido frente a lo que existe", "cro", venta=True, desc="Cuenta lo que existe de verdad (PDF, audios, resúmenes de exámenes, planes por idioma, muestras) frente a lo que Premium promete en negocio.json y marca los huecos antes de vender.")
def b10():
    pdf = len(glob.glob(str(RAIZ / "descargas" / "pdf" / "*.pdf"))); mu = len(glob.glob(str(RAIZ / "muestras" / "*.pdf")))
    ai = leer(RAIZ / "audios" / "indice.json", {}) or {}; aud = sum(len(v) for v in ai.values() if isinstance(v, dict)); idi = len(_langs())
    planes = sum(1 for l in _langs().values() if l.get("plans"))
    f = {"Guías PDF de los 15 idiomas": (pdf, idi * 2, "PDF (ES+EN por idioma)"), "Audios propios": (aud, 300, "audios"), "Resúmenes y planes de exámenes": (len(_exam_res()), 15, "resúmenes de examen"), "Plan por idioma": (planes, idi, "idiomas con plan")}
    L = []; huecos = 0
    for k, (n, meta, un) in f.items():
        est = "completo" if n >= meta else "INCOMPLETO"; huecos += n < meta
        L.append(f"- {k}: {n} {un} (objetivo {meta}) → {est}")
    w("cro", "premium_inventario.md", "Premium: inventario real", "\n".join(L) + f"\n\nMuestras gratuitas disponibles: {mu}.\n\nPromesas de Premium en negocio.json: {'; '.join(premium_info()[0])}.\nNo vender como incluido lo que figure INCOMPLETO.\n")
    if huecos: accion(3, f"Premium prometido con {huecos} partes incompletas (propuestas/cro/premium_inventario.md).", venta=True, motor_id="b10")
    return R(f"{huecos} partes de Premium incompletas de {len(f)}", huecos, 1 if huecos else 0)


@motor("b11_muestras_audio_en_paginas", "Muestra de audio en las páginas de idioma", "cro", venta=True, desc="Detecta las páginas de idioma sin reproductor de audio aunque existan audios propios y prepara el bloque con un audio real (el audio es lo que más convence de Premium).")
def b11():
    ai = leer(RAIZ / "audios" / "indice.json", {}) or {}; L = []; sin = 0
    for l in sorted(_langs().values(), key=lambda l: l["code"]):
        a = ai.get(l["code"]) or {}
        if not a: continue
        for idi in ("es", "en"):
            p = _pag_idioma(l, idi)
            if not p or "<audio" in p.html: continue
            sin += 1; v = (l.get("verbs") or [{}])[0]; f = a.get(v.get("w")) or next(iter(a.values()))
            L.append(f"- {p.ruta}: `<figure><figcaption>{'Escúchalo' if idi == 'es' else 'Listen'}: {esc(v.get('w', ''))}</figcaption><audio controls preload=\"none\" src=\"/{f}\"></audio></figure>`")
    w("cro", "muestras_audio.md", "Muestra de audio en las páginas de idioma", f"{sin} páginas de idioma sin reproductor.\n\n" + "\n".join(L[:40]) + "\n")
    return R(f"{sin} páginas de idioma sin reproductor de audio", sin, 1 if sin else 0)


@motor("b13_comparar_idiomas_pares", "Páginas «X frente a Y» entre idiomas", "seo", venta=True, desc="Escribe el borrador de comparativas entre idiomas (¿cuál es más fácil?) con hablantes, escritura, dificultad y horas reales, 2 pares al día, ES y EN.")
def b13():
    top = _top_idiomas(10); pares = [(a, b) for i, a in enumerate(top) for b in top[i + 1:]]; n = 0
    for a, b in rota(pares, 2, 2):
        for idi in ("es", "en"):
            fila = lambda k, fn: (k, fn(a), fn(b))
            filas = [fila("Hablantes (millones)" if idi == "es" else "Speakers (millions)", lambda l: l.get("speakers_millions", "")), fila("Escritura" if idi == "es" else "Script", lambda l: l["script"][idi]), fila("Dificultad (1-5)" if idi == "es" else "Difficulty (1-5)", lambda l: l.get("difficulty", "")),
                     fila("Horas de clase aprox." if idi == "es" else "Approx. class hours", lambda l: l.get("fsi_hours") or "-"), fila("Exámenes oficiales" if idi == "es" else "Official exams", lambda l: len(l.get("exams", [])))]
            t = f"{a['name'][idi]} o {b['name'][idi]}: ¿cuál es más fácil de aprender?" if idi == "es" else f"{a['name'][idi]} or {b['name'][idi]}: which is easier to learn?"
            escribir(PROP / "landings" / f"comparar-{a['code']}-{b['code']}-{idi}.html", borrador_html(t, idi, _tabla(["", a["name"][idi], b["name"][idi]], filas))); n += 1
    return R(f"{n} borradores de comparativas de idiomas", n, 1 if n else 0)
