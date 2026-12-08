"""Pruebas en seco del motor 5 (mejora diaria con la competencia). Trabaja en una copia temporal."""
import json, os, shutil, subprocess, sys, tempfile
R = os.path.dirname(os.path.abspath(__file__))
fallos = 0
def ok(c, m):
    global fallos
    print(("OK  " if c else "MAL ") + m); fallos += 0 if c else 1
t = tempfile.mkdtemp()
for x in ("index.html", "idiomas.json", "mejora_competencia.py"): shutil.copy(os.path.join(R, x), t)
shutil.copytree(os.path.join(R, "guides"), os.path.join(t, "guides"))
os.makedirs(os.path.join(t, "data"))
# la portada real ya puede traer mejoras puestas por el motor: se parte de la portada sin ellas
import re
_ix = os.path.join(t, "index.html")
_h = open(_ix, encoding="utf-8").read()
_h = re.sub(r"<!-- mejora:h1 -->.*?<!-- /mejora:h1 -->", '<div class="empty">Cargando…</div>', _h, flags=re.S)   # el h1 sustituye este marcador
open(_ix, "w", encoding="utf-8").write(re.sub(r"\n?<!-- mejora:(\w+) -->.*?<!-- /mejora:\1 -->", "", _h, flags=re.S))
orig = open(os.path.join(t, "index.html"), encoding="utf-8").read()
run = lambda *a: subprocess.run([sys.executable, "mejora_competencia.py", *a], cwd=t, capture_output=True, text=True).stdout
ok("faltan fichas" in run(), "sin estudio de 3 competidores no toca nada")
json.dump({"fecha": "x", "https://www.duolingo.com/": {"h1": 3}, "https://www.babbel.com/": {"h1": 1, "faq": True, "itemlist": True},
           "https://www.busuu.com/": {"h1": 1, "faq_visible": True}}, open(os.path.join(t, "data", "competencia.json"), "w"))
run("--seco")
ok(open(os.path.join(t, "index.html"), encoding="utf-8").read() == orig, "en seco no cambia la portada")
reg = os.path.join(t, "data", "mejoras_competencia.json")
hechas = []
for _ in range(4):
    if os.path.exists(reg):
        r = json.load(open(reg)); r["dias"] = []; json.dump(r, open(reg, "w"))
    run()
r = json.load(open(reg)); hechas = [a["mejora"] for a in r["aplicadas"]]
esperadas = [n for n in ("h1", "faq", "itemlist") if "<!-- mejora:%s -->" % n not in orig]  # las ya aplicadas en la web no se repiten
ok(hechas == esperadas, "aplica una mejora al día, en orden y sin repetir: %s" % hechas)
ok(r["dias"][-1]["resultado"].startswith("sin mejora pendiente"), "cuando ya tenemos todo, no inventa cambios")
h = open(os.path.join(t, "index.html"), encoding="utf-8").read()
sys.path.insert(0, t); import mejora_competencia as M
for n in ("h1", "faq", "itemlist"):
    ok(M.comprobar(h, n)[0], "la portada final se comprueba bien (%s)" % n)
ok(not M.comprobar(h.replace('"FAQPage"', '"FAQPage",'), "faq")[0], "detecta datos para Google rotos")
ok(not M.comprobar(h.replace('learn-greek.html', 'learn-klingon.html'), "itemlist")[0], "detecta enlaces que no existen")
ok("precio" not in h.lower().split("mejora:faq")[1][:4000] and "$" not in h.split("<!-- mejora:faq -->")[1].split("<!-- /mejora:faq -->")[0], "las preguntas no mencionan precios")
shutil.rmtree(t)
print("Todas las pruebas del motor 5 OK" if not fallos else "%d fallos" % fallos); sys.exit(1 if fallos else 0)
