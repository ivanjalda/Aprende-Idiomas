/* LinguaTurbo · Community16 LLC · web estática (sin cookies) */
"use strict";

/* ====== AJUSTES (cuando tengas los enlaces de redes o Telegram, ponlos aquí) ====== */
const CFG = {
  admin: ["community16jalda@gmail.com"],          // correo(s) que ven el panel del administrador
  empresa: "Community16 LLC",
  contacto: "community16jalda@gmail.com",
  direccion: "500 4th St NW, Suite 102 #1327, Albuquerque, NM 87102, USA",
  telegram: { es: "", en: "", premium: "" },       // ej. "https://t.me/aprendeidiomas"
  redes: { instagram: "", facebook: "", tiktok: "", pinterest: "", x: "", youtube: "" },
  premiumPrecio: "4,99 €",
  otrasWebs: [
    ["https://sportevlab.com/", "SportEVLab", "Pronósticos deportivos con datos", "Data-driven sports predictions"],
    ["https://equityintrinsic.com/", "Equity Intrinsic", "Análisis de acciones y valor intrínseco", "Stock analysis and intrinsic value"],
    ["https://www.valmontco.com/", "Valmont & Co.", "Academia de inversión", "Investing academy"]
  ]
};
const CODES = ["en","es","fr","de","it","pt","zh","ja","ko","ar","ru","hi","tr","nl","el"];
const VOZ = {en:"en-GB",es:"es-ES",fr:"fr-FR",de:"de-DE",it:"it-IT",pt:"pt-PT",zh:"zh-CN",ja:"ja-JP",ko:"ko-KR",ar:"ar-SA",ru:"ru-RU",hi:"hi-IN",tr:"tr-TR",nl:"nl-NL",el:"el-GR"};

/* ====== TEXTOS ES / EN ====== */
const T = {
 es:{lema:"Aprende rápido, directo y sencillo",inicio:"Inicio",idiomas:"Idiomas",examenes:"Exámenes",metodos:"Métodos",cerebro:"Cerebro y memoria",entrenador:"Entrenador",biblioteca:"Biblioteca",blog:"Blog",planes:"Planes",como:"¿Cómo funciona?",cuenta:"Mi espacio",entrar:"Entrar gratis",asistente:"Asistente",
  heroT:"Aprende cualquier idioma empezando por lo que de verdad se usa",heroP:"15 idiomas explicados de forma directa: los verbos clave, las frases que más se dicen, planes de estudio rápido, medio y lento, exámenes oficiales y técnicas para que tu cerebro memorice más y mejor.",
  empezar:"Elige tu idioma",entrenar:"Entrenar ahora",sIdiomas:"idiomas",sVerbos:"verbos clave",sFrases:"frases útiles",sExamenes:"exámenes oficiales",sTecnicas:"técnicas de estudio",sRecursos:"recursos gratis",
  velocidad:"Elige tu velocidad",rapido:"Rápido · 30 días",medio:"Medio · 90 días",lento:"Tranquilo · 6 meses",directo:"Directo y sencillo",
  rapidoP:"Intensivo: 60-90 min al día, verbos y frases desde el día 1.",medioP:"Equilibrado: 30-45 min al día, con lectura y escucha.",lentoP:"Sin prisa: 15-20 min al día, constancia por encima de todo.",directoP:"Sin teoría: 3 pasos al día que funcionan con cualquier idioma.",
  pildora:"Píldora del día",palabraDia:"Palabra del día en cada idioma",tecnicaDia:"Técnica del día",ultimos:"Últimos artículos",examDest:"Exámenes más buscados",unete:"Únete gratis",uneteP:"Guarda favoritos, sigue tu progreso y entrena con repaso inteligente.",
  telegramT:"Píldora diaria en Telegram",telegramP:"Cada mañana, un verbo, una frase y un truco. Gratis.",pronto:"Muy pronto",
  verbo:"Verbo",frase:"Frase",truco:"Truco",hablantes:"millones de hablantes (aprox.)",dificultad:"Dificultad para hispanohablantes",escritura:"Escritura",horasFSI:"Horas de clase estimadas (FSI, para anglohablantes)",
  tEmpieza:"Empieza aquí",tVerbos:"Verbos clave",tFrases:"Frases",tEstructuras:"Estructuras",tNumeros:"Números",tFalsos:"Trampas y falsos amigos",tExamenes:"Exámenes oficiales",tTrucos:"Trucos",
  planRapido:"Plan rápido (30 días)",planMedio:"Plan medio (90 días)",planLento:"Plan tranquilo (6 meses)",
  directoPasos:["Aprende 3 verbos clave y dilos en voz alta.","Crea 3 frases tuyas con una estructura de la lista.","Repasa 10 tarjetas en el Entrenador. Listo: 15 minutos."],
  escuchar:"Escuchar",favorito:"Guardar en favoritos",parece:"Parece",realmente:"Realmente",
  region:"Región",todas:"Todas",espana:"España",eeuu:"EE. UU.",internacional:"Internacional",idioma:"Idioma",todos:"Todos",nombre:"Examen",entidad:"Organismo",niveles:"Niveles",web:"Web oficial",
  mcerT:"Niveles del Marco Común Europeo (MCER)",mcerP:"Casi todos los exámenes oficiales usan esta escala, así que sirve para comparar títulos entre países.",
  homologT:"Homologación y validez",homologP:"Los certificados de Cambridge, DELE, DELF/DALF, Goethe y similares están reconocidos internacionalmente. En España, el certificado de la Escuela Oficial de Idiomas (EOI) es oficial en todo el país. En EE. UU., universidades y empresas suelen pedir TOEFL, IELTS, Duolingo English Test o, para otros idiomas, los exámenes AP y las pruebas ACTFL. Comprueba siempre en la web oficial el nivel que pide tu universidad, oposición o empresa.",
  metodosT:"Métodos de estudio a tu ritmo",semana:"Tu semana tipo",cerebroT:"Potencia tu cerebro: memoria y lectura rápida",lectorT:"Entrenador de lectura rápida",lectorP:"Pega un texto, elige la velocidad y lee palabra a palabra sin mover los ojos.",ppm:"palabras por minuto",iniciar:"Iniciar",parar:"Parar",pasos:"Cómo se hace",ciencia:"Por qué funciona",
  entT:"Entrenador con repaso inteligente",entP:"Las tarjetas que fallas vuelven pronto; las que sabes, se espacian. Tu progreso se guarda en tu espacio.",mazo:"Tarjetas",verbos:"Verbos",frases:"Frases",favs:"Mis favoritos",loSabia:"✅ Lo sabía",noLoSabia:"🔁 No lo sabía",girar:"Toca la tarjeta para ver la respuesta",pendientes:"para repasar hoy",terminado:"¡Has terminado el repaso de hoy! Vuelve mañana o elige otro idioma.",caja:"Caja",
  bibT:"Biblioteca de recursos gratis",bibP:"Libros, audios, diccionarios y cursos gratuitos de fuentes reconocidas.",abrir:"Abrir",
  blogT:"Blog y novedades",leerMas:"Leer más",volver:"← Volver",
  planesT:"Planes",gratis:"Gratis",gratisP:"Para siempre",premium:"Premium",premiumP:"al mes",quieroPremium:"Quiero Premium",
  gratisL:["Los 15 idiomas completos","Verbos, frases y estructuras con audio","Exámenes oficiales por país","Técnicas de memoria y lectura rápida","Entrenador con repaso inteligente","Mi espacio con favoritos y progreso","Asistente en la web"],
  premiumL:["Todo lo gratis","Telegram Premium diario: 10 frases extra con pronunciación","Plan personal según tu nivel y tu examen","Simulacros de examen y correcciones","Correo semanal con tu progreso","Sin publicidad"],
  comoT:"¿Cómo funciona LinguaTurbo?",
  comoL:[["1. Elige idioma","Abre cualquiera de los 15 idiomas y empieza por la pestaña «Empieza aquí»."],["2. Elige velocidad","Rápido, medio, tranquilo o directo: cada idioma trae su plan."],["3. Aprende lo que más se usa","Verbos clave, frases y estructuras con audio para copiar la pronunciación."],["4. Entrena cada día","El Entrenador te enseña solo lo que toca repasar hoy."],["5. Prepara tu examen","Cambridge, EOI, DELE, DELF, Goethe, JLPT, HSK… con su web oficial."],["6. Todo se actualiza solo","Nuestro motor revisa la web y prepara contenido nuevo cada día."]],
  cuentaT:"Mi espacio",tuNombre:"Tu nombre",tuCorreo:"Tu correo",crear:"Entrar / crear mi espacio",salir:"Salir",cambiar:"Cambiar de perfil",idiomaObj:"Idioma que quiero aprender",miVel:"Mi velocidad",guardar:"Guardar",
  cuentaP:"Tu espacio se guarda en este dispositivo (sin cookies y sin contraseñas). Cada persona tiene el suyo.",racha:"días seguidos",repasos:"tarjetas repasadas",dominadas:"tarjetas dominadas",misFavs:"Mis favoritos",sinFavs:"Aún no tienes favoritos. Pulsa ⭐ en cualquier verbo o frase.",quitar:"Quitar",miPlan:"Mi plan de hoy",
  adminT:"Panel del administrador",adminP:"Estado de los motores, contenido y publicaciones. Se actualiza solo cada día.",motores:"Motores",ultimaEj:"Última ejecución",avisos:"Avisos",sinAvisos:"Todo correcto: sin avisos.",historial:"Últimas ejecuciones",pubHoy:"Publicaciones de hoy para redes",copiar:"Copiar",copiado:"Copiado ✔",conexiones:"Conexiones",
  privacidad:"Privacidad",legal:"Aviso legal",contacto:"Contacto",otrasWebs:"Nuestras otras webs",siguenos:"Síguenos",derechos:"Todos los derechos reservados.",
  botHola:"¡Hola! Soy el asistente de LinguaTurbo. Pregúntame, por ejemplo: «¿cómo se dice gracias en japonés?», «exámenes de inglés», «plan rápido de alemán» o «cómo memorizar más rápido».",
  botNo:"No he encontrado eso exactamente. Prueba con: «cómo se dice …en francés», «exámenes de …», «plan rápido de …», «verbos de …» o «técnicas de memoria».",
  chips:["¿Cómo se dice gracias en japonés?","Exámenes de inglés","Plan rápido de alemán","¿Qué idioma es más fácil?","Cómo memorizar más rápido"],
  bienvenido:"Bienvenido",guardado:"Guardado ✔",quitado:"Quitado",reto:"Reto del día",retoP:"¿Qué significa?",aciertos:"aciertos",otraVez:"Repetir",mant:"Mantenimiento automático",mejoras:"Mejora diaria: ideas y novedades",hechoHoy:"Hecho hoy",ideas:"Ideas para crecer",enlacesRotos:"Enlaces que no responden",enLinea:"Web en línea",arreglados:"Arreglados solos"},
 en:{lema:"Learn fast, direct and simple",inicio:"Home",idiomas:"Languages",examenes:"Exams",metodos:"Methods",cerebro:"Brain & memory",entrenador:"Trainer",biblioteca:"Library",blog:"Blog",planes:"Plans",como:"How it works",cuenta:"My space",entrar:"Join free",asistente:"Assistant",
  heroT:"Learn any language starting with what people actually use",heroP:"15 languages explained directly: key verbs, the most common phrases, fast, medium and slow study plans, official exams and techniques so your brain memorises more and better.",
  empezar:"Choose your language",entrenar:"Train now",sIdiomas:"languages",sVerbos:"key verbs",sFrases:"useful phrases",sExamenes:"official exams",sTecnicas:"study techniques",sRecursos:"free resources",
  velocidad:"Choose your speed",rapido:"Fast · 30 days",medio:"Medium · 90 days",lento:"Relaxed · 6 months",directo:"Direct & simple",
  rapidoP:"Intensive: 60-90 min a day, verbs and phrases from day 1.",medioP:"Balanced: 30-45 min a day, with reading and listening.",lentoP:"No rush: 15-20 min a day, consistency above all.",directoP:"No theory: 3 daily steps that work with any language.",
  pildora:"Daily pill",palabraDia:"Word of the day in every language",tecnicaDia:"Technique of the day",ultimos:"Latest articles",examDest:"Most searched exams",unete:"Join for free",uneteP:"Save favourites, track your progress and train with smart review.",
  telegramT:"Daily pill on Telegram",telegramP:"Every morning, a verb, a phrase and a tip. Free.",pronto:"Coming soon",
  verbo:"Verb",frase:"Phrase",truco:"Tip",hablantes:"million speakers (approx.)",dificultad:"Difficulty for Spanish speakers",escritura:"Script",horasFSI:"Estimated class hours (FSI, for English speakers)",
  tEmpieza:"Start here",tVerbos:"Key verbs",tFrases:"Phrases",tEstructuras:"Structures",tNumeros:"Numbers",tFalsos:"Pitfalls & false friends",tExamenes:"Official exams",tTrucos:"Tips",
  planRapido:"Fast plan (30 days)",planMedio:"Medium plan (90 days)",planLento:"Relaxed plan (6 months)",
  directoPasos:["Learn 3 key verbs and say them aloud.","Make 3 sentences of your own with a structure from the list.","Review 10 cards in the Trainer. Done: 15 minutes."],
  escuchar:"Listen",favorito:"Save to favourites",parece:"Looks like",realmente:"Actually",
  region:"Region",todas:"All",espana:"Spain",eeuu:"USA",internacional:"International",idioma:"Language",todos:"All",nombre:"Exam",entidad:"Body",niveles:"Levels",web:"Official site",
  mcerT:"Common European Framework levels (CEFR)",mcerP:"Almost all official exams use this scale, so it helps compare certificates across countries.",
  homologT:"Recognition and validity",homologP:"Cambridge, DELE, DELF/DALF, Goethe and similar certificates are recognised internationally. In Spain, the Official Language School (EOI) certificate is official nationwide. In the US, universities and employers usually ask for TOEFL, IELTS, the Duolingo English Test or, for other languages, AP exams and ACTFL tests. Always check on the official site the level your university, exam or employer requires.",
  metodosT:"Study methods at your pace",semana:"Your typical week",cerebroT:"Boost your brain: memory and speed reading",lectorT:"Speed-reading trainer",lectorP:"Paste a text, pick a speed and read word by word without moving your eyes.",ppm:"words per minute",iniciar:"Start",parar:"Stop",pasos:"How to do it",ciencia:"Why it works",
  entT:"Trainer with smart review",entP:"Cards you miss come back soon; cards you know get spaced out. Your progress is saved in your space.",mazo:"Cards",verbos:"Verbs",frases:"Phrases",favs:"My favourites",loSabia:"✅ I knew it",noLoSabia:"🔁 I didn't",girar:"Tap the card to see the answer",pendientes:"to review today",terminado:"You've finished today's review! Come back tomorrow or pick another language.",caja:"Box",
  bibT:"Free resources library",bibP:"Free books, audio, dictionaries and courses from recognised sources.",abrir:"Open",
  blogT:"Blog and news",leerMas:"Read more",volver:"← Back",
  planesT:"Plans",gratis:"Free",gratisP:"Forever",premium:"Premium",premiumP:"per month",quieroPremium:"I want Premium",
  gratisL:["All 15 languages","Verbs, phrases and structures with audio","Official exams by country","Memory and speed-reading techniques","Trainer with smart review","My space with favourites and progress","On-site assistant"],
  premiumL:["Everything in Free","Daily Premium Telegram: 10 extra phrases with pronunciation","Personal plan for your level and exam","Mock exams and corrections","Weekly progress email","No ads"],
  comoT:"How does LinguaTurbo work?",
  comoL:[["1. Pick a language","Open any of the 15 languages and start with the «Start here» tab."],["2. Pick a speed","Fast, medium, relaxed or direct: every language has its plan."],["3. Learn what's used most","Key verbs, phrases and structures with audio to copy the pronunciation."],["4. Train every day","The Trainer shows only what's due today."],["5. Prepare your exam","Cambridge, EOI, DELE, DELF, Goethe, JLPT, HSK… with their official sites."],["6. Updated automatically","Our engine checks the site and prepares new content every day."]],
  cuentaT:"My space",tuNombre:"Your name",tuCorreo:"Your email",crear:"Enter / create my space",salir:"Log out",cambiar:"Switch profile",idiomaObj:"Language I want to learn",miVel:"My speed",guardar:"Save",
  cuentaP:"Your space is saved on this device (no cookies, no passwords). Everyone has their own.",racha:"day streak",repasos:"cards reviewed",dominadas:"cards mastered",misFavs:"My favourites",sinFavs:"No favourites yet. Tap ⭐ on any verb or phrase.",quitar:"Remove",miPlan:"My plan for today",
  adminT:"Admin panel",adminP:"Status of engines, content and posts. Updates itself every day.",motores:"Engines",ultimaEj:"Last run",avisos:"Alerts",sinAvisos:"All good: no alerts.",historial:"Latest runs",pubHoy:"Today's social media posts",copiar:"Copy",copiado:"Copied ✔",conexiones:"Connections",
  privacidad:"Privacy",legal:"Legal notice",contacto:"Contact",otrasWebs:"Our other websites",siguenos:"Follow us",derechos:"All rights reserved.",
  botHola:"Hi! I'm the LinguaTurbo assistant. Ask me, for example: «how do you say thank you in Japanese?», «English exams», «fast plan for German» or «how to memorise faster».",
  botNo:"I couldn't find that exactly. Try: «how do you say … in French», «… exams», «fast plan for …», «… verbs» or «memory techniques».",
  chips:["How do you say thank you in Japanese?","English exams","Fast plan for German","Which language is easiest?","How to memorise faster"],
  bienvenido:"Welcome",guardado:"Saved ✔",quitado:"Removed",reto:"Daily challenge",retoP:"What does it mean?",aciertos:"correct",otraVez:"Try again",mant:"Automatic maintenance",mejoras:"Daily improvement: ideas and news",hechoHoy:"Done today",ideas:"Ideas to grow",enlacesRotos:"Links not responding",enLinea:"Website online",arreglados:"Fixed automatically"}
};

/* ====== ESTADO ====== */
let L = (new URLSearchParams(location.search).get("lang")) || localStorage.getItem("ai:ui") || ((navigator.language || "es").startsWith("es") ? "es" : "en");
if (!T[L]) L = "es";
const DB = { lang: {} };
const t = k => (T[L][k] !== undefined ? T[L][k] : (T.es[k] || k));
const tx = o => (o == null ? "" : typeof o === "string" ? o : (o[L] || o.es || o.en || ""));
const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const $ = s => document.querySelector(s);
const HOY = new Date().toISOString().slice(0, 10);

async function j(u, def) { try { const r = await fetch(u + "?v=" + HOY); if (!r.ok) throw 0; return await r.json(); } catch (e) { return def; } }
async function idioma(c) { if (!DB.lang[c]) DB.lang[c] = await j("lang_" + c + ".json", null); return DB.lang[c]; }
async function todos() { await Promise.all(CODES.map(idioma)); return CODES.map(c => DB.lang[c]).filter(Boolean); }

/* ====== PERFILES (cada persona su espacio) ====== */
const P = {
  lista() { try { return JSON.parse(localStorage.getItem("ai:perfiles") || "[]"); } catch (e) { return []; } },
  actual() { const id = localStorage.getItem("ai:actual"); return P.lista().find(p => p.id === id) || null; },
  id() { const a = P.actual(); return a ? a.id : "invitado"; },
  get(k, d) { try { const v = localStorage.getItem("ai:" + P.id() + ":" + k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
  set(k, v) { try { localStorage.setItem("ai:" + P.id() + ":" + k, JSON.stringify(v)); } catch (e) {} },
  entrar(nombre, email) {
    email = (email || "").trim().toLowerCase(); const id = email || ("u" + Date.now());
    const l = P.lista().filter(p => p.id !== id); const p = { id, nombre: (nombre || "").trim(), email, creado: HOY };
    l.push(p); localStorage.setItem("ai:perfiles", JSON.stringify(l)); localStorage.setItem("ai:actual", id); return p;
  },
  salir() { localStorage.removeItem("ai:actual"); },
  esAdmin() { const a = P.actual(); return !!(a && CFG.admin.includes(a.email)); }
};
function marcarDia() {
  const s = P.get("stats", { racha: 0, ultimo: "", repasos: 0 });
  if (s.ultimo !== HOY) {
    const ayer = new Date(Date.now() - 864e5).toISOString().slice(0, 10);
    s.racha = s.ultimo === ayer ? s.racha + 1 : 1; s.ultimo = HOY; P.set("stats", s);
  }
  return s;
}
function esFav(key) { return P.get("favs", []).some(f => f.key === key); }
function togFav(item) {
  let f = P.get("favs", []);
  if (f.some(x => x.key === item.key)) { f = f.filter(x => x.key !== item.key); toast(t("quitado")); }
  else { f.unshift(item); toast(t("guardado")); }
  P.set("favs", f);
}

/* ====== UTILIDADES ====== */
function toast(m) { const e = $("#toast"); e.textContent = m; e.style.display = "block"; clearTimeout(e._t); e._t = setTimeout(() => e.style.display = "none", 1800); }
function hablar(texto, code) {
  if (!("speechSynthesis" in window)) return;
  speechSynthesis.cancel(); const u = new SpeechSynthesisUtterance(texto); u.lang = VOZ[code] || code; u.rate = .9; speechSynthesis.speak(u);
}
function dots(n) { n = n || 0; return "●".repeat(n) + "○".repeat(Math.max(0, 5 - n)); }
function regionTag(r) { return r === "ES" ? '<span class="tag es">🇪🇸 ' + t("espana") + "</span>" : r === "US" ? '<span class="tag us">🇺🇸 ' + t("eeuu") + "</span>" : '<span class="tag int">🌍 ' + t("internacional") + "</span>"; }
function copiar(txt) { (navigator.clipboard ? navigator.clipboard.writeText(txt) : Promise.reject()).then(() => toast(t("copiado")), () => toast("✖")); }

/* ====== CABECERA, PIE Y TEXTOS ====== */
function cabecera() {
  document.documentElement.lang = L;
  document.querySelectorAll("[data-t]").forEach(e => e.textContent = t(e.dataset.t));
  document.querySelectorAll("#seg-lang button").forEach(b => b.classList.toggle("on", b.dataset.l === L));
  const idx = DB.idx ? DB.idx.idiomas : [];
  const dd = idx.map(i => `<a href="#idioma/${i.code}">${i.flag} ${esc(tx(i.name))}</a>`).join("");
  const items = [["inicio"], ["idiomas", dd], ["examenes"], ["metodos"], ["cerebro"], ["entrenador"], ["biblioteca"], ["blog"], ["planes"], ["como"]];
  if (P.esAdmin()) items.push(["admin"]);
  const r = (location.hash.slice(1) || "inicio").split("/")[0];
  $("#menu").innerHTML = items.map(([k, sub]) => {
    const name = k === "admin" ? "🛠️ Admin" : t(k);
    const a = `<a href="#${k}" class="${r === k || (k === "idiomas" && r === "idioma") ? "on" : ""}">${name}${sub ? " ▾" : ""}</a>`;
    return sub ? `<div class="dd">${a}<div class="dd-box">${sub}</div></div>` : a;
  }).join("");
  const a = P.actual();
  $("#btn-cuenta").textContent = a ? "👤 " + (a.nombre || t("cuenta")) : "👤 " + t("entrar");
  $("#theme").textContent = document.documentElement.dataset.theme === "dark" ? "☀️" : "🌙";
  const pal = DB.hoy ? DB.hoy.palabras || {} : {};
  const tk = idx.map(i => pal[i.code] ? `<span>${i.flag} <b>${esc(pal[i.code].w)}</b> · ${esc(L === "es" ? pal[i.code].es : pal[i.code].en)}</span>` : "").join("");
  $("#ticker").innerHTML = tk + tk;
  pie();
}
function pie() {
  const redes = Object.entries(CFG.redes).filter(([, u]) => u).map(([k, u]) => `<li><a href="${esc(u)}" target="_blank" rel="noopener">${k[0].toUpperCase() + k.slice(1)}</a></li>`).join("");
  const tg = CFG.telegram[L] || CFG.telegram.es;
  $("#pie").innerHTML = `<div class="fgrid">
   <div><div class="brand" style="color:#fff"><img src="logo.svg" alt=""><span>LinguaTurbo<small style="color:#94a3b8">${t("lema")}</small></span></div>
    <p style="font-size:14px;max-width:460px">${L === "es" ? "15 idiomas, exámenes oficiales y técnicas de estudio rápido. Una web de" : "15 languages, official exams and fast study techniques. A website by"} ${CFG.empresa}.</p></div>
   <div><h4>${t("idiomas")}</h4><ul>${(DB.idx ? DB.idx.idiomas : []).slice(0, 8).map(i => `<li><a href="#idioma/${i.code}">${i.flag} ${esc(tx(i.name))}</a></li>`).join("")}</ul></div>
   <div><h4>LinguaTurbo</h4><ul><li><a href="${L === "es" ? "guias/" : "guides/"}">${L === "es" ? "Guías gratis" : "Free guides"}</a></li><li><a href="#como">${t("como")}</a></li><li><a href="#planes">${t("planes")}</a></li><li><a href="#blog">${t("blog")}</a></li><li><a href="privacidad.html">${t("privacidad")}</a></li><li><a href="legal.html">${t("legal")}</a></li><li><a href="mailto:${CFG.contacto}">${t("contacto")}</a></li></ul></div>
   <div><h4>${t("siguenos")}</h4><ul>${tg ? `<li><a href="${esc(tg)}" target="_blank" rel="noopener">Telegram</a></li>` : ""}${redes || `<li class="muted">${t("pronto")}</li>`}</ul>
    <h4 style="margin-top:14px">${t("otrasWebs")}</h4><ul>${CFG.otrasWebs.map(w => `<li><a href="${w[0]}" target="_blank" rel="noopener">${w[1]}</a></li>`).join("")}</ul></div>
  </div><div class="copy">© ${new Date().getFullYear()} ${CFG.empresa} · ${CFG.direccion} · ${CFG.telefono || ""} · <a href="mailto:${CFG.contacto}">${CFG.contacto}</a> · ${t("derechos")}</div>`;
}

/* ====== PÁGINAS ====== */
const V = {};

V.inicio = () => {
  const idx = DB.idx || { idiomas: [], totales: {} }, tot = idx.totales || {}, h = DB.hoy || {}, p = h.pildora || {};
  const v = p.verbo || {}, f = p.frase || {}, tr = p.truco || {}, tec = p.tecnica || {};
  const arts = (DB.arts || []).slice(0, 5);
  const exams = []; const vistos = {};
  ["en", "es", "fr", "de", "ja", "zh"].forEach(c => { const i = idx.idiomas.find(x => x.code === c); if (i) (i.exams || []).slice(0, 2).forEach(e => { if (!vistos[e]) { vistos[e] = 1; exams.push([i.flag, e, c]); } }); });
  const tg = CFG.telegram[L] || CFG.telegram.es;
  const elegir = `<section class="card" id="elige-idioma" style="margin-bottom:18px"><h2 class="sec" style="margin:0 0 12px">🌍 ${L === "es" ? "¿Qué idioma quieres aprender?" : "Which language do you want to learn?"}</h2><div style="display:flex;flex-wrap:wrap;gap:10px">${(idx.idiomas || []).map(i => `<a class="btn" style="display:inline-flex;align-items:center;gap:8px" href="#idioma/${i.code}"><span>${i.flag}</span>${esc(tx(i.name))}</a>`).join("")}</div></section>`;
  return `${elegir}<div class="grid3">
  <aside class="left">
   <div class="card"><h3>💊 ${t("pildora")} ${p.flag || ""}</h3>
    <div class="muted" style="font-size:13px">${esc(tx(p.nombre))} · ${esc(h.fecha || "")}</div>
    <p><b>${t("verbo")}:</b> <span class="pill-big">${esc(v.w || "")}</span> <span class="pron">${esc(v.pron || "")}</span><br>= ${esc(L === "es" ? v.es : v.en)}</p>
    <p><b>${t("frase")}:</b> ${esc(f.w || "")} <span class="pron">${esc(f.pron || "")}</span><br>= ${esc(L === "es" ? f.es : f.en)}</p>
    ${tr ? `<p><b>💡 ${t("truco")}:</b> ${esc(tx(tr))}</p>` : ""}
    ${p.idioma ? `<button class="btn sm" onclick="hablar('${esc((v.w || "").replace(/'/g, ""))}','${p.idioma}')">🔊 ${t("escuchar")}</button> <a class="btn sm" href="#idioma/${p.idioma}">${t("abrir")} →</a>` : ""}
   </div>
   ${retoHTML()}
   <div class="card"><h3>🌍 ${t("palabraDia")}</h3><div class="word-list">${idx.idiomas.map(i => { const w = (h.palabras || {})[i.code]; return w ? `<div><span>${i.flag} <b>${esc(w.w)}</b></span><span class="muted">${esc(L === "es" ? w.es : w.en)}</span></div>` : ""; }).join("")}</div></div>
  </aside>
  <section>
   <div class="hero"><h1>${t("heroT")}</h1><p>${t("heroP")}</p>
    <a class="btn" href="#idiomas">🌍 ${t("empezar")}</a> <a class="btn acc" href="#entrenador">🧠 ${t("entrenar")}</a>
    <div class="stats">${[[tot.idiomas || idx.idiomas.length, "sIdiomas"], [tot.verbos, "sVerbos"], [tot.frases, "sFrases"], [tot.examenes, "sExamenes"], [(DB.tec || []).length, "sTecnicas"], [(DB.bib || []).length, "sRecursos"]].map(([n, k]) => `<div class="stat"><b>${n || 0}</b><span>${t(k)}</span></div>`).join("")}</div>
   </div>
   <h2 class="sec">🌍 ${t("idiomas")}</h2>
   <div class="langs">${idx.idiomas.map(cardIdioma).join("")}</div>
   <h2 class="sec">🚀 ${t("velocidad")}</h2>
   <div class="speeds"><a class="speed s1" href="#metodos"><h4>⚡ ${t("rapido")}</h4><p>${t("rapidoP")}</p></a><a class="speed s2" href="#metodos"><h4>⚖️ ${t("medio")}</h4><p>${t("medioP")}</p></a><a class="speed s3" href="#metodos"><h4>🌱 ${t("lento")}</h4><p>${t("lentoP")}</p></a><a class="speed s4" href="#metodos"><h4>🎯 ${t("directo")}</h4><p>${t("directoP")}</p></a></div>
   <h2 class="sec">🧠 ${t("cerebroT")}</h2>
   <div class="items">${(DB.tec || []).slice(0, 6).map(x => `<a class="item" href="#cerebro" style="color:inherit"><div style="font-size:28px">${x.icono}</div><b>${esc(tx(x.titulo))}</b><p class="muted" style="margin:6px 0 0;font-size:14px">${esc(tx(x.resumen))}</p></a>`).join("")}</div>
  </section>
  <aside>
   ${P.actual() ? "" : `<div class="card" style="border-color:var(--pri)"><h3>👤 ${t("unete")}</h3><p class="muted" style="font-size:14px">${t("uneteP")}</p><a class="btn pri" href="#cuenta">${t("entrar")}</a></div>`}
   ${tec.titulo ? `<div class="card"><h3>🧠 ${t("tecnicaDia")}</h3><b>${esc(tx(tec.titulo))}</b><p class="muted" style="font-size:14px">${esc(tx(tec.resumen))}</p><a href="#cerebro">${t("leerMas")} →</a></div>` : ""}
   <div class="card"><h3>📰 ${t("ultimos")}</h3>${arts.length ? arts.map(a => `<p style="margin:0 0 10px"><a href="#blog/${a.fecha}">${a.flag || ""} ${esc(tx(a.titulo))}</a><br><span class="muted" style="font-size:12px">${a.fecha}</span></p>`).join("") : `<p class="muted">${t("pronto")}</p>`}</div>
   <div class="card"><h3>🎓 ${t("examDest")}</h3>${exams.slice(0, 10).map(e => `<a class="tag" href="#idioma/${e[2]}/examenes">${e[0]} ${esc(e[1])}</a>`).join("")}<p style="margin:10px 0 0"><a href="#examenes">${t("examenes")} →</a></p></div>
   <div class="card"><h3>✈️ ${t("telegramT")}</h3><p class="muted" style="font-size:14px">${t("telegramP")}</p>${tg ? `<a class="btn pri" href="${esc(tg)}" target="_blank" rel="noopener">Telegram</a>` : `<span class="tag">${t("pronto")}</span>`}</div>
   <div class="card" style="border-color:var(--acc)"><h3>⭐ ${t("premium")}</h3><ul style="padding-left:18px;margin:0 0 10px;font-size:14px">${t("premiumL").slice(1, 4).map(x => `<li>${x}</li>`).join("")}</ul><a class="btn acc" href="#planes">${t("planes")}</a></div>
  </aside></div>`;
};
function cardIdioma(i) {
  return `<a class="lang" href="#idioma/${i.code}"><div class="fl">${i.flag}</div><h4>${esc(tx(i.name))}</h4><div class="muted" style="font-size:14px">${esc(i.native || "")}</div>
   <div class="dots" title="${t("dificultad")}">${dots(i.difficulty)}</div><div class="muted" style="font-size:12px">${i.speakers_millions ? "≈ " + i.speakers_millions + " M" : ""}</div></a>`;
}

V.idiomas = () => {
  const idx = DB.idx ? DB.idx.idiomas : [];
  return `<h2 class="sec">🌍 ${t("idiomas")}</h2><p class="muted">${L === "es" ? "Los 15 idiomas más conocidos del mundo. Los puntos indican la dificultad para un hispanohablante." : "The 15 best-known languages in the world. Dots show difficulty for a Spanish speaker."}</p>
  <div class="langs">${idx.map(cardIdioma).join("")}</div>`;
};

V.idioma = async (code, tab) => {
  const d = await idioma(code); if (!d) return `<div class="empty">—</div>`;
  tab = tab || "empieza";
  const tabs = [["empieza", "tEmpieza"], ["verbos", "tVerbos"], ["frases", "tFrases"], ["estructuras", "tEstructuras"], ["numeros", "tNumeros"], ["falsos", "tFalsos"], ["examenes", "tExamenes"], ["trucos", "tTrucos"]];
  let body = "";
  const acts = (w, key, item) => `<div class="acts"><button class="ic" title="${t("escuchar")}" onclick="hablar(this.dataset.w,'${code}')" data-w="${esc(w)}">🔊</button><button class="ic ${esFav(key) ? "on" : ""}" title="${t("favorito")}" data-fav='${esc(JSON.stringify(item))}' onclick="togFav(JSON.parse(this.dataset.fav));this.classList.toggle('on')">⭐</button></div>`;
  if (tab === "empieza") {
    const pl = d.plans || {};
    body = `<div class="grid2"><div><div class="card"><p style="font-size:17px;margin-top:0">${esc(tx(d.intro))}</p></div>
     <h2 class="sec">🎯 ${t("directo")}</h2><div class="card"><ol>${t("directoPasos").map(x => `<li>${x}</li>`).join("")}</ol><a class="btn pri" href="#entrenador/${code}">🧠 ${t("entrenar")}</a></div>
     <h2 class="sec">🚀 ${t("velocidad")}</h2><div class="items">
      <div class="item"><b>⚡ ${t("planRapido")}</b><p>${esc(tx(pl.rapido))}</p></div><div class="item"><b>⚖️ ${t("planMedio")}</b><p>${esc(tx(pl.medio))}</p></div><div class="item"><b>🌱 ${t("planLento")}</b><p>${esc(tx(pl.lento))}</p></div></div></div>
     <aside><div class="card"><h3>🔑 ${t("tVerbos")}</h3><div class="word-list">${(d.verbs || []).slice(0, 8).map(v => `<div><span><b>${esc(v.w)}</b> <span class="pron">${esc(v.pron || "")}</span></span><span class="muted">${esc(L === "es" ? v.es : v.en)}</span></div>`).join("")}</div><a href="#idioma/${code}/verbos">${t("leerMas")} →</a></div>
      <div class="card"><h3>🌍 ${L === "es" ? "Dónde se habla" : "Where it's spoken"}</h3>${((d.countries || {})[L] || []).map(c => `<span class="tag">${esc(c)}</span>`).join("")}</div></aside></div>`;
  } else if (tab === "verbos") {
    body = `<div class="items">${(d.verbs || []).map((v, n) => `<div class="item">${acts(v.w, code + ":v:" + n, { key: code + ":v:" + n, lang: code, w: v.w, pron: v.pron, es: v.es, en: v.en })}
      <div class="w">${esc(v.w)}</div><div class="pron">${esc(v.pron || "")}</div><div>= ${esc(L === "es" ? v.es : v.en)}</div>
      ${v.ex ? `<div class="ex"><b>${esc(v.ex)}</b><br><span class="muted">${esc(L === "es" ? v.ex_es : v.ex_en)}</span></div>` : ""}</div>`).join("")}</div>`;
  } else if (tab === "frases") {
    body = `<div class="items">${(d.phrases || []).map((v, n) => `<div class="item">${acts(v.w, code + ":f:" + n, { key: code + ":f:" + n, lang: code, w: v.w, pron: v.pron, es: v.es, en: v.en })}
      <div class="w">${esc(v.w)}</div><div class="pron">${esc(v.pron || "")}</div><div>= ${esc(L === "es" ? v.es : v.en)}</div></div>`).join("")}</div>`;
  } else if (tab === "estructuras") {
    body = `<div class="items">${(d.patterns || []).map(p => `<div class="item"><div class="w" style="padding:0">${esc(p.pattern)}</div><p>${esc(L === "es" ? p.es : p.en)}</p><div class="ex"><b>${esc(p.ex || "")}</b> <button class="ic" onclick="hablar(this.dataset.w,'${code}')" data-w="${esc(p.ex || "")}">🔊</button></div></div>`).join("")}</div>`;
  } else if (tab === "numeros") {
    body = `<div class="items">${(d.numbers || []).map((x, n) => `<div class="item"><span class="tag">${n + 1}</span> <span class="w" style="padding:0">${esc(x)}</span> <button class="ic" style="float:right" onclick="hablar(this.dataset.w,'${code}')" data-w="${esc(String(x).replace(/\(.*\)/, ""))}">🔊</button></div>`).join("")}</div>`;
  } else if (tab === "falsos") {
    body = `<div class="items">${(d.false_friends || []).map(x => `<div class="item"><div class="w" style="padding:0">${esc(x.w)}</div><p><b>${t("parece")}:</b> ${esc(x.looks_like_es)}<br><b>${t("realmente")}:</b> ${esc(L === "es" ? x.real_es : x.real_en)}</p></div>`).join("")}</div>`;
  } else if (tab === "examenes") {
    body = tablaExamenes((d.exams || []).map(e => Object.assign({ flag: d.flag, lname: d.name }, e)), false);
  } else if (tab === "trucos") {
    body = `<div class="items">${(d.tips || []).map((x, n) => `<div class="item"><span class="tag">💡 ${n + 1}</span><p>${esc(tx(x))}</p></div>`).join("")}</div>`;
  }
  return `<div class="lhead"><div class="fl">${d.flag}</div><div><h1>${esc(tx(d.name))} <span class="muted" style="font-size:22px">· ${esc(d.native)}</span></h1>
   <div class="facts">${d.speakers_millions ? `<span class="tag">👥 ≈ ${d.speakers_millions} ${t("hablantes")}</span>` : ""}<span class="tag">✍️ ${t("escritura")}: ${esc(tx(d.script))}</span>
   <span class="tag" title="${t("dificultad")}">📈 ${t("dificultad")}: <span class="dots">${dots(d.difficulty)}</span></span>${d.fsi_hours ? `<span class="tag">⏱️ ${t("horasFSI")}: ${d.fsi_hours}</span>` : ""}</div></div></div>
   <div class="tabs">${tabs.map(([k, n]) => `<button class="${tab === k ? "on" : ""}" onclick="location.hash='idioma/${code}/${k}'">${t(n)}</button>`).join("")}</div>${body}`;
};

function tablaExamenes(lista, conIdioma) {
  return `<div class="card" style="padding:0;overflow:auto"><table class="t"><thead><tr>${conIdioma ? `<th>${t("idioma")}</th>` : ""}<th>${t("nombre")}</th><th>${t("entidad")}</th><th>${t("niveles")}</th><th>${t("region")}</th><th></th></tr></thead><tbody>
   ${lista.map(e => `<tr>${conIdioma ? `<td>${e.flag} ${esc(tx(e.lname))}</td>` : ""}<td><b>${esc(e.name)}</b><br><span class="muted">${esc(L === "es" ? e.es : e.en)}</span></td><td>${esc(e.body)}</td><td>${esc(e.levels)}</td><td>${regionTag(e.region)}</td><td><a class="btn sm" href="${esc(e.url)}" target="_blank" rel="noopener">${t("web")} ↗</a></td></tr>`).join("")}</tbody></table></div>`;
}

V.examenes = async () => {
  const ls = await todos(); const reg = sessionStorage.getItem("ex:r") || "", lg = sessionStorage.getItem("ex:l") || "";
  let lista = []; ls.forEach(d => (d.exams || []).forEach(e => lista.push(Object.assign({ flag: d.flag, lname: d.name, code: d.code }, e))));
  if (reg) lista = lista.filter(e => e.region === reg); if (lg) lista = lista.filter(e => e.code === lg);
  const niveles = L === "es" ? [["A1", "Acceso", "Frases muy básicas para presentarte y pedir cosas sencillas."], ["A2", "Plataforma", "Situaciones cotidianas: compras, trabajo, familia."], ["B1", "Umbral", "Te desenvuelves en viajes y hablas de experiencias y planes."], ["B2", "Avanzado", "Conversas con fluidez con nativos y entiendes textos complejos."], ["C1", "Dominio operativo eficaz", "Usas el idioma con soltura en el trabajo y los estudios."], ["C2", "Maestría", "Entiendes prácticamente todo y te expresas con total precisión."]]
    : [["A1", "Breakthrough", "Very basic phrases to introduce yourself and ask for simple things."], ["A2", "Waystage", "Everyday situations: shopping, work, family."], ["B1", "Threshold", "You can cope when travelling and talk about experiences and plans."], ["B2", "Vantage", "You talk fluently with natives and understand complex texts."], ["C1", "Effective operational proficiency", "You use the language fluently at work and in studies."], ["C2", "Mastery", "You understand virtually everything and express yourself precisely."]];
  return `<h2 class="sec">🎓 ${t("examenes")}</h2>
   <div class="filters"><select onchange="sessionStorage.setItem('ex:r',this.value);ruta()"><option value="">${t("region")}: ${t("todas")}</option><option value="ES" ${reg === "ES" ? "selected" : ""}>🇪🇸 ${t("espana")}</option><option value="US" ${reg === "US" ? "selected" : ""}>🇺🇸 ${t("eeuu")}</option><option value="INT" ${reg === "INT" ? "selected" : ""}>🌍 ${t("internacional")}</option></select>
   <select onchange="sessionStorage.setItem('ex:l',this.value);ruta()"><option value="">${t("idioma")}: ${t("todos")}</option>${ls.map(d => `<option value="${d.code}" ${lg === d.code ? "selected" : ""}>${d.flag} ${esc(tx(d.name))}</option>`).join("")}</select></div>
   ${tablaExamenes(lista, true)}
   <div class="grid2" style="margin-top:22px"><div class="card"><h3>📏 ${t("mcerT")}</h3><p class="muted">${t("mcerP")}</p><table class="t">${niveles.map(n => `<tr><td><b>${n[0]}</b></td><td><b>${n[1]}</b><br><span class="muted">${n[2]}</span></td></tr>`).join("")}</table></div>
   <div class="card"><h3>✅ ${t("homologT")}</h3><p>${t("homologP")}</p></div></div>`;
};

V.metodos = () => {
  const S = L === "es" ? [
    ["⚡", t("rapido"), "s1", ["Lunes a viernes: 20 min verbos + 20 min frases + 20 min escucha con shadowing.", "Sábado: 1 conversación (aunque sea contigo mismo grabándote).", "Domingo: repaso en el Entrenador y un examen de prueba corto.", "Objetivo: nivel A2 funcional en 30 días."]],
    ["⚖️", t("medio"), "s2", ["Lunes, miércoles, viernes: 15 min Entrenador + 20 min lectura graduada.", "Martes y jueves: 15 min Entrenador + 20 min audio o serie con subtítulos.", "Fin de semana: escribe un mensaje corto y repasa favoritos.", "Objetivo: nivel B1 en 90 días según el idioma."]],
    ["🌱", t("lento"), "s3", ["Todos los días: 10 min Entrenador.", "3 días a la semana: 10 min de una técnica de Cerebro y memoria.", "1 vez por semana: una canción o vídeo corto en el idioma.", "Objetivo: base sólida en 6 meses sin agobios."]],
    ["🎯", t("directo"), "s4", t("directoPasos")]] : [
    ["⚡", t("rapido"), "s1", ["Mon–Fri: 20 min verbs + 20 min phrases + 20 min listening with shadowing.", "Saturday: 1 conversation (even recording yourself).", "Sunday: Trainer review and a short mock test.", "Goal: functional A2 in 30 days."]],
    ["⚖️", t("medio"), "s2", ["Mon, Wed, Fri: 15 min Trainer + 20 min graded reading.", "Tue and Thu: 15 min Trainer + 20 min audio or a series with subtitles.", "Weekend: write a short message and review favourites.", "Goal: B1 in 90 days depending on the language."]],
    ["🌱", t("lento"), "s3", ["Every day: 10 min Trainer.", "3 days a week: 10 min of a Brain & memory technique.", "Once a week: a song or short video in the language.", "Goal: a solid base in 6 months, stress-free."]],
    ["🎯", t("directo"), "s4", t("directoPasos")]];
  return `<h2 class="sec">🚀 ${t("metodosT")}</h2><div class="speeds">${S.map(s => `<div class="speed ${s[2]}"><h4>${s[0]} ${s[1]}</h4><p><b>${t("semana")}:</b></p><ul style="padding-left:18px;margin:6px 0 0">${s[3].map(x => `<li>${x}</li>`).join("")}</ul></div>`).join("")}</div>
   <h2 class="sec">🌍 ${L === "es" ? "Plan de cada idioma" : "Plan for each language"}</h2><div class="langs">${(DB.idx ? DB.idx.idiomas : []).map(cardIdioma).join("")}</div>`;
};

V.cerebro = () => `<h2 class="sec">🧠 ${t("cerebroT")}</h2>
  <div class="items">${(DB.tec || []).map(x => `<div class="item" id="tec-${x.id}"><div style="font-size:30px">${x.icono}</div><h3 style="margin:6px 0">${esc(tx(x.titulo))}</h3><p>${esc(tx(x.resumen))}</p>
   <b>${t("pasos")}:</b><ol style="padding-left:18px">${(x.pasos[L] || x.pasos.es).map(s => `<li>${esc(s)}</li>`).join("")}</ol><p class="muted" style="font-size:14px"><b>${t("ciencia")}:</b> ${esc(tx(x.ciencia))}</p></div>`).join("")}</div>
  <h2 class="sec">⚡ ${t("lectorT")}</h2><div class="card"><p class="muted">${t("lectorP")}</p>
   <textarea id="rs-t">${L === "es" ? "Aprender un idioma no es memorizar listas interminables. Es usar cada día las palabras que más se repiten, escucharlas, decirlas en voz alta y repasarlas justo antes de olvidarlas. Así el cerebro las guarda para siempre." : "Learning a language is not memorising endless lists. It's using the most common words every day, hearing them, saying them aloud and reviewing them right before you forget them. That way the brain keeps them forever."}</textarea>
   <div class="filters" style="margin-top:10px"><select id="rs-v">${[200, 250, 300, 400, 500, 600].map(n => `<option ${n === 300 ? "selected" : ""}>${n}</option>`).join("")}</select><span class="muted" style="align-self:center">${t("ppm")}</span>
   <button class="btn pri" onclick="lector()">▶ ${t("iniciar")}</button><button class="btn" onclick="clearInterval(window._rs)">■ ${t("parar")}</button></div><div class="rsvp" id="rs-o">—</div></div>`;
function lector() {
  clearInterval(window._rs); const w = $("#rs-t").value.split(/\s+/).filter(Boolean); let i = 0; const ms = 60000 / (+$("#rs-v").value || 300);
  window._rs = setInterval(() => { if (i >= w.length) { clearInterval(window._rs); $("#rs-o").textContent = "✔"; return; } $("#rs-o").textContent = w[i++]; }, ms);
}


/* ====== RETO DEL DÍA ====== */
function retoHTML() {
  const r = DB.reto || {}; const ps = r.preguntas || []; if (!ps.length) return "";
  const st = window._reto || (window._reto = { i: 0, ok: 0 });
  if (st.i >= ps.length) return `<div class="card" id="reto"><h3>🏆 ${t("reto")} ${r.flag || ""}</h3><p class="pill-big">${st.ok}/${ps.length} ${t("aciertos")}</p><button class="btn sm" onclick="window._reto={i:0,ok:0};document.getElementById('reto').outerHTML=retoHTML();banderas(document.getElementById('reto'))">${t("otraVez")}</button> <a class="btn sm" href="#idioma/${r.idioma}">${t("abrir")} →</a></div>`;
  const p = ps[st.i];
  return `<div class="card" id="reto"><h3>🏆 ${t("reto")} ${r.flag || ""} <span class="muted" style="font-size:13px">${st.i + 1}/${ps.length}</span></h3><p class="muted" style="margin:0">${t("retoP")}</p>
   <p class="pill-big" style="margin:6px 0">${esc(p.w)} <span class="pron">${esc(p.pron)}</span></p>
   ${p.opciones.map((o, k) => `<button class="btn sm" style="display:block;width:100%;margin:5px 0;text-align:left" onclick="retoResp(${k})">${esc(L === "es" ? o.es : o.en)}</button>`).join("")}</div>`;
}
function retoResp(k) {
  const r = DB.reto; const st = window._reto; const p = r.preguntas[st.i]; const ok = p.opciones[k].ok;
  if (ok) st.ok++; toast(ok ? "✅" : "❌ " + (p.opciones.find(o => o.ok) || {})[L]);
  st.i++; const e = document.getElementById("reto"); e.outerHTML = retoHTML(); banderas(document.getElementById("reto"));
}

/* ====== ENTRENADOR (cajas de Leitner) ====== */
const INTERVALO = [0, 1, 3, 7, 14, 30];
V.entrenador = async (code, mazo) => {
  code = code || P.get("perfil", {}).objetivo || "en"; mazo = mazo || "verbos";
  const d = await idioma(code); if (!d) return "";
  let cartas;
  if (mazo === "favs") cartas = P.get("favs", []).filter(f => f.lang === code).map(f => ({ key: f.key, w: f.w, pron: f.pron, es: f.es, en: f.en }));
  else cartas = (mazo === "frases" ? d.phrases : d.verbs || []).map((v, n) => ({ key: code + (mazo === "frases" ? ":f:" : ":v:") + n, w: v.w, pron: v.pron, es: v.es, en: v.en }));
  const srs = P.get("srs", {}); const hoy = HOY;
  const toca = cartas.filter(c => !srs[c.key] || srs[c.key].due <= hoy);
  const cajas = [0, 0, 0, 0, 0, 0]; cartas.forEach(c => cajas[(srs[c.key] || { box: 0 }).box]++);
  window._ent = { code, mazo, toca, i: 0 };
  const c = toca[0];
  return `<h2 class="sec">🧠 ${t("entT")}</h2><p class="muted">${t("entP")}</p>
  <div class="filters"><select onchange="location.hash='entrenador/'+this.value+'/${mazo}'">${CODES.map(x => `<option value="${x}" ${x === code ? "selected" : ""}>${(DB.idx.idiomas.find(i => i.code === x) || {}).flag || ""} ${esc(tx((DB.idx.idiomas.find(i => i.code === x) || {}).name))}</option>`).join("")}</select>
   <div class="seg">${[["verbos", "verbos"], ["frases", "frases"], ["favs", "favs"]].map(([k, n]) => `<button class="${mazo === k ? "on" : ""}" onclick="location.hash='entrenador/${code}/${k}'">${t(n)}</button>`).join("")}</div>
   <span class="tag">📌 ${toca.length} ${t("pendientes")}</span></div>
  <div class="flash" id="flash">${c ? tarjeta(c, code) : `<div class="card">${t("terminado")} 🎉</div>`}
   <div class="boxes">${cajas.map((n, i) => `<span>${t("caja")} ${i}: <b>${n}</b></span>`).join("")}</div></div>`;
};
function tarjeta(c, code) {
  return `<div class="flashcard" onclick="this.querySelector('.r').style.display='block'"><div class="big">${esc(c.w)}</div><div class="pron">${esc(c.pron || "")}</div>
   <div class="r" style="display:none;margin-top:14px;font-size:22px">= ${esc(L === "es" ? c.es : c.en)}</div><div class="muted" style="margin-top:10px;font-size:13px">${t("girar")}</div></div>
   <div class="row"><button class="btn" onclick="hablar(this.dataset.w,'${code}')" data-w="${esc(c.w)}">🔊</button><button class="btn" onclick="responder(false)">${t("noLoSabia")}</button><button class="btn pri" onclick="responder(true)">${t("loSabia")}</button></div>`;
}
function responder(ok) {
  const e = window._ent; const c = e.toca[e.i]; if (!c) return;
  const srs = P.get("srs", {}); const s = srs[c.key] || { box: 0 };
  s.box = ok ? Math.min(5, s.box + 1) : 0;
  s.due = new Date(Date.now() + INTERVALO[s.box] * 864e5).toISOString().slice(0, 10); srs[c.key] = s; P.set("srs", srs);
  const st = marcarDia(); st.repasos = (st.repasos || 0) + 1; P.set("stats", st);
  if (!ok) e.toca.push(c);
  e.i++; const n = e.toca[e.i];
  $("#flash").firstElementChild.outerHTML; // mantiene las cajas
  const cont = $("#flash"); const boxes = cont.querySelector(".boxes").outerHTML;
  cont.innerHTML = (n ? tarjeta(n, e.code) : `<div class="card">${t("terminado")} 🎉</div>`) + boxes;
}

V.biblioteca = () => `<h2 class="sec">📚 ${t("bibT")}</h2><p class="muted">${t("bibP")}</p>
  <div class="items">${(DB.bib || []).map(b => `<div class="item"><b style="font-size:17px">${esc(b.nombre)}</b> <span class="tag">${esc(b.tipo)}</span><p>${esc(L === "es" ? b.es : b.en)}</p>
   <div>${b.idiomas.map(c => c === "todos" ? `<span class="tag">🌍 ${t("todos")}</span>` : `<span class="tag">${(DB.idx.idiomas.find(i => i.code === c) || {}).flag || c}</span>`).join("")}</div>
   <a class="btn sm" style="margin-top:8px" href="${esc(b.url)}" target="_blank" rel="noopener">${t("abrir")} ↗</a></div>`).join("")}</div>`;

V.blog = (fecha) => {
  const arts = DB.arts || [];
  if (fecha) { const a = arts.find(x => x.fecha === fecha); if (a) return `<a href="#blog">${t("volver")}</a><article class="card art" style="margin-top:12px;max-width:900px"><h1>${a.flag || ""} ${esc(tx(a.titulo))}</h1><p class="muted">${a.fecha}</p>${tx(a.texto).split("\n\n").map(p => `<p>${esc(p)}</p>`).join("")}<a class="btn pri" href="#idioma/${a.idioma}">${t("abrir")} →</a></article>`; }
  return `<h2 class="sec">📰 ${t("blogT")}</h2><div class="items">${arts.map(a => `<a class="item" style="color:inherit" href="#blog/${a.fecha}"><span style="font-size:30px">${a.flag || ""}</span><h3 style="margin:6px 0">${esc(tx(a.titulo))}</h3><p class="muted" style="font-size:13px">${a.fecha}</p><p style="font-size:14px">${esc(tx(a.texto).slice(0, 160))}…</p></a>`).join("") || `<div class="empty">${t("pronto")}</div>`}</div>`;
};

V.planes = () => `<h2 class="sec" style="justify-content:center">⭐ ${t("planesT")}</h2><div class="plans">
  <div class="plan"><h3>${t("gratis")}</h3><div class="price">0 €</div><div class="muted">${t("gratisP")}</div><ul>${t("gratisL").map(x => `<li>✅ ${x}</li>`).join("")}</ul><a class="btn pri" href="#cuenta">${t("entrar")}</a></div>
  <div class="plan prem"><h3>${t("premium")}</h3><div class="price">${CFG.premiumPrecio} <span class="muted" style="font-size:16px">${t("premiumP")}</span></div><span class="tag">${t("pronto")}</span><ul>${t("premiumL").map(x => `<li>⭐ ${x}</li>`).join("")}</ul>
   <a class="btn acc" href="mailto:${CFG.contacto}?subject=${encodeURIComponent(L === "es" ? "Quiero LinguaTurbo Premium" : "I want LinguaTurbo Premium")}">${t("quieroPremium")}</a></div></div>`;

V.como = () => `<h2 class="sec">❓ ${t("comoT")}</h2><div class="items">${t("comoL").map(x => `<div class="item"><h3 style="margin-top:0">${x[0]}</h3><p>${x[1]}</p></div>`).join("")}</div>`;

V.cuenta = async () => {
  const a = P.actual();
  if (!a) return `<div style="max-width:560px;margin:0 auto" class="card"><h2 style="margin-top:0">👤 ${t("cuentaT")}</h2><p class="muted">${t("cuentaP")}</p>
   <form onsubmit="event.preventDefault();P.entrar(this.n.value,this.e.value);toast(t('bienvenido'));cabecera();ruta()"><p><input type="text" name="n" placeholder="${t("tuNombre")}" required style="width:100%"></p><p><input type="email" name="e" placeholder="${t("tuCorreo")}" required style="width:100%"></p><button class="btn pri">${t("crear")}</button></form>
   ${P.lista().length ? `<p class="muted" style="margin-top:16px">${t("cambiar")}:</p>${P.lista().map(p => `<button class="btn sm" onclick="localStorage.setItem('ai:actual','${esc(p.id)}');cabecera();ruta()">👤 ${esc(p.nombre || p.email)}</button>`).join(" ")}` : ""}</div>`;
  const st = marcarDia(); const srs = P.get("srs", {}); const dom = Object.values(srs).filter(s => s.box >= 4).length;
  const pf = P.get("perfil", { objetivo: "en", vel: "medio" }); const favs = P.get("favs", []);
  const obj = DB.idx.idiomas.find(i => i.code === pf.objetivo) || {};
  return `<div class="grid2"><div>
   <div class="hero" style="padding:26px"><h1 style="font-size:30px">👋 ${esc(a.nombre || "")}</h1><p style="margin:0">${esc(a.email)} · ${t("cuentaT")}</p>
    <div class="stats" style="grid-template-columns:repeat(4,1fr)"><div class="stat"><b>🔥 ${st.racha || 0}</b><span>${t("racha")}</span></div><div class="stat"><b>${st.repasos || 0}</b><span>${t("repasos")}</span></div><div class="stat"><b>${dom}</b><span>${t("dominadas")}</span></div><div class="stat"><b>${favs.length}</b><span>${t("misFavs")}</span></div></div></div>
   <div class="card"><h3>🎯 ${t("miPlan")} · ${obj.flag || ""} ${esc(tx(obj.name))}</h3><ol>${t("directoPasos").map(x => `<li>${x}</li>`).join("")}</ol><a class="btn pri" href="#entrenador/${pf.objetivo}">🧠 ${t("entrenar")}</a> <a class="btn" href="#idioma/${pf.objetivo}">${t("abrir")} →</a></div>
   <h2 class="sec">⭐ ${t("misFavs")}</h2>${favs.length ? `<div class="items">${favs.map(f => `<div class="item"><div class="acts"><button class="ic" onclick="hablar(this.dataset.w,'${f.lang}')" data-w="${esc(f.w)}">🔊</button><button class="ic" title="${t("quitar")}" onclick="togFav({key:'${esc(f.key)}'});ruta()">✖</button></div><span class="tag">${(DB.idx.idiomas.find(i => i.code === f.lang) || {}).flag || ""}</span><div class="w">${esc(f.w)}</div><div class="pron">${esc(f.pron || "")}</div><div>= ${esc(L === "es" ? f.es : f.en)}</div></div>`).join("")}</div>` : `<div class="card muted">${t("sinFavs")}</div>`}
  </div><aside><div class="card"><h3>⚙️ ${t("cuentaT")}</h3>
   <form onsubmit="event.preventDefault();P.set('perfil',{objetivo:this.o.value,vel:this.v.value});toast(t('guardado'));ruta()">
    <p>${t("idiomaObj")}<br><select name="o" style="width:100%">${DB.idx.idiomas.map(i => `<option value="${i.code}" ${i.code === pf.objetivo ? "selected" : ""}>${i.flag} ${esc(tx(i.name))}</option>`).join("")}</select></p>
    <p>${t("miVel")}<br><select name="v" style="width:100%">${["rapido", "medio", "lento", "directo"].map(v => `<option value="${v}" ${v === pf.vel ? "selected" : ""}>${t(v)}</option>`).join("")}</select></p><button class="btn pri">${t("guardar")}</button></form></div>
   ${P.esAdmin() ? `<div class="card" style="border-color:var(--acc)"><h3>🛠️ ${t("adminT")}</h3><a class="btn acc" href="#admin">${t("abrir")} →</a></div>` : ""}
   <div class="card"><button class="btn" onclick="P.salir();cabecera();location.hash='inicio'">${t("salir")}</button> <button class="btn" onclick="P.salir();cabecera();ruta()">${t("cambiar")}</button></div></aside></div>`;
};

V.admin = async () => {
  if (!P.esAdmin()) { location.hash = "cuenta"; return ""; }
  const e = await j("estado.json", {}) || {}; const pub = await j("publicaciones.json", {}) || {}; const h = pub.hoy || {};
  const mt = await j("mantenimiento.json", {}) || {}; const mj = await j("mejoras.json", {}) || {};
  const tot = e.totales || {}; const ej = (e.ejecuciones || []).slice().reverse();
  const redes = [["instagram", "Instagram"], ["facebook", "Facebook"], ["tiktok", "TikTok"], ["pinterest", "Pinterest"], ["x", "X"], ["telegram", "Telegram"]];
  const conex = [["Telegram", !!(e.motores || []).find(m => m.id === "telegram" && m.ok)], ["Instagram", !!CFG.redes.instagram], ["Facebook", !!CFG.redes.facebook], ["TikTok", !!CFG.redes.tiktok], ["Pinterest", !!CFG.redes.pinterest], ["Google Search Console", false], ["Bing Webmaster", false]];
  return `<h2 class="sec">🛠️ ${t("adminT")}</h2><p class="muted">${t("adminP")} · ${t("ultimaEj")}: <b>${esc(e.ultima_ejecucion || "—")}</b></p>
   <div class="kpis">${[["🌍", tot.idiomas, t("sIdiomas")], ["🔑", tot.verbos, t("sVerbos")], ["💬", tot.frases, t("sFrases")], ["🎓", tot.examenes, t("sExamenes")], ["🧠", tot.tecnicas, t("sTecnicas")], ["📚", tot.recursos, t("sRecursos")], ["📰", tot.articulos, t("blog")], ["👤", P.lista().length, L === "es" ? "perfiles en este equipo" : "profiles on this device"]].map(k => `<div class="kpi">${k[0]}<b>${k[1] || 0}</b><span class="muted">${k[2]}</span></div>`).join("")}</div>
   <div class="grid2" style="margin-top:20px"><div>
    <h2 class="sec">⚙️ ${t("motores")}</h2>${(e.motores || []).map(m => `<div class="motor"><div><b>${esc(tx(m))}</b><br><span class="muted" style="font-size:13px">${esc(m.dato || "")}</span></div><span class="${m.ok ? "ok" : "warn"}">${m.ok ? "● OK" : "● …"}</span></div>`).join("") || `<div class="card muted">—</div>`}
    <h2 class="sec">📣 ${t("pubHoy")}</h2>${redes.map(([k, n]) => { const p = h[k]; if (!p) return ""; const txt = p[L] || p.es || ""; return `<div class="card" style="margin-bottom:10px"><b>${n}</b> <button class="btn sm" style="float:right" data-c="${esc(txt)}" onclick="copiar(this.dataset.c)">${t("copiar")}</button><pre class="post">${esc(txt)}</pre></div>`; }).join("")}
   </div><aside>
    <div class="card"><h3>📈 ${t("historial")}</h3><div class="bars">${ej.map(x => `<i title="${esc(x.cuando)}" style="height:${x.ok ? 100 : 40}%;background:${x.ok ? "var(--ok)" : "var(--bad)"}"></i>`).join("")}</div></div>
    <div class="card"><h3>⚠️ ${t("avisos")}</h3>${(e.avisos || []).length ? e.avisos.map(a => `<p style="font-size:14px;margin:0 0 8px"><span class="${a.nivel === "error" ? "bad" : a.nivel === "arreglado" ? "ok" : "warn"}">●</span> <b>${esc(a.idioma)}</b>: ${esc(a.texto)}</p>`).join("") : `<p class="ok">${t("sinAvisos")}</p>`}</div>
    <div class="card"><h3>🛡️ ${t("mant")}</h3><p style="font-size:14px;margin:0">✔ ${mt.revisado || 0} · ${t("arreglados")}: <b>${(mt.arreglado || []).length}</b><br>${t("enLinea")}: <span class="${mt.web_en_linea ? "ok" : "warn"}">${mt.web_en_linea ? "● OK" : "● …"}</span><br>${t("enlacesRotos")}: <b>${(mt.enlaces_rotos || []).length}</b></p>${(mt.arreglado || []).map(x => `<span class="tag">🔧 ${esc(x)}</span>`).join("")}</div>
    <div class="card"><h3>🚀 ${t("mejoras")}</h3><p style="font-size:14px"><b>${t("hechoHoy")}:</b> ${esc(((mj.hechas || [])[0] || {}).hecho ? mj.hechas[0].hecho.join(", ") : "—")}</p><b style="font-size:14px">${t("ideas")}:</b><ul style="padding-left:18px;font-size:14px;margin:6px 0">${(mj.ideas || []).map(x => `<li>${esc(x)}</li>`).join("")}</ul></div>
    <div class="card"><h3>🔌 ${t("conexiones")}</h3>${conex.map(c => `<div class="motor" style="padding:8px"><span>${c[0]}</span><span class="${c[1] ? "ok" : "warn"}">${c[1] ? "● OK" : "● " + t("pronto")}</span></div>`).join("")}</div>
   </aside></div>`;
};

/* ====== ASISTENTE ====== */
const NOMBRES = {};
function norm(s) { return String(s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[¿?¡!.,;:"'«»]/g, " ").replace(/\s+/g, " ").trim(); }
async function bot(q) {
  const ls = await todos(); const n = " " + norm(q) + " ";
  ls.forEach(d => { [d.name.es, d.name.en, d.native, d.code === "zh" ? "chino" : "", d.code === "zh" ? "mandarin" : ""].filter(Boolean).forEach(x => NOMBRES[norm(x)] = d.code); });
  let code = null; Object.keys(NOMBRES).sort((a, b) => b.length - a.length).some(k => { if (k.length > 2 && n.includes(" " + k + " ")) { code = NOMBRES[k]; return true; } return false; });
  const d = code ? DB.lang[code] : null; const nm = d ? d.flag + " " + tx(d.name) : "";
  const m = n.match(/(?:como se dice|como digo|how do you say|how to say|traduce|translate)\s+(.+?)\s+(?:en|in)\s+/);
  if (m || (/ se dice | say /.test(n) && d)) {
    const palabra = m ? m[1].trim() : n.replace(/.*(se dice|say)/, "").trim();
    const pool = (d ? [d] : ls).flatMap(x => (x.phrases || []).concat(x.verbs || []).map(p => Object.assign({ lg: x }, p)));
    const r = pool.filter(p => norm(p.es).includes(palabra) || norm(p.en).includes(palabra)).slice(0, 5);
    if (r.length) return r.map(p => `${p.lg.flag} ${p.w}${p.pron ? " (" + p.pron + ")" : ""} = ${L === "es" ? p.es : p.en}`).join("\n") + `\n\n🔊 ${L === "es" ? "Puedes escucharlo en la página del idioma." : "You can listen to it on the language page."}`;
  }
  if (/examen|exam|certific|titulo|cambridge|eoi|dele|toefl|ielts/.test(n)) {
    if (d) return `🎓 ${nm}:\n` + (d.exams || []).map(e => `• ${e.name} (${e.body}) · ${e.levels}`).join("\n") + `\n\n→ #idioma/${code}/examenes`;
    return (L === "es" ? "🎓 Tenemos los exámenes oficiales de los 15 idiomas, con filtro por España, EE. UU. e internacional. Dime el idioma, por ejemplo «exámenes de francés»." : "🎓 We list the official exams for all 15 languages, filtered by Spain, USA and international. Tell me the language, e.g. «French exams».");
  }
  if (/plan|rapido|rapida|lento|medio|fast|slow|medium|dias|days|empezar|start/.test(n) && d) {
    const k = /rapid|fast|30/.test(n) ? "rapido" : /lent|slow|tranquil|6 mes|6 month/.test(n) ? "lento" : /medi|90/.test(n) ? "medio" : null;
    const pl = d.plans || {};
    return k ? `${nm} · ${t(k)}\n${tx(pl[k])}` : `${nm}\n⚡ ${tx(pl.rapido)}\n\n⚖️ ${tx(pl.medio)}\n\n🌱 ${tx(pl.lento)}`;
  }
  if (/verbo|verb/.test(n) && d) return `🔑 ${nm}:\n` + (d.verbs || []).slice(0, 10).map(v => `• ${v.w}${v.pron ? " (" + v.pron + ")" : ""} = ${L === "es" ? v.es : v.en}`).join("\n");
  if (/frase|phrase|saludo|greet/.test(n) && d) return `💬 ${nm}:\n` + (d.phrases || []).slice(0, 10).map(v => `• ${v.w}${v.pron ? " (" + v.pron + ")" : ""} = ${L === "es" ? v.es : v.en}`).join("\n");
  if (/numero|number|contar|count/.test(n) && d) return `🔢 ${nm}: ` + (d.numbers || []).join(" · ");
  if (/facil|easy|dificil|difficult|hard/.test(n)) {
    const o = ls.slice().sort((a, b) => (a.difficulty || 9) - (b.difficulty || 9));
    return (L === "es" ? "Para un hispanohablante, de más fácil a más difícil:\n" : "For a Spanish speaker, from easiest to hardest:\n") + o.map(x => `${x.flag} ${tx(x.name)} ${dots(x.difficulty)}`).join("\n");
  }
  if (/memori|memoria|memory|recordar|remember|olvid|forget|cerebro|brain|leer|read|tecnica|technique|concentr|focus/.test(n)) {
    return `🧠 ` + (DB.tec || []).slice(0, 6).map(x => `${x.icono} ${tx(x.titulo)}: ${tx(x.resumen)}`).join("\n\n") + "\n\n→ #cerebro";
  }
  if (/premium|precio|price|pagar|pay|suscrip|subscri|telegram/.test(n)) return `⭐ ${t("premium")} (${CFG.premiumPrecio} ${t("premiumP")}, ${t("pronto").toLowerCase()}):\n` + t("premiumL").map(x => "• " + x).join("\n") + `\n\n${t("gratis")}: ` + t("gratisL").slice(0, 4).join(", ") + "…";
  if (/cuenta|account|favorit|perfil|profile|registr|sign/.test(n)) return t("cuentaP") + "\n→ #cuenta";
  if (d) return `${nm} · ${d.native}\n${tx(d.intro)}\n\n→ #idioma/${code}`;
  return t("botNo");
}
function botMsg(txt, quien) {
  const e = document.createElement("div"); e.className = "m " + quien;
  e.innerHTML = esc(txt).replace(/→ (#[\w/]+)/g, '→ <a href="$1">$1</a>'); $("#bot-msgs").appendChild(e); banderas(e); $("#bot-msgs").scrollTop = 1e6;
}
function botInit() {
  $("#bot-btn").onclick = () => { const b = $("#bot"); b.classList.toggle("open"); if (!b._ini) { b._ini = 1; botMsg(t("botHola"), "b"); } $("#bot-chips").innerHTML = t("chips").map(c => `<button>${esc(c)}</button>`).join(""); $("#bot-chips").querySelectorAll("button").forEach(x => x.onclick = () => preguntar(x.textContent)); $("#bot-q").focus(); };
  $("#bot-x").onclick = () => $("#bot").classList.remove("open");
  $("#bot-f").onsubmit = ev => { ev.preventDefault(); const q = $("#bot-q").value.trim(); if (q) preguntar(q); $("#bot-q").value = ""; };
}
async function preguntar(q) { botMsg(q, "u"); botMsg(await bot(q), "b"); }


/* ====== BANDERAS (Windows no dibuja los emojis de bandera: se cambian por imagenes) ====== */
const RE_FLAG = /([\u{1F1E6}-\u{1F1FF}]{2})/u;
function banderas(root) {
  const w = document.createTreeWalker(root || document.body, NodeFilter.SHOW_TEXT); const nodos = [];
  while (w.nextNode()) if (RE_FLAG.test(w.currentNode.nodeValue) && !w.currentNode.parentNode.closest("textarea,input,script")) nodos.push(w.currentNode);
  nodos.forEach(n => {
    const f = document.createDocumentFragment();
    n.nodeValue.split(RE_FLAG).forEach(p => {
      if (RE_FLAG.test(p) && [...p].length === 2) {
        const cc = [...p].map(c => String.fromCharCode(c.codePointAt(0) - 0x1F1E6 + 97)).join("");
        const i = document.createElement("img"); i.src = "https://flagcdn.com/w80/" + cc + ".png"; i.alt = cc.toUpperCase(); i.className = "flag"; i.loading = "lazy"; f.appendChild(i);
      } else if (p) f.appendChild(document.createTextNode(p));
    });
    n.parentNode.replaceChild(f, n);
  });
}

/* ====== RUTAS ====== */
async function ruta() {
  const p = (location.hash.slice(1) || "inicio").split("/"); const f = V[p[0]] || V.inicio;
  const app = $("#app"); app.innerHTML = await f(p[1], p[2]); cabecera(); banderas(document.body); window.scrollTo(0, 0);
  window.__t0 = window.__t0 || document.title;
  document.title = p[0] === "inicio" ? window.__t0 : (t(p[0]) || "") + " · LinguaTurbo";
}
async function arrancar() {
  const th = localStorage.getItem("ai:tema") || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
  document.documentElement.dataset.theme = th;
  [DB.idx, DB.hoy, DB.arts, DB.tec, DB.bib, DB.reto] = await Promise.all([j("idiomas.json", { idiomas: [], totales: {} }), j("hoy.json", {}), j("articulos.json", []), j("tecnicas.json", []), j("biblioteca.json", []), j("reto.json", {})]);
  $("#seg-lang").onclick = e => { const l = e.target.dataset.l; if (l) { L = l; localStorage.setItem("ai:ui", l); ruta(); } };
  $("#theme").onclick = () => { const n = document.documentElement.dataset.theme === "dark" ? "light" : "dark"; document.documentElement.dataset.theme = n; localStorage.setItem("ai:tema", n); cabecera(); banderas(document.querySelector("header")); };
  $("#burger").onclick = () => $("#menu").classList.toggle("open");
  window.addEventListener("hashchange", () => { $("#menu").classList.remove("open"); ruta(); });
  botInit(); marcarDia(); await ruta();
}
arrancar();
