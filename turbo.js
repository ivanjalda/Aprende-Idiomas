/* LinguaTurbo · capa "Turbo": rachas y metas diarias, resúmenes de exámenes, Premium,
   Mi espacio organizado, acceso con Google, Telegram personal y atención al cliente.
   Community16 LLC · se carga después de app.js y amplía sus secciones sin romperlas. */
"use strict";

/* ====== AJUSTES NUEVOS (se rellenan cuando el dueño autorice cada conexión) ====== */
Object.assign(CFG, {
  contacto: "info@linguaturbo.com",
  social: "social@linguaturbo.com",
  telefono: "+1 505 437 5675",
  api: "",               // dirección del Worker de Cloudflare (suscriptores, Telegram personal, chat)
  googleClientId: "",    // ID de cliente de Google para "Entrar con Google"
  telegramBot: "",       // nombre del bot de LinguaTurbo, sin @ (p. ej. LinguaTurboBot)
  stripePremium: "",     // enlace de pago de Stripe del plan Premium mensual (solo cuando exista y lo autorice el dueño)
  stripeAnual: "",       // enlace de pago del plan anual (opcional)
  stripeExamPro: "",     // enlace de pago de Exam Pro, 6 meses (opcional)
  premiumPrecio: ""      // precio aprobado por el dueño; vacío = "Próximamente"
});

/* ====== TEXTOS ====== */
Object.assign(T.es, {
  resumenes: "Resúmenes", premiumMenu: "Premium",
  confianza: "✅ Sin tarjeta · ✅ Sin contraseñas · ✅ Sin publicidad ni cookies · Una web de Community16 LLC (Albuquerque, Nuevo México, EE. UU.)",
  entrarRapido: "Tarda 10 segundos: solo tu nombre y tu correo. Sin tarjeta y sin contraseña.",
  guiasT: "Guías gratis más buscadas",
  ofertaT: "Gratis para empezar hoy. Premium para llegar más lejos.",
  ofertaP: "LinguaTurbo te enseña cualquiera de 15 idiomas empezando por lo que más se usa, con retos diarios, audio, entrenador inteligente y la preparación de los exámenes oficiales (Cambridge, IELTS, TOEFL, EOI, DELE, DELF, Goethe, JLPT, HSK…).",
  queGratis: "Gratis", quePremium: "Premium", precioPronto: "Precio: próximamente",
  rachaT: "Tu racha", rachaDias: "días seguidos", metaHoy: "Meta de hoy", xp: "XP", nivel: "Nivel",
  rachaCero: "¡Empieza hoy tu racha! Haz el reto del día o 10 tarjetas.",
  rachaHoyOk: "¡Hoy ya has estudiado! Tu racha está a salvo. 🔥",
  rachaPeligro: "Tu racha está en peligro: estudia 5 minutos hoy para no perderla.",
  metaCumplida: "🎉 ¡Meta diaria cumplida!", ganasXP: "+{n} XP",
  hito: "🏅 ¡Nuevo logro: {n} días seguidos!",
  motiv: ["¡Muy bien! Cada día cuenta.", "¡Sigue así, tu cerebro ya está cambiando!", "Pequeños pasos, grandes idiomas.", "¡Imparable! 🔥", "Lo difícil es empezar, y ya lo has hecho.", "Hoy un poco, mañana fluidez."],
  metaElige: "Elige tu meta diaria", metaSuave: "Suave · 10 XP", metaNormal: "Normal · 20 XP", metaIntensa: "Intensa · 40 XP",
  calendario: "Tus últimos 28 días", logros: "Logros", sinLogros: "Tus logros aparecerán aquí al estudiar.",
  porIdioma: "Por idioma", estudiar: "Estudiar", progreso: "Progreso",
  resT: "Resúmenes de los exámenes oficiales", resP: "Estructura real de cada examen, peso oficial de cada parte, consejos, errores típicos y un plan de 4 semanas.",
  partes: "Partes del examen", peso: "Peso", minutos: "min", consejos: "Consejos", errores: "Errores típicos", plan4: "Plan de 4 semanas", fuente: "Fuente oficial", duracion: "Duración", puntuacion: "Puntuación",
  pesoNota: "Los porcentajes son el peso oficial de cada parte en la nota final.",
  pensarT: "Piensa en el idioma", poliT: "Aprende varios idiomas a la vez", plan30T: "Plan de 30 días para entrenar tu cerebro", familiasT: "Familias de idiomas: lo que ya sabes te ayuda",
  premiumT: "LinguaTurbo Premium", premiumSub: "Todo lo gratis, más material exclusivo para aprender más rápido y aprobar tu examen.",
  premiumIncl: ["Guía descargable en PDF de cada idioma (15), con gráficos y tablas", "Audios propios de verbos y frases para escuchar en cualquier sitio", "Resúmenes y planes de estudio de los exámenes oficiales", "Telegram personal: tu píldora diaria y tus avisos en privado", "Plan de 30 días para pensar en el idioma", "Sin publicidad"],
  gratisIncl: ["Los 15 idiomas: verbos, frases, estructuras y audio", "Retos diarios, rachas y metas como en una app", "Entrenador con repaso inteligente", "Resumen de cada examen oficial", "Mi espacio con favoritos y progreso", "Asistente y atención al cliente"],
  muestraT: "Descarga gratis una muestra", muestraP: "Mira cómo es una guía Premium antes de suscribirte.",
  avisame: "Avísame cuando abra Premium", suscribirT: "Suscríbete gratis", suscribirP: "Recibe la píldora diaria y novedades. Sin spam, te das de baja cuando quieras.",
  tuEmail: "Tu correo", enviar: "Suscribirme", gracias: "¡Gracias! Te hemos apuntado.", graciasMail: "Se abrirá tu correo para confirmar la suscripción.",
  tgT: "Tu Telegram personal", tgP: "Conecta Telegram y recibe tu píldora diaria y tus avisos en privado, en tu idioma.", tgBtn: "Conectar mi Telegram", tgPronto: "Telegram personal: muy pronto",
  googleBtn: "Entrar con Google", o: "o",
  altaT: "Último paso: confirma tu alta", altaP: "Pulsa el botón: se abre tu correo con tus datos ya escritos para info@linguaturbo.com. Así te enviamos tu plan y la píldora diaria.", altaBtn: "Enviar mi alta", altaOkT: "Alta enviada", altaOkP: "¡Gracias! Te escribiremos a tu correo con tu plan y las novedades.", altaAsunto: "Alta gratis LinguaTurbo", altaCuerpo: "Quiero recibir mi plan de estudio gratis y la píldora diaria de LinguaTurbo.", altaNombre: "Nombre", altaCorreo: "Correo", altaIdioma: "Idioma que aprendo", altaRitmo: "Ritmo", altaWeb: "Idioma de la web",
  humano: "Hablar con una persona", humanoOk: "Te hemos pasado con el equipo. Te responderemos lo antes posible.",
  faq: {
    precio: "Empezar es gratis: los 15 idiomas, retos diarios, entrenador y resúmenes de exámenes. Premium añade guías PDF descargables, audios propios, Telegram personal y planes de examen. Su precio se anunciará muy pronto.",
    pago: "Por ahora no cobramos nada: todo lo que ves es gratis. Cuando abra Premium, el pago será seguro con tarjeta a través de Stripe.",
    cancelar: "Cuando abra Premium podrás cancelar cuando quieras, sin permanencia. Si tienes cualquier duda escríbenos a {mail}.",
    reembolso: "Las devoluciones las revisa una persona del equipo. Escríbenos a {mail} con tu correo de registro y te ayudamos.",
    cuenta: "Tu espacio se guarda en tu dispositivo, sin contraseñas. Entra en «Mi espacio» con tu nombre y correo (o con Google cuando esté activo). Para borrar tus datos pulsa «Salir» o escríbenos a {mail}.",
    certificado: "LinguaTurbo te prepara para los exámenes oficiales, pero no expide certificados: el título lo da cada organismo (Cambridge, Instituto Cervantes, EOI, Goethe…). Mira «Resúmenes de exámenes».",
    contacto: "Puedes escribirnos a {mail}. Somos LinguaTurbo, de Community16 LLC (Albuquerque, Nuevo México, EE. UU.).",
    telegram: "Con Telegram personal recibirás cada mañana tu píldora diaria en privado y en tu idioma. Lo activas desde «Mi espacio»."
  }
});
Object.assign(T.en, {
  resumenes: "Summaries", premiumMenu: "Premium",
  confianza: "✅ No card · ✅ No password · ✅ No ads or cookies · By Community16 LLC (Albuquerque, New Mexico, USA)",
  entrarRapido: "Takes 10 seconds: just your name and email. No card, no password.",
  guiasT: "Most searched free guides",
  ofertaT: "Free to start today. Premium to go further.",
  ofertaP: "LinguaTurbo teaches you any of 15 languages starting with what people use most, with daily challenges, audio, a smart trainer and preparation for official exams (Cambridge, IELTS, TOEFL, EOI, DELE, DELF, Goethe, JLPT, HSK…).",
  queGratis: "Free", quePremium: "Premium", precioPronto: "Price: coming soon",
  rachaT: "Your streak", rachaDias: "day streak", metaHoy: "Today's goal", xp: "XP", nivel: "Level",
  rachaCero: "Start your streak today! Do the daily challenge or 10 cards.",
  rachaHoyOk: "You've already studied today! Your streak is safe. 🔥",
  rachaPeligro: "Your streak is at risk: study 5 minutes today to keep it.",
  metaCumplida: "🎉 Daily goal reached!", ganasXP: "+{n} XP",
  hito: "🏅 New achievement: {n}-day streak!",
  motiv: ["Great job! Every day counts.", "Keep going, your brain is already changing!", "Small steps, big languages.", "Unstoppable! 🔥", "Starting is the hard part, and you did it.", "A little today, fluency tomorrow."],
  metaElige: "Choose your daily goal", metaSuave: "Light · 10 XP", metaNormal: "Regular · 20 XP", metaIntensa: "Intense · 40 XP",
  calendario: "Your last 28 days", logros: "Achievements", sinLogros: "Your achievements will appear here as you study.",
  porIdioma: "By language", estudiar: "Study", progreso: "Progress",
  resT: "Official exam summaries", resP: "The real structure of each exam, the official weight of each part, tips, common mistakes and a 4-week plan.",
  partes: "Exam parts", peso: "Weight", minutos: "min", consejos: "Tips", errores: "Common mistakes", plan4: "4-week plan", fuente: "Official source", duracion: "Duration", puntuacion: "Scoring",
  pesoNota: "Percentages are the official weight of each part in the final score.",
  pensarT: "Think in the language", poliT: "Learn several languages at once", plan30T: "30-day plan to train your brain", familiasT: "Language families: what you know helps you",
  premiumT: "LinguaTurbo Premium", premiumSub: "Everything in Free, plus exclusive material to learn faster and pass your exam.",
  premiumIncl: ["Downloadable PDF guide for each language (15), with charts and tables", "Our own audio of verbs and phrases to listen anywhere", "Official exam summaries and study plans", "Personal Telegram: your daily pill and alerts in private", "30-day plan to think in the language", "No ads"],
  gratisIncl: ["All 15 languages: verbs, phrases, structures and audio", "Daily challenges, streaks and goals like an app", "Trainer with smart review", "Summary of each official exam", "My space with favourites and progress", "Assistant and customer support"],
  muestraT: "Download a free sample", muestraP: "See what a Premium guide looks like before subscribing.",
  avisame: "Tell me when Premium opens", suscribirT: "Subscribe for free", suscribirP: "Get the daily pill and news. No spam, unsubscribe anytime.",
  tuEmail: "Your email", enviar: "Subscribe", gracias: "Thanks! You're on the list.", graciasMail: "Your email app will open to confirm the subscription.",
  tgT: "Your personal Telegram", tgP: "Connect Telegram and get your daily pill and alerts in private, in your language.", tgBtn: "Connect my Telegram", tgPronto: "Personal Telegram: coming soon",
  googleBtn: "Sign in with Google", o: "or",
  altaT: "Last step: confirm your sign-up", altaP: "Tap the button: your email app opens with your details already written to info@linguaturbo.com. That way we can send you your plan and the daily pill.", altaBtn: "Send my sign-up", altaOkT: "Sign-up sent", altaOkP: "Thanks! We'll email you your plan and news.", altaAsunto: "LinguaTurbo free sign-up", altaCuerpo: "I want my free study plan and LinguaTurbo's daily pill.", altaNombre: "Name", altaCorreo: "Email", altaIdioma: "Language I'm learning", altaRitmo: "Pace", altaWeb: "Site language",
  humano: "Talk to a person", humanoOk: "We've passed you to the team. We'll reply as soon as possible.",
  faq: {
    precio: "Starting is free: all 15 languages, daily challenges, the trainer and exam summaries. Premium adds downloadable PDF guides, our own audio, personal Telegram and exam plans. Its price will be announced very soon.",
    pago: "Right now we charge nothing: everything you see is free. When Premium opens, payment will be secure by card through Stripe.",
    cancelar: "When Premium opens you'll be able to cancel anytime, no commitment. Any question, write to {mail}.",
    reembolso: "Refunds are reviewed by a person on our team. Write to {mail} with your sign-up email and we'll help you.",
    cuenta: "Your space is saved on your device, no passwords. Open «My space» with your name and email (or with Google when it's live). To delete your data press «Log out» or write to {mail}.",
    certificado: "LinguaTurbo prepares you for official exams, but doesn't issue certificates: each body awards its own (Cambridge, Instituto Cervantes, EOI, Goethe…). See «Exam summaries».",
    contacto: "You can write to us at {mail}. We are LinguaTurbo, by Community16 LLC (Albuquerque, New Mexico, USA).",
    telegram: "With personal Telegram you'll get your daily pill every morning in private, in your language. Turn it on from «My space»."
  }
});

/* ====== RACHAS, XP Y METAS (estilo app) ====== */
const HITOS = [3, 7, 14, 30, 60, 100, 200, 365];
function diaISO(off) { return new Date(Date.now() + (off || 0) * 864e5).toISOString().slice(0, 10); }
function actividad() { return P.get("actividad", {}); }          // { "2026-12-06": xp, ... }
function rachaActual() {
  const a = actividad(); let n = 0, off = a[HOY] ? 0 : -1;
  while (a[diaISO(off)]) { n++; off--; }
  return n;
}
function metaDiaria() { return P.get("meta", 20); }
function xpTotal() { return Object.values(actividad()).reduce((s, x) => s + x, 0); }
function nivelDe(x) { return Math.floor(Math.sqrt(x / 25)) + 1; }
function ganarXP(n, motivo) {
  const a = actividad(); const antes = a[HOY] || 0; const rachaAntes = rachaActual();
  a[HOY] = antes + n;
  const dias = Object.keys(a).sort(); while (dias.length > 400) delete a[dias.shift()];
  P.set("actividad", a);
  const m = metaDiaria();
  if (antes < m && a[HOY] >= m) setTimeout(() => toast(t("metaCumplida")), 900);
  const r = rachaActual();
  if (r > rachaAntes && HITOS.includes(r)) {
    const l = P.get("logros", []); if (!l.includes(r)) { l.push(r); P.set("logros", l); setTimeout(() => toast(t("hito").replace("{n}", r)), 1700); }
  }
  toast(t("ganasXP").replace("{n}", n) + (motivo ? " · " + motivo : ""));
  const c = document.getElementById("racha-card"); if (c) c.outerHTML = rachaHTML();
}
function rachaHTML() {
  const r = rachaActual(), a = actividad(), hoyXP = a[HOY] || 0, m = metaDiaria();
  const pct = Math.min(100, Math.round(hoyXP / m * 100));
  const msg = r === 0 ? t("rachaCero") : hoyXP > 0 ? t("rachaHoyOk") : t("rachaPeligro");
  const semana = [...Array(7)].map((_, i) => { const d = diaISO(i - 6); return `<i title="${d}" class="${a[d] ? "on" : ""}${d === HOY ? " hoy" : ""}">${(L === "es" ? ["D","L","M","X","J","V","S"] : ["S","M","T","W","T","F","S"])[new Date(d + "T12:00:00").getDay()]}</i>`; }).join("");
  return `<div class="card racha" id="racha-card"><div class="racha-top"><div class="fuego ${r ? "vivo" : ""}">🔥<b>${r}</b></div>
   <div style="flex:1"><h3 style="margin:0">${t("rachaT")} · ${r} ${t("rachaDias")}</h3><p class="muted" style="margin:4px 0 8px;font-size:14px">${msg}</p>
   <div class="barra"><span style="width:${pct}%"></span></div><div class="muted" style="font-size:12px;margin-top:4px">${t("metaHoy")}: ${hoyXP}/${m} ${t("xp")} · ${t("nivel")} ${nivelDe(xpTotal())}</div></div></div>
   <div class="semana">${semana}</div></div>`;
}
/* Sumar XP a lo que ya existe: entrenador, reto, escuchar y favoritos */
(function () {
  const _resp = window.responder; window.responder = function (ok) { _resp(ok); ganarXP(ok ? 2 : 1); };
  const _reto = window.retoResp; window.retoResp = function (k) {
    const r = DB.reto; const st = window._reto; const p = r && r.preguntas[st.i]; const ok = p && p.opciones[k].ok;
    _reto(k); ganarXP(ok ? 5 : 1, ok ? "✅" : "");
  };
  const _hab = window.hablar; let ultimo = 0; window.hablar = function (txt, code) { _hab(txt, code); if (Date.now() - ultimo > 4000) { ultimo = Date.now(); ganarXP(1); } };
})();

/* ====== PORTADA: oferta clara + racha ====== */
const _inicio = V.inicio;
V.inicio = () => {
  let h = _inicio();
  const oferta = `<div class="oferta card"><div><h2 style="margin:0 0 6px">${t("ofertaT")}</h2><p class="muted" style="margin:0">${t("ofertaP")}</p></div>
   <div class="oferta-col"><span class="tag int">✅ ${t("queGratis")}: ${L === "es" ? "0 €" : "$0"}</span><span class="tag" style="background:#fef3c7;color:#92400e">⭐ ${t("quePremium")}: ${CFG.premiumPrecio ? esc(CFG.premiumPrecio) : t("precioPronto").split(": ")[1]}</span>
   <a class="btn pri" href="#cuenta">${t("entrar")}</a> <a class="btn acc" href="#premium">⭐ ${t("premiumMenu")}</a></div></div>
   <p class="confianza">${t("confianza")}</p>`;
  h = h.replace("<section>", "<section>" + rachaHTML());
  const G = L === "es"
    ? [["guias/eoi-certificado.html", "🇪🇸 Certificado EOI"], ["guias/ielts-o-toefl.html", "IELTS o TOEFL"], ["guias/cambridge-b2-first.html", "Cambridge B2 First"], ["guias/idiomas-mas-faciles.html", "Idiomas más fáciles"], ["guias/pensar-en-otro-idioma.html", "Pensar en otro idioma"], ["guias/", "Todas las guías →"]]
    : [["guides/learn-spanish.html", "Learn Spanish fast"], ["guides/toefl-ibt.html", "TOEFL 2026 guide"], ["guides/ielts-vs-toefl.html", "IELTS vs TOEFL"], ["guides/duolingo-english-test.html", "Duolingo English Test"], ["guides/easiest-languages-to-learn.html", "Easiest languages"], ["guides/", "All guides →"]];
  h = h.replace("</section>", `<h2 class="sec">📑 ${t("guiasT")}</h2><div class="items">${G.map(g => `<a class="item" style="color:inherit" href="${g[0]}"><b>${g[1]}</b></a>`).join("")}</div></section>`);
  return oferta + h;
};

/* ====== RESÚMENES DE EXÁMENES ====== */
async function resumenes() { if (!DB.res) DB.res = await j("examenes_resumen.json", { examenes: [] }); return DB.res.examenes || []; }
const COLORES = ["#4f46e5", "#0ea5a4", "#f59e0b", "#dc2626", "#7c3aed", "#16a34a"];
function graficoPesos(partes) {
  const ps = partes.filter(p => p.peso); if (!ps.length) return "";
  let acc = 0; const segs = ps.map((p, i) => { const s = `${COLORES[i % 6]} ${acc}% ${acc + p.peso}%`; acc += p.peso; return s; }).join(",");
  return `<div class="dona-wrap"><div class="dona" style="background:conic-gradient(${segs})"></div><div>${ps.map((p, i) => `<div class="leyenda"><i style="background:${COLORES[i % 6]}"></i>${esc(tx(p.nombre))} · <b>${p.peso}%</b></div>`).join("")}</div></div><p class="muted" style="font-size:12px">${t("pesoNota")}</p>`;
}
V.resumenes = async (id) => {
  const ex = await resumenes();
  if (!ex.length) return `<h2 class="sec">📑 ${t("resT")}</h2><div class="empty">${t("pronto")}</div>`;
  const flag = c => ((DB.idx.idiomas.find(i => i.code === c) || {}).flag || "");
  if (id) {
    const e = ex.find(x => x.id === id); if (!e) return "";
    return `<a href="#resumenes">${t("volver")}</a><div class="grid2" style="margin-top:12px"><div>
     <div class="card"><h1 style="margin:0">${flag(e.idioma)} ${esc(e.nombre)}</h1><p class="muted">${esc(e.organismo)} · ${esc(e.nivel || "")}</p><p>${esc(tx(e.para_quien))}</p>
      <div class="facts">${e.duracion_min ? `<span class="tag">⏱️ ${t("duracion")}: ${e.duracion_min} ${t("minutos")}</span>` : ""}${e.puntuacion ? `<span class="tag">🎯 ${t("puntuacion")}: ${esc(tx(e.puntuacion))}</span>` : ""}</div></div>
     <div class="card"><h3>📋 ${t("partes")}</h3><table class="t"><tr><th></th><th>${t("peso")}</th><th>${t("minutos")}</th></tr>${(e.partes || []).map(p => `<tr><td><b>${esc(tx(p.nombre))}</b><br><span class="muted">${esc(tx(p.tareas))}</span></td><td>${p.peso ? p.peso + "%" : "—"}</td><td>${p.minutos || "—"}</td></tr>`).join("")}</table></div>
     <div class="card"><h3>🗓️ ${t("plan4")}</h3><ol>${((e.plan_4_semanas || {})[L] || []).map(x => `<li>${esc(x)}</li>`).join("")}</ol></div></div>
     <aside><div class="card"><h3>📊 ${t("peso")}</h3>${graficoPesos(e.partes || []) || `<p class="muted">—</p>`}</div>
      <div class="card"><h3>💡 ${t("consejos")}</h3><ul>${((e.consejos || {})[L] || []).map(x => `<li>${esc(x)}</li>`).join("")}</ul></div>
      <div class="card"><h3>⚠️ ${t("errores")}</h3><ul>${((e.errores || {})[L] || []).map(x => `<li>${esc(x)}</li>`).join("")}</ul></div>
      <div class="card"><a class="btn sm" href="${esc(e.url)}" target="_blank" rel="noopener">${t("fuente")} ↗</a> <a class="btn sm pri" href="#entrenador/${e.idioma}">🧠 ${t("entrenar")}</a></div></aside></div>`;
  }
  return `<h2 class="sec">📑 ${t("resT")}</h2><p class="muted">${t("resP")}</p><div class="items">${ex.map(e => `<a class="item" style="color:inherit" href="#resumenes/${e.id}">
    <div style="font-size:30px">${flag(e.idioma)}</div><h3 style="margin:6px 0">${esc(e.nombre)}</h3><p class="muted" style="margin:0 0 8px;font-size:14px">${esc(e.organismo)} · ${esc(e.nivel || "")}${e.duracion_min ? " · " + e.duracion_min + " " + t("minutos") : ""}</p>
    <div class="mini-barras">${(e.partes || []).filter(p => p.peso).map((p, i) => `<span title="${esc(tx(p.nombre))} ${p.peso}%" style="flex:${p.peso};background:${COLORES[i % 6]}"></span>`).join("")}</div></a>`).join("")}</div>`;
};

/* ====== CEREBRO: pensar en el idioma y varios idiomas ====== */
const _cerebro = V.cerebro;
V.cerebro = async () => {
  const m = DB.mc || (DB.mc = await j("metodo_cerebro.json", {}));
  const tarjeta = x => `<div class="item"><div style="font-size:28px">${x.icono || "🧠"}</div><h3 style="margin:6px 0">${esc(tx(x.titulo))}</h3><p>${esc(tx(x.resumen))}</p>
    <ol style="padding-left:18px">${((x.pasos || {})[L] || []).map(s => `<li>${esc(s)}</li>`).join("")}</ol>
    <p class="muted" style="font-size:13px">${x.minutos_dia ? "⏱️ " + x.minutos_dia + " " + t("minutos") + " · " : ""}${x.nivel ? "📈 " + esc(x.nivel) : ""}</p>${x.por_que ? `<p class="muted" style="font-size:13px"><b>${t("ciencia")}:</b> ${esc(tx(x.por_que))}</p>` : ""}</div>`;
  let extra = "";
  if ((m.pensar || []).length) extra += `<h2 class="sec">💭 ${t("pensarT")}</h2><div class="items">${m.pensar.map(tarjeta).join("")}</div>`;
  if ((m.poliglota || []).length) extra += `<h2 class="sec">🌍 ${t("poliT")}</h2><div class="items">${m.poliglota.map(tarjeta).join("")}</div>`;
  if ((m.familias || []).length) extra += `<h2 class="sec">🧬 ${t("familiasT")}</h2><div class="items">${m.familias.map(f => `<div class="item"><h3 style="margin-top:0">${esc(tx(f.familia))}</h3><p>${(f.idiomas || []).map(c => `<span class="tag">${(DB.idx.idiomas.find(i => i.code === c) || {}).flag || c}</span>`).join("")}</p><p>${esc(tx(f.ventaja))}</p></div>`).join("")}</div>`;
  const p30 = (m.plan_cerebro_30 || {})[L] || [];
  if (p30.length) extra += `<h2 class="sec">🗓️ ${t("plan30T")}</h2><div class="card"><ol class="plan30">${p30.map(x => `<li>${esc(x)}</li>`).join("")}</ol></div>`;
  return extra + _cerebro();
};

/* ====== PREMIUM Y SUSCRIPCIÓN ====== */
function formSuscripcion(origen) {
  return `<form class="suscribir" onsubmit="event.preventDefault();suscribir(this.e.value,'${origen}')"><input type="email" name="e" required placeholder="${t("tuEmail")}" value="${esc((P.actual() || {}).email || "")}"><button class="btn pri">${t("enviar")}</button></form>`;
}
async function suscribir(email, origen) {
  email = (email || "").trim(); if (!email) return;
  if (CFG.api) {
    try {
      const r = await fetch(CFG.api + "/suscribir", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ email, idioma: L, origen, objetivo: (P.get("perfil", {}) || {}).objetivo || "" }) });
      if (r.ok) { toast(t("gracias")); return; }
    } catch (e) {}
  }
  location.href = "mailto:" + CFG.contacto + "?subject=" + encodeURIComponent((origen === "premium" ? "Premium · " : "") + "LinguaTurbo: " + (L === "es" ? "suscripción" : "subscription")) + "&body=" + encodeURIComponent(email);
  toast(t("graciasMail"));
}
V.premium = async (id, ses) => {
  if (id === "ok") return premiumOk(ses);
  const hayMuestra = await fetch("muestras/linguaturbo-guia-ingles-muestra-es.pdf", { method: "HEAD" }).then(r => r.ok).catch(() => false);
  return `<div class="hero" style="text-align:center"><h1>⭐ ${t("premiumT")}</h1><p style="margin:0 auto 16px">${t("premiumSub")}</p>
  <span class="tag" style="background:#fff;color:#1e1b4b;font-size:15px">${CFG.premiumPrecio ? esc(CFG.premiumPrecio) : t("precioPronto")}</span></div>
  <div class="plans"><div class="plan"><h3>✅ ${t("gratis")} · ${L === "es" ? "0 €" : "$0"}</h3><ul>${t("gratisIncl").map(x => `<li>✅ ${x}</li>`).join("")}</ul><a class="btn pri" href="#cuenta">${t("entrar")}</a></div>
  <div class="plan prem"><h3>⭐ ${t("premium")}</h3><ul>${t("premiumIncl").map(x => `<li>⭐ ${x}</li>`).join("")}</ul>
   ${CFG.stripePremium ? botonesPago() : `<p class="muted" style="margin:0 0 6px">${t("avisame")}:</p>${formSuscripcion("premium")}`}</div></div>
  <div class="grid2" style="margin-top:22px">${hayMuestra ? `<div class="card"><h3>📄 ${t("muestraT")}</h3><p class="muted">${t("muestraP")}</p>
   <a class="btn" href="muestras/linguaturbo-guia-ingles-muestra-es.pdf" download>⬇️ PDF · Español</a> <a class="btn" href="muestras/linguaturbo-guia-ingles-muestra-en.pdf" download>⬇️ PDF · English</a></div>` : ""}
   <div class="card"><h3>✉️ ${t("suscribirT")}</h3><p class="muted">${t("suscribirP")}</p>${formSuscripcion("gratis")}</div></div>`;
};
V.planes = V.premium;

/* ====== MI ESPACIO ORGANIZADO + GOOGLE + TELEGRAM PERSONAL ====== */
function googleBoton() {
  if (!CFG.googleClientId) return "";
  setTimeout(() => {
    const pintar = () => { try { google.accounts.id.initialize({ client_id: CFG.googleClientId, callback: r => {
      try { const d = JSON.parse(decodeURIComponent(escape(atob(r.credential.split(".")[1].replace(/-/g, "+").replace(/_/g, "/"))))); P.entrar(d.name || d.given_name || "", d.email || ""); P.set("google", true); toast(t("bienvenido")); cabecera(); ruta(); } catch (e) { toast("✖"); }
    } }); google.accounts.id.renderButton(document.getElementById("g-btn"), { theme: "filled_blue", size: "large", text: "signin_with", locale: L }); } catch (e) {} };
    if (window.google && google.accounts) pintar(); else { const s = document.createElement("script"); s.src = "https://accounts.google.com/gsi/client"; s.async = true; s.onload = pintar; document.head.appendChild(s); }
  }, 0);
  return `<div id="g-btn" style="margin:6px 0 12px"></div><p class="muted" style="text-align:center;margin:0 0 8px">— ${t("o")} —</p>`;
}
function codigoPersonal() {
  let c = P.get("tgcode", ""); if (!c) { c = (crypto.getRandomValues(new Uint32Array(2))).join("").slice(0, 12); P.set("tgcode", c); }
  return c;
}
function telegramPersonal() {
  if (!CFG.telegramBot) return `<div class="card"><h3>✈️ ${t("tgT")}</h3><p class="muted">${t("tgP")}</p><span class="tag">${t("tgPronto")}</span></div>`;
  const a = P.actual() || {}; const code = codigoPersonal();
  if (CFG.api && a.email) fetch(CFG.api + "/vincular", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ email: a.email, codigo: code, idioma: L, objetivo: (P.get("perfil", {}) || {}).objetivo || "" }) }).catch(() => {});
  return `<div class="card"><h3>✈️ ${t("tgT")}</h3><p class="muted">${t("tgP")}</p><a class="btn pri" target="_blank" rel="noopener" href="https://t.me/${esc(CFG.telegramBot)}?start=${code}">${t("tgBtn")}</a></div>`;
}
/* Mientras no exista el servidor de suscriptores (CFG.api), cada alta llega como correo a info@ para que no se pierda ningún cliente */
function altaPorCorreo() {
  if (CFG.api) return "";
  const a = P.actual() || {}; if (!a.email) return "";
  if (P.get("altaMail", false)) return `<div class="card" style="margin-bottom:18px"><h3>✉️ ${t("altaOkT")}</h3><p class="muted" style="margin:0">${t("altaOkP")}</p></div>`;
  return `<div class="card" style="border-color:var(--acc);margin-bottom:18px"><h3>✉️ ${t("altaT")}</h3><p class="muted" style="font-size:14px">${t("altaP")}</p><a class="btn acc" href="${esc(altaMailto())}" onclick="P.set('altaMail',true);setTimeout(ruta,800)">${t("altaBtn")}</a></div>`;
}
function altaMailto() {
  const a = P.actual() || {}; const pf = P.get("perfil", { objetivo: "en", vel: "medio" }) || {};
  const obj = (DB.idx.idiomas || []).find(i => i.code === pf.objetivo) || {};
  const cuerpo = t("altaCuerpo") + "\n\n" + t("altaNombre") + ": " + (a.nombre || "") + "\n" + t("altaCorreo") + ": " + (a.email || "")
    + "\n" + t("altaIdioma") + ": " + (tx(obj.name) || pf.objetivo || "") + "\n" + t("altaRitmo") + ": " + (t(pf.vel) || pf.vel || "") + "\n" + t("altaWeb") + ": " + L.toUpperCase();
  return "mailto:" + CFG.contacto + "?subject=" + encodeURIComponent(t("altaAsunto")) + "&body=" + encodeURIComponent(cuerpo);
}
const _cuenta = V.cuenta;
V.cuenta = async () => {
  const a = P.actual();
  if (!a) return (await _cuenta()).replace('<form', `<p class="tag int" style="display:inline-block;margin:0 0 10px">⏱️ ${t("entrarRapido")}</p>` + googleBoton() + '<form');
  let h = await _cuenta();
  const act = actividad();
  const cal = [...Array(28)].map((_, i) => { const d = diaISO(i - 27), x = act[d] || 0; return `<i title="${d}: ${x} XP" style="opacity:${x ? Math.min(1, .35 + x / 40) : 1}" class="${x ? "on" : ""}"></i>`; }).join("");
  const logros = P.get("logros", []);
  const favs = P.get("favs", []); const grupos = {};
  favs.forEach(f => (grupos[f.lang] = grupos[f.lang] || []).push(f));
  const srs = P.get("srs", {});
  const porIdioma = Object.keys(grupos).length ? Object.entries(grupos).map(([c, l]) => { const i = DB.idx.idiomas.find(x => x.code === c) || {}; const dom = Object.entries(srs).filter(([k, s]) => k.startsWith(c + ":") && s.box >= 4).length;
    return `<div class="item"><h3 style="margin:0 0 6px">${i.flag || ""} ${esc(tx(i.name))}</h3><p class="muted" style="margin:0 0 8px">⭐ ${l.length} · ✅ ${dom}</p><a class="btn sm pri" href="#entrenador/${c}/favs">🧠 ${t("estudiar")}</a> <a class="btn sm" href="#idioma/${c}">${t("abrir")} →</a></div>`; }).join("") : "";
  const meta = metaDiaria();
  const bloque = `${rachaHTML()}
   <div class="card"><h3>🎯 ${t("metaElige")}</h3><div class="seg">${[[10, "metaSuave"], [20, "metaNormal"], [40, "metaIntensa"]].map(([n, k]) => `<button class="${meta === n ? "on" : ""}" onclick="P.set('meta',${n});ruta()">${t(k)}</button>`).join("")}</div></div>
   <div class="card"><h3>📅 ${t("calendario")}</h3><div class="cal">${cal}</div></div>
   <div class="card"><h3>🏅 ${t("logros")}</h3>${logros.length ? logros.sort((x, y) => x - y).map(n => `<span class="tag" style="background:#fef3c7;color:#92400e">🔥 ${n}</span>`).join("") : `<p class="muted">${t("sinLogros")}</p>`}</div>
   ${porIdioma ? `<h2 class="sec">📚 ${t("porIdioma")}</h2><div class="items">${porIdioma}</div>` : ""}`;
  h = h.replace(/<b>🔥 \d+<\/b>/, "<b>🔥 " + rachaActual() + "</b>");
  h = h.replace('<div class="card"><h3>🎯', bloque + '<div class="card"><h3>🎯');
  h = h.replace('<div class="grid2"><div>', '<div class="grid2"><div>' + altaPorCorreo());
  h = h.replace('<aside>', '<aside>' + telegramPersonal() + `<div class="card"><h3>⭐ ${t("premiumMenu")}</h3><p class="muted" style="font-size:14px">${t("premiumSub")}</p><a class="btn acc" href="#premium">${t("abrir")} →</a></div>`);
  return h;
};

/* ====== ATENCIÓN AL CLIENTE en el asistente ====== */
const _bot = bot;
bot = async function (q) {
  const n = " " + norm(q) + " "; const F = t("faq"); const m = s => s.replace("{mail}", CFG.contacto);
  if (/ (persona|humano|agente|soporte|support|human|someone|ayuda real) /.test(n)) { pasarAHumano(q); return t("humanoOk"); }
  if (/reembols|devoluc|refund|money back/.test(n)) return m(F.reembolso);
  if (/cancel|baja|unsubscrib/.test(n)) return m(F.cancelar);
  if (/precio|cuanto cuesta|cuesta|coste|price|cost|how much|premium/.test(n)) return m(F.precio);
  if (/pago|pagar|tarjeta|stripe|paypal|pay|card|billing|factur/.test(n)) return m(F.pago);
  if (/certificad|titulo oficial|certificate|diploma/.test(n)) return m(F.certificado);
  if (/telegram/.test(n)) return m(F.telegram);
  if (/cuenta|registr|contrasen|borrar mis datos|login|sign in|password|account|delete my data/.test(n)) return m(F.cuenta);
  if (/contact|correo|email|telefono|phone|quienes sois|who are you|empresa|company/.test(n)) return m(F.contacto);
  if (/resumen|summary/.test(n)) return (L === "es" ? "📑 Resúmenes de exámenes" : "📑 Exam summaries") + "\n→ #resumenes";
  return _bot(q);
};
function pasarAHumano(q) {
  if (CFG.api) fetch(CFG.api + "/contacto", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ mensaje: q, email: (P.actual() || {}).email || "", idioma: L }) }).catch(() => {});
  else setTimeout(() => { location.href = "mailto:" + CFG.contacto + "?subject=" + encodeURIComponent("LinguaTurbo · " + t("humano")) + "&body=" + encodeURIComponent(q); }, 1200);
}
T.es.chips = ["¿Cómo se dice gracias en japonés?", "Exámenes de inglés", "¿Cuánto cuesta Premium?", "Plan rápido de alemán", "Hablar con una persona"];
T.en.chips = ["How do you say thank you in Japanese?", "English exams", "How much is Premium?", "Fast plan for German", "Talk to a person"];

/* ====== MENÚ: añadir Resúmenes y Premium ====== */
const _cab = cabecera;
cabecera = function () {
  _cab();
  const menu = document.getElementById("menu"); if (!menu || menu.querySelector('a[href="#resumenes"]')) return;
  const ex = menu.querySelector('a[href="#examenes"]'); const r = (location.hash.slice(1) || "inicio").split("/")[0];
  if (ex) ex.insertAdjacentHTML("afterend", `<a href="#resumenes" class="${r === "resumenes" ? "on" : ""}">${t("resumenes")}</a>`);
  const co = menu.querySelector('a[href="#como"]'); if (co) co.remove();
  const pl = menu.querySelector('a[href="#planes"]'); if (pl) { pl.href = "#premium"; pl.textContent = "⭐ " + t("premiumMenu"); pl.classList.toggle("on", r === "premium" || r === "planes"); }
};

/* ====== AUDIOS PROPIOS: si existe el MP3 de LinguaTurbo, se usa; si no, la voz del navegador ====== */
(function () {
  let idx = null; fetch("audios/indice.json?v=" + HOY).then(r => r.ok ? r.json() : {}).then(d => idx = d).catch(() => idx = {});
  const _voz = window.hablar;
  window.hablar = function (texto, code) {
    const f = idx && idx[code] && idx[code][String(texto || "").trim()];
    if (f) { try { if (window._au) window._au.pause(); window._au = new Audio(f); window._au.play().catch(() => _voz(texto, code)); return; } catch (e) {} }
    _voz(texto, code);
  };
})();

/* ====== SIMULACRO TIPO TEST: 15 preguntas con reloj, con el vocabulario real de cada idioma ====== */
Object.assign(T.es, {
  simMenu: "Test", simT: "Simulacro tipo test con reloj", simP: "15 preguntas en 6 minutos con los verbos, frases y ejemplos más usados de cada idioma. Mide tu nivel de partida, gana XP y repite cuando quieras. Es práctica de LinguaTurbo, no un examen oficial.",
  simElige: "Elige el idioma", simEmpezar: "Empezar el test", simMejor: "Tu mejor nota", simPregunta: "Pregunta", simQue: "¿Qué significa?", simComo: "¿Cómo se dice?", simFrase: "¿Qué significa esta frase?",
  simFin: "¡Test terminado!", simAciertos: "aciertos", simTiempo: "Tiempo", simRepasa: "Repasa tus fallos", simTodoBien: "¡Perfecto! Sin fallos.", simRepetir: "Repetir con otras preguntas",
  simResumen: "Ver cómo es el examen oficial", simCompartir: "Compartir mi nota", simCompartirTxt: "He sacado {n}/15 en el test de {i} de LinguaTurbo. ¿Me superas? https://linguaturbo.com/#simulacro/{c}",
  simGuardar: "Entra gratis para guardar tu nota y tu racha", simSeAcabo: "⏱️ ¡Se acabó el tiempo!", simNivel: ["Empieza por lo básico: el entrenador te lo pone fácil.", "Buen comienzo: repasa tus fallos y repite mañana.", "¡Muy bien! Ya dominas lo esencial.", "¡Excelente! Estás listo para preparar el examen oficial."]
});
Object.assign(T.en, {
  simMenu: "Test", simT: "Timed practice test", simP: "15 questions in 6 minutes with the most used verbs, phrases and examples of each language. Check your starting level, earn XP and retry anytime. This is LinguaTurbo practice, not an official exam.",
  simElige: "Choose the language", simEmpezar: "Start the test", simMejor: "Your best score", simPregunta: "Question", simQue: "What does it mean?", simComo: "How do you say it?", simFrase: "What does this sentence mean?",
  simFin: "Test finished!", simAciertos: "correct", simTiempo: "Time", simRepasa: "Review your mistakes", simTodoBien: "Perfect! No mistakes.", simRepetir: "Retry with new questions",
  simResumen: "See what the official exam looks like", simCompartir: "Share my score", simCompartirTxt: "I scored {n}/15 on LinguaTurbo's {i} test. Can you beat me? https://linguaturbo.com/#simulacro/{c}",
  simGuardar: "Sign up free to save your score and streak", simSeAcabo: "⏱️ Time's up!", simNivel: ["Start with the basics: the trainer makes it easy.", "Good start: review your mistakes and retry tomorrow.", "Great! You already know the essentials.", "Excellent! You're ready to prepare the official exam."]
});
const SIM_N = 15, SIM_SEG = 360;
let SIM = null;
function simBarajar(a) { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const k = Math.floor(Math.random() * (i + 1)); [a[i], a[k]] = [a[k], a[i]]; } return a; }
function simPreguntas(d) {
  const m = d.code === L ? (L === "es" ? "en" : "es") : L;
  const base = [];
  (d.verbs || []).forEach(v => { if (v.w && v[m]) base.push({ w: v.w, s: v[m], g: "v" }); });
  (d.phrases || []).forEach(p => { if (p.w && p[m] && p[m] !== p.w) base.push({ w: p.w, s: p[m], g: "p" }); });
  const ej = (d.verbs || []).filter(v => v.ex && v["ex_" + m] && v.ex !== v["ex_" + m]).map(v => ({ w: v.ex, s: v["ex_" + m], g: "e" }));
  const qs = [];
  simBarajar(ej).slice(0, 4).forEach(x => qs.push({ tipo: "simFrase", txt: x.w, voz: x.w, ok: x.s, ops: simBarajar([x.s, ...simBarajar(ej.filter(y => y.s !== x.s)).slice(0, 3).map(y => y.s)]) }));
  simBarajar(base).slice(0, SIM_N - qs.length).forEach((x, i) => {
    const pool = base.filter(y => y.g === x.g && y.s !== x.s && y.w !== x.w);
    if (i % 3 === 2) qs.push({ tipo: "simComo", txt: x.s, voz: x.w, ok: x.w, ops: simBarajar([x.w, ...simBarajar(pool).slice(0, 3).map(y => y.w)]) });
    else qs.push({ tipo: "simQue", txt: x.w, voz: x.w, ok: x.s, ops: simBarajar([x.s, ...simBarajar(pool).slice(0, 3).map(y => y.s)]) });
  });
  return simBarajar(qs).slice(0, SIM_N);
}
function simParar() { if (SIM && SIM.reloj) clearInterval(SIM.reloj); }
window.addEventListener("hashchange", simParar);
V.simulacro = async (code) => {
  simParar(); SIM = null;
  const idi = DB.idx.idiomas || [];
  if (!code || !idi.find(i => i.code === code)) {
    return `<h2 class="sec">🎯 ${t("simT")}</h2><p class="muted">${t("simP")}</p><h3>${t("simElige")}</h3><div class="items">${idi.map(i => { const b = P.get("sim_" + i.code, null); return `<a class="item" style="color:inherit" href="#simulacro/${i.code}"><div style="font-size:30px">${i.flag}</div><h3 style="margin:6px 0">${esc(tx(i.name))}</h3><p class="muted" style="margin:0;font-size:14px">${b !== null ? `🏆 ${t("simMejor")}: ${b}/${SIM_N}` : `⏱️ ${SIM_N} · 6 ${t("minutos")}`}</p></a>`; }).join("")}</div>`;
  }
  const d = await idioma(code); if (!d) return `<div class="empty">${t("pronto")}</div>`;
  SIM = { code, nombre: tx(d.name), qs: simPreguntas(d), i: 0, ok: 0, fallos: [], t0: Date.now(), fin: false };
  setTimeout(simPintar, 0);
  return `<div class="sim card" id="sim"><p class="muted">⏳</p></div>`;
};
function simPintar() {
  const box = document.getElementById("sim"); if (!box || !SIM) return;
  if (SIM.fin || SIM.i >= SIM.qs.length) return simFin();
  const q = SIM.qs[SIM.i], pct = Math.round(SIM.i / SIM.qs.length * 100);
  box.innerHTML = `<div class="sim-top"><b>${esc(SIM.nombre)} · ${t("simPregunta")} ${SIM.i + 1}/${SIM.qs.length}</b><span class="tag" id="sim-reloj">⏱️ --:--</span></div>
   <div class="barra"><i style="width:${pct}%"></i></div>
   <p class="muted" style="margin:14px 0 4px">${t(q.tipo)}</p><h2 class="sim-q">${esc(q.txt)} <button class="btn sm" aria-label="audio" onclick="hablar(SIM.qs[SIM.i].voz,'${SIM.code}')">🔊</button></h2>
   <div class="sim-ops">${q.ops.map((o, k) => `<button class="btn" onclick="simResp(${k})">${esc(o)}</button>`).join("")}</div>`;
  if (!SIM.reloj) { simTic(); SIM.reloj = setInterval(simTic, 1000); }
}
function simTic() {
  if (!SIM) return; const r = Math.max(0, SIM_SEG - Math.floor((Date.now() - SIM.t0) / 1000));
  const e = document.getElementById("sim-reloj"); if (e) { e.textContent = "⏱️ " + Math.floor(r / 60) + ":" + String(r % 60).padStart(2, "0"); e.classList.toggle("int", r > 60); }
  if (r === 0 && !SIM.fin) { toast(t("simSeAcabo")); SIM.fin = true; simFin(); }
}
function simResp(k) {
  if (!SIM || SIM.fin || SIM.bloq) return; const q = SIM.qs[SIM.i], o = q.ops[k], bien = o === q.ok;
  SIM.bloq = true;
  document.querySelectorAll(".sim-ops button").forEach((b, j) => { if (q.ops[j] === q.ok) b.classList.add("bien"); else if (j === k) b.classList.add("mal"); b.disabled = true; });
  if (bien) SIM.ok++; else SIM.fallos.push(q);
  setTimeout(() => { SIM.bloq = false; SIM.i++; simPintar(); }, bien ? 500 : 1300);
}
function simFin() {
  simParar(); const box = document.getElementById("sim"); if (!box || !SIM) return; SIM.fin = true;
  const n = SIM.ok, seg = Math.min(SIM_SEG, Math.round((Date.now() - SIM.t0) / 1000));
  const best = P.get("sim_" + SIM.code, null); if (best === null || n > best) P.set("sim_" + SIM.code, n);
  if (n) ganarXP(n * 2, "🎯 Test");
  const nivel = t("simNivel")[n < 6 ? 0 : n < 10 ? 1 : n < 14 ? 2 : 3];
  const exa = ((DB.res && DB.res.examenes) || []).find(e => e.idioma === SIM.code);
  const share = t("simCompartirTxt").replace("{n}", n).replace("{i}", SIM.nombre).replace("{c}", SIM.code);
  box.innerHTML = `<h2 style="margin-top:0">🏁 ${t("simFin")}</h2>
   <div class="sim-nota"><div class="sim-num">${n}<small>/${SIM.qs.length}</small></div><div><p style="margin:0"><b>${Math.round(n / SIM.qs.length * 100)}%</b> ${t("simAciertos")} · ${t("simTiempo")}: ${Math.floor(seg / 60)}:${String(seg % 60).padStart(2, "0")}</p><p style="margin:6px 0 0">${nivel}</p></div></div>
   ${P.actual() ? "" : `<p class="confianza"><a href="#cuenta"><b>${t("simGuardar")}</b></a> · ${t("entrarRapido")}</p>`}
   <h3>${t("simRepasa")}</h3>${SIM.fallos.length ? `<table class="t">${SIM.fallos.map(q => `<tr><td>${esc(q.txt)} <button class="btn sm" onclick="hablar(${esc(JSON.stringify(q.voz))},'${SIM.code}')">🔊</button></td><td><b>${esc(q.ok)}</b></td></tr>`).join("")}</table>` : `<p>✅ ${t("simTodoBien")}</p>`}
   <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:14px"><button class="btn pri" onclick="ruta()">🔁 ${t("simRepetir")}</button>
   <button class="btn" onclick="simCompartir(${esc(JSON.stringify(share))})">📣 ${t("simCompartir")}</button>
   ${exa ? `<a class="btn" href="#resumenes/${exa.id}">📑 ${t("simResumen")}</a>` : ""}<a class="btn acc" href="#premium">⭐ ${t("premiumMenu")}</a></div>`;
}
function simCompartir(txt) { if (navigator.share) navigator.share({ text: txt }).catch(() => {}); else copiar(txt); }
(function () {
  const _c = cabecera;
  cabecera = function () {
    _c(); const menu = document.getElementById("menu"); if (!menu || menu.querySelector('a[href="#simulacro"]')) return;
    const r = (location.hash.slice(1) || "inicio").split("/")[0], ref = menu.querySelector('a[href="#resumenes"]');
    const a = `<a href="#simulacro" class="${r === "simulacro" ? "on" : ""}">🎯 ${t("simMenu")}</a>`;
    if (ref) ref.insertAdjacentHTML("afterend", a); else menu.insertAdjacentHTML("beforeend", a);
  };
  const _i = V.inicio;
  V.inicio = () => _i().replace(`<p class="confianza">`, `<a class="card sim-cta" href="#simulacro" style="display:flex;align-items:center;gap:14px;color:inherit;text-decoration:none"><div style="font-size:36px">🎯</div><div><b>${t("simT")}</b><p class="muted" style="margin:4px 0 0">${t("simP").split(". ")[0]}.</p></div><span class="btn pri" style="margin-left:auto">${t("simEmpezar")}</span></a><p class="confianza">`);
  const _r = V.resumenes;
  V.resumenes = async (id) => { const h = await _r(id); if (!id) return h; const e = (DB.res.examenes || []).find(x => x.id === id); return e ? h.replace(`href="#entrenador/${e.idioma}">`, `href="#simulacro/${e.idioma}">🎯 ${t("simEmpezar")}</a> <a class="btn sm" href="#entrenador/${e.idioma}">`) : h; };
})();


/* ====== MOTOR 8 · VENTAS Y COBROS (lado de la web) ======
   El cobro lo hace Stripe con enlaces que solo crea el dueño. Tras pagar, Stripe vuelve a
   linguaturbo.com/#premium/ok/{CHECKOUT_SESSION_ID} y la web pregunta al Worker si el pago entró. */
Object.assign(T.es, { pagarMes: "Hazte Premium · mensual", pagarAno: "Plan anual (ahorras)", pagarExam: "Exam Pro · 6 meses", pagoSeguro: "🔒 Pago seguro con Stripe · cancela cuando quieras",
  premiumOkT: "¡Bienvenido a Premium! ⭐", premiumOkP: "Tu plan ya está activo. Conecta tu Telegram personal y empieza hoy tu plan de examen.", premiumCompr: "Estamos confirmando tu pago…", premiumGracias: "¡Gracias por tu compra! En unos minutos te llegará la confirmación a tu correo.", premiumActivo: "⭐ Premium activo" });
Object.assign(T.en, { pagarMes: "Go Premium · monthly", pagarAno: "Yearly plan (save)", pagarExam: "Exam Pro · 6 months", pagoSeguro: "🔒 Secure payment with Stripe · cancel anytime",
  premiumOkT: "Welcome to Premium! ⭐", premiumOkP: "Your plan is active. Connect your personal Telegram and start your exam plan today.", premiumCompr: "Confirming your payment…", premiumGracias: "Thank you for your purchase! Your confirmation will reach your inbox in a few minutes.", premiumActivo: "⭐ Premium active" });
function enlacePago(u) { const e = (P.actual() || {}).email; return esc(u + (e ? (u.includes("?") ? "&" : "?") + "prefilled_email=" + encodeURIComponent(e) : "")); }
function botonesPago() {
  const b = [[CFG.stripePremium, "pagarMes", "acc"], [CFG.stripeAnual, "pagarAno", "pri"], [CFG.stripeExamPro, "pagarExam", ""]].filter(x => x[0]);
  return `<div style="display:flex;flex-direction:column;gap:8px">${b.map(([u, k, c]) => `<a class="btn ${c}" href="${enlacePago(u)}" rel="noopener">${t(k)}</a>`).join("")}<p class="muted" style="font-size:13px;margin:4px 0 0">${t("pagoSeguro")}</p></div>`;
}
async function premiumOk(ses) {
  let plan = "desconocido";
  if (CFG.api && /^cs_[A-Za-z0-9_]{8,200}$/.test(ses || "")) {
    const r = await fetch(CFG.api + "/plan", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ ses }) }).then(x => x.json()).catch(() => ({}));
    plan = r.plan || plan; if (plan === "premium") { if (r.email && !P.actual()) P.entrar("", r.email); P.set("plan", "premium"); }
  }
  const ok = plan === "premium";
  return `<div class="hero" style="text-align:center"><h1>${ok ? t("premiumOkT") : "🎉"}</h1><p style="margin:0 auto 16px">${ok ? t("premiumOkP") : t("premiumGracias")}</p>
   <a class="btn acc" href="#cuenta">${t("abrir")} · ${t("cuenta") || "Mi espacio"}</a> <a class="btn" href="#simulacro">🎯 ${t("simMenu")}</a></div>`;
}
async function refrescarPlan() {
  const a = P.actual(); const code = P.get("tgcode", null);
  if (!CFG.api || !a || !a.email || !code) return;
  const r = await fetch(CFG.api + "/plan", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ email: a.email, codigo: code }) }).then(x => x.json()).catch(() => null);
  if (r && (r.plan === "premium" || r.plan === "gratis")) P.set("plan", r.plan);
}
(function () {
  const _c = V.cuenta;
  V.cuenta = async (...a) => { await refrescarPlan(); const h = await _c(...a); return P.get("plan", "gratis") === "premium" ? h.replace("<h2", `<p><span class="tag" style="background:#fef3c7;color:#92400e;font-size:15px">${t("premiumActivo")}</span></p><h2`) : h; };
})();

/* ====== ASISTENTE «TURBO» (punto 33): acompaña, ayuda a empezar y a elegir plan; con IA si el Worker la tiene ====== */
Object.assign(T.es, {
  botHola: "👋 ¡Hola! Soy Turbo, tu compañero de idiomas en LinguaTurbo. Te ayudo a empezar, a elegir entre Gratis y Premium o a preparar tu examen oficial. ¿Qué idioma quieres aprender?",
  botEmpezar: "🚀 Empieza así (5 minutos):\n1) Haz el test con reloj para ver tu punto de partida → #simulacro\n2) Crea tu espacio gratis para guardar tu racha → #cuenta\n3) Haz el reto del día y repite mañana: la constancia es lo que más cuenta.",
  botPlan: "✅ Gratis: los 15 idiomas, retos con rachas, entrenador, test con reloj y resúmenes de exámenes.\n⭐ Premium: guías PDF, audios propios, plan de examen y Telegram personal.\nMi consejo: empieza gratis hoy y pasa a Premium cuando tengas fecha de examen → #premium",
  botNoHumano: "Esa no la sé con seguridad y no quiero inventarme nada. ¿Quieres que se la pase a una persona del equipo? Escribe «hablar con una persona»."
});
Object.assign(T.en, {
  botHola: "👋 Hi! I'm Turbo, your language buddy at LinguaTurbo. I can help you get started, choose between Free and Premium or prepare your official exam. Which language do you want to learn?",
  botEmpezar: "🚀 Start like this (5 minutes):\n1) Take the timed test to see your starting point → #simulacro\n2) Create your free space to save your streak → #cuenta\n3) Do today's challenge and come back tomorrow: consistency matters most.",
  botPlan: "✅ Free: all 15 languages, streak challenges, trainer, timed test and exam summaries.\n⭐ Premium: PDF guides, own audio, exam plan and personal Telegram.\nMy tip: start free today and go Premium once you have an exam date → #premium",
  botNoHumano: "I'm not sure about that one and I don't want to make anything up. Shall I pass it to a person on the team? Type «talk to a person»."
});
T.es.asistente = "Turbo · Asistente"; T.en.asistente = "Turbo · Assistant";
T.es.chips = ["¿Por dónde empiezo?", "¿Gratis o Premium?", "Haz el test de nivel", "Exámenes de inglés", "¿Cómo se dice gracias en japonés?", "Hablar con una persona"];
T.en.chips = ["Where do I start?", "Free or Premium?", "Take the level test", "English exams", "How do you say thank you in Japanese?", "Talk to a person"];
const HIST = [];
(function () {
  const _b = bot;
  bot = async function (q) {
    const n = " " + norm(q) + " ";
    let r;
    if (/por donde empiezo|como empiezo|como empezar|empezar de cero|where do i start|how do i start|get started|getting started|soy principiante|beginner/.test(n)) r = t("botEmpezar");
    else if (/test de nivel|nivel|level test|placement|my level/.test(n)) r = (L === "es" ? "🎯 Test con reloj: 15 preguntas en 6 minutos, en cualquiera de los 15 idiomas." : "🎯 Timed test: 15 questions in 6 minutes, in any of the 15 languages.") + "\n→ #simulacro";
    else if (/gratis o premium|free or premium|que plan|which plan|merece la pena premium|worth it|diferencia|difference/.test(n)) r = t("botPlan");
    else r = await _b(q);
    if (r === t("botNo") && CFG.api) {
      const d = await fetch(CFG.api + "/chat", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ mensaje: q, idioma: L, historial: HIST.slice(-6) }) }).then(x => x.json()).catch(() => ({}));
      if (d.humano) r = t("humanoOk"); else if (d.respuesta) r = d.respuesta;
    }
    if (r === t("botNo")) r = t("botNoHumano");
    HIST.push({ r: "u", t: q }, { r: "bot", t: r }); if (HIST.length > 12) HIST.splice(0, 2);
    return r;
  };
})();

/* Preguntas frecuentes de la portada (las añade el motor 5 en index.html): solo en Inicio y en el idioma elegido */
function faqPortada() {
  const s = document.getElementById("faq"); if (!s) return;
  const r = (location.hash.slice(1) || "inicio").split("/")[0];
  s.style.display = r === "inicio" ? "" : "none";
  s.querySelectorAll("[lang]").forEach(d => { d.style.display = d.getAttribute("lang") === (L === "es" ? "es" : "en") ? "" : "none"; });
}
window.addEventListener("hashchange", () => setTimeout(faqPortada, 0));
(function () { const _r = ruta; ruta = function () { const x = _r.apply(this, arguments); setTimeout(faqPortada, 0); return x; }; })();
setTimeout(faqPortada, 0);

/* ====== Portada: elegir idioma lo PRIMERO (mejora nº 1 del estudio de competencia: Babbel y Busuu) ====== */
Object.assign(T.es, { quieresT: "¿Qué idioma quieres aprender?", quieresP: "Elige uno y empieza ya: es gratis y sin tarjeta.", empiezaGratis: "Empieza gratis", sinTarjeta: "Sin tarjeta", examenFila: "¿Tienes examen? Mide tu nivel en 6 minutos" });
Object.assign(T.en, { quieresT: "Which language do you want to learn?", quieresP: "Pick one and start now: free, no card needed.", empiezaGratis: "Start free", sinTarjeta: "No card needed", examenFila: "Got an exam? Check your level in 6 minutes" });
(function () {
  const _i = V.inicio;
  V.inicio = () => {
    const idi = (DB.idx && DB.idx.idiomas) || [];
    const sel = `<div class="elige card"><h1 class="elige-t">${t("quieresT")}</h1><p class="muted" style="margin:0 0 14px">${t("quieresP")}</p>
     <div class="elige-g">${idi.map(i => `<a class="elige-i" href="#idioma/${i.code}"><span>${i.flag}</span><b>${esc(tx(i.name))}</b></a>`).join("")}</div>
     <div class="elige-cta"><a class="btn pri" href="#cuenta">${t("empiezaGratis")}</a><span class="muted">✓ ${t("sinTarjeta")}</span><a class="btn" href="#simulacro">🎯 ${t("examenFila")}</a></div></div>`;
    // un solo título principal en la página: el del selector
    return sel + _i().replace(/<h1(\s|>)/, '<h2 class="h1-como"$1').replace('</h1>', '</h2>');
  };
})();
