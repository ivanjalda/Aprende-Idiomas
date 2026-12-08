"""Motor 5 de LinguaTurbo: mejora diaria aplicada a partir del estudio de la competencia.

Cada dia, despues de `kit/motores.py competencia` (que guarda en data/competencia.json la ficha publica
de Duolingo, Babbel y Busuu), este motor:
  1. compara esas fichas con nuestra portada (index.html, la copia que se publica);
  2. elige UNA mejora del catalogo que algun competidor ya tiene y nosotros no;
  3. la aplica solo dentro de su bloque marcado en index.html, con datos reales de la web;
  4. la comprueba (HTML que se lee bien, datos para Google validos, enlaces que existen) y,
     si algo falla, deja index.html como estaba;
  5. lo apunta en data/mejoras_competencia.json (la web y el dueno ven que se ha hecho y por que).

No toca precios, pagos ni textos legales. Sin data/competencia.json no hace nada.
Uso: python3 mejora_competencia.py [--seco]
"""
import html
import json
import os
import re
import sys
from datetime import datetime, timezone
from html.parser import HTMLParser

RAIZ = os.path.dirname(os.path.abspath(__file__))
INDEX = os.path.join(RAIZ, "index.html")
REGISTRO = os.path.join(RAIZ, "data", "mejoras_competencia.json")
SECO = "--seco" in sys.argv
WEB = "https://linguaturbo.com"

# Preguntas reales (solo hechos que la web ya cumple; sin precios ni promesas)
FAQ = {
    "en": [
        ("Is LinguaTurbo free?", "Yes. All 15 languages, daily challenges with streaks, the review trainer, the timed test and the official exam summaries are free. Premium adds PDF guides, our own audio, exam plans and a personal Telegram."),
        ("Which languages can I learn?", "English, Spanish, French, German, Italian, Portuguese, Japanese, Chinese, Korean, Arabic, Russian, Hindi, Turkish, Dutch and Greek."),
        ("Which official exams does it cover?", "Summaries of 15 official exams, including Cambridge, IELTS, the 2026 TOEFL iBT, the Duolingo English Test, DELE, SIELE, DELF, Goethe, CILS, JLPT, HSK, TOPIK and Celpe-Bras, each with its official source."),
        ("How do I know my level?", "Take the 6-minute timed test: 15 questions with the most used verbs, phrases and examples of the language, with your score and a review of your mistakes."),
        ("Does LinguaTurbo issue official certificates?", "No. Official certificates are issued only by each exam's official body. LinguaTurbo helps you learn and prepare."),
        ("Who is behind LinguaTurbo?", "Community16 LLC, a company from Albuquerque, New Mexico (USA). Contact: info@linguaturbo.com."),
    ],
    "es": [
        ("¿LinguaTurbo es gratis?", "Sí. Los 15 idiomas, los retos diarios con rachas, el entrenador, el test con reloj y los resúmenes de exámenes oficiales son gratis. Premium añade guías PDF, audios propios, planes de examen y Telegram personal."),
        ("¿Qué idiomas puedo aprender?", "Inglés, español, francés, alemán, italiano, portugués, japonés, chino, coreano, árabe, ruso, hindi, turco, neerlandés y griego."),
        ("¿Qué exámenes oficiales cubre?", "Resúmenes de 15 exámenes oficiales, entre ellos Cambridge, IELTS, TOEFL iBT 2026, Duolingo English Test, EOI, DELE, SIELE, DELF, Goethe, CILS, JLPT, HSK, TOPIK y Celpe-Bras, cada uno con su fuente oficial."),
        ("¿Cómo sé mi nivel?", "Haz el test con reloj de 6 minutos: 15 preguntas con los verbos, frases y ejemplos más usados del idioma, con tu nota y el repaso de tus fallos."),
        ("¿LinguaTurbo da certificados oficiales?", "No. Los certificados oficiales los expide solo el organismo de cada examen. LinguaTurbo te ayuda a aprender y a prepararte."),
        ("¿Quién está detrás de LinguaTurbo?", "Community16 LLC, empresa de Albuquerque, Nuevo México (EE. UU.). Contacto: info@linguaturbo.com."),
    ],
}


def ahora():
    return datetime.now(timezone.utc)


def leer_json(p, defecto=None):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return defecto


def bloque(nombre, contenido):
    return "<!-- mejora:%s -->\n%s\n<!-- /mejora:%s -->" % (nombre, contenido, nombre)


def tiene(h, nombre):
    return "<!-- mejora:%s -->" % nombre in h


def ficha_nuestra(h):
    return {"faq": "FAQPage" in h, "h1": len(re.findall(r"<h1[\s>]", h, re.I)),
            "itemlist": '"ItemList"' in h, "json_ld": "application/ld+json" in h}


# ---------------------------------------------------------------- catalogo de mejoras (en orden de prioridad)
def m_h1(h):
    """Titulo principal visible sin esperar a JavaScript (lo que ven Google y Bing al llegar)."""
    nuevo = bloque("h1", '<h1 style="font-size:28px;margin:20px 0 8px">LinguaTurbo · Learn 15 languages fast and pass official exams</h1>'
                         '<p class="muted">Aprende 15 idiomas y aprueba tus exámenes oficiales · Cargando…</p>')
    viejo = '<div class="empty">Cargando…</div>'
    return h.replace(viejo, nuevo, 1) if viejo in h else None


def m_faq(h):
    """Preguntas frecuentes visibles en la portada (EN/ES) y marcadas para Google, como Babbel, Busuu y Duolingo."""
    sec = []
    for lang in ("en", "es"):
        items = "".join('<details class="faq"><summary>%s</summary><p>%s</p></details>' % (html.escape(q), html.escape(a))
                        for q, a in FAQ[lang])
        tit = "Frequently asked questions" if lang == "en" else "Preguntas frecuentes"
        sec.append('<div lang="%s" class="faq-%s"><h2>%s</h2>%s</div>' % (lang, lang, tit, items))
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ["en"]]}
    contenido = ('<section class="wrap faq-inicio" id="faq">%s</section>\n<script type="application/ld+json">%s</script>'
                 % ("".join(sec), json.dumps(ld, ensure_ascii=False)))
    ancla = "<footer>"
    return h.replace(ancla, bloque("faq", contenido) + "\n" + ancla, 1) if ancla in h else None


def m_itemlist(h):
    """Lista de los 15 cursos para Google (Babbel la tiene), cada uno enlazado a su guia real."""
    idi = (leer_json(os.path.join(RAIZ, "idiomas.json"), {}) or {}).get("idiomas") or []
    elems = []
    for i, d in enumerate(idi, 1):
        slug = "learn-" + d["name"]["en"].lower().replace(" ", "-").replace("(", "").replace(")", "")
        if os.path.exists(os.path.join(RAIZ, "guides", slug + ".html")):
            elems.append({"@type": "ListItem", "position": len(elems) + 1, "name": "Learn " + d["name"]["en"],
                          "url": "%s/guides/%s.html" % (WEB, slug)})
    if len(elems) < 5:
        return None
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": "LinguaTurbo language courses", "itemListElement": elems}
    ancla = "</head>"
    return h.replace(ancla, bloque("itemlist", '<script type="application/ld+json">%s</script>' % json.dumps(ld, ensure_ascii=False)) + "\n" + ancla, 1)


CATALOGO = [
    # (nombre, que tiene el competidor, cuando nos falta, aplicar)
    ("h1", lambda f: f.get("h1", 0) >= 1, lambda n: n["h1"] == 0, m_h1,
     "Título principal visible al cargar, como en la portada de {c}."),
    ("faq", lambda f: f.get("faq") or f.get("faq_visible"), lambda n: not n["faq"], m_faq,
     "Preguntas frecuentes en la portada (EN/ES), como {c}."),
    ("itemlist", lambda f: f.get("itemlist"), lambda n: not n["itemlist"], m_itemlist,
     "Lista de los 15 cursos marcada para Google, como {c}."),
]


# ---------------------------------------------------------------- comprobacion
class _Contador(HTMLParser):
    def __init__(self):
        super().__init__()
        self.pila, self.error, self.ld, self._en_ld, self.enlaces = [], None, [], False, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "script" and a.get("type") == "application/ld+json":
            self._en_ld = True
            self.ld.append("")
        if tag == "a" and a.get("href"):
            self.enlaces.append(a["href"])
        if tag not in ("meta", "link", "br", "img", "input", "hr", "source", "path", "circle", "rect"):
            self.pila.append(tag)

    def handle_endtag(self, tag):
        if tag == "script":
            self._en_ld = False
        if tag in self.pila:
            while self.pila and self.pila.pop() != tag:
                pass
        elif self.error is None:
            self.error = "cierre sin abrir: " + tag

    def handle_data(self, data):
        if self._en_ld:
            self.ld[-1] += data


def comprobar(h, nombre):
    p = _Contador()
    p.feed(h)
    if p.error:
        return False, p.error
    for b in p.ld:
        try:
            json.loads(b)
        except ValueError as e:
            return False, "datos para Google no válidos: %s" % e
    if h.count("<!-- mejora:%s -->" % nombre) != 1 or h.count("<!-- /mejora:%s -->" % nombre) != 1:
        return False, "bloque de la mejora mal cerrado"
    for u in re.findall(r'"url": "%s/([^"]+)"' % re.escape(WEB), h):
        if not os.path.exists(os.path.join(RAIZ, u)):
            return False, "enlace que no existe: " + u
    if 'id="app"' not in h or "turbo.js" not in h:
        return False, "la portada perdió la aplicación"
    return True, "ok"


# ---------------------------------------------------------------- motor
def elegir(comp, nuestra, h):
    for nombre, la_tiene, nos_falta, aplicar, texto in CATALOGO:
        if tiene(h, nombre) or not nos_falta(nuestra):
            continue
        quien = [u.split("//")[-1].strip("/").replace("www.", "") for u, f in comp.items()
                 if isinstance(f, dict) and la_tiene(f)]
        if quien:
            return nombre, aplicar, texto.format(c=", ".join(quien[:3])), quien
    return None


def main():
    comp = leer_json(os.path.join(RAIZ, "data", "competencia.json"), {}) or {}
    comp = {u: f for u, f in comp.items() if u.startswith("http")}
    reg = leer_json(REGISTRO, {"aplicadas": [], "dias": []}) or {"aplicadas": [], "dias": []}
    hoy = ahora().date().isoformat()
    if any(d.get("fecha") == hoy for d in reg["dias"]):
        print("mejora_competencia: hoy ya se hizo")
        return 0
    if len(comp) < 3:
        print("mejora_competencia: faltan fichas de 3 competidores (%d); no se toca nada" % len(comp))
        return 0
    with open(INDEX, encoding="utf-8") as f:
        h = f.read()
    eleccion = elegir(comp, ficha_nuestra(h), h)
    dia = {"fecha": hoy, "competidores": sorted(u.split("//")[-1].strip("/") for u in comp)}
    if not eleccion:
        dia.update(resultado="sin mejora pendiente del catálogo: ya tenemos lo que ellos tienen")
    else:
        nombre, aplicar, motivo, quien = eleccion
        nuevo = aplicar(h)
        ok, detalle = comprobar(nuevo, nombre) if nuevo else (False, "no se pudo aplicar")
        dia.update(mejora=nombre, motivo=motivo, comprobada=ok, detalle=detalle)
        if ok and not SECO:
            with open(INDEX, "w", encoding="utf-8") as f:
                f.write(nuevo)
            reg["aplicadas"].append({"fecha": hoy, "mejora": nombre, "motivo": motivo, "fuente": quien})
        dia["resultado"] = ("aplicada y comprobada" if ok else "descartada: " + detalle) + (" (en seco)" if SECO else "")
    reg["dias"] = (reg["dias"] + [dia])[-60:]
    if not SECO:
        os.makedirs(os.path.dirname(REGISTRO), exist_ok=True)
        with open(REGISTRO, "w", encoding="utf-8") as f:
            json.dump(reg, f, ensure_ascii=False, indent=1)
    print("mejora_competencia:", json.dumps(dia, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
