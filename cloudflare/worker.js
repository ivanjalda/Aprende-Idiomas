/* LinguaTurbo · Worker privado de Cloudflare (gratis)
   - Guarda suscriptores (correo, plan, idioma, chat de Telegram) en Cloudflare KV: NUNCA en el repositorio público.
   - Telegram personal: cada usuario abre t.me/<bot>?start=<código> desde «Mi espacio» y recibe sus avisos en privado.
   - Chat de atención: lo que el asistente no resuelve llega al Telegram del dueño.
   - Cada mañana manda a cada usuario su píldora del día (y extras si es Premium).

   Variables (Cloudflare → Worker → Settings):
     KV namespace ligado como  USERS
     Secretos: TELEGRAM_TOKEN (bot de LinguaTurbo), OWNER_CHAT_ID (Telegram del dueño), WEBHOOK_SECRET (texto al azar)
               STRIPE_WEBHOOK_SECRET (whsec_… del aviso de pago de Stripe; solo cuando el dueño lo autorice)
     IA (opcional, gratis): enlace "AI" de Workers AI para el asistente de la web
     Texto:    SITE = https://linguaturbo.com
   Rutas: POST /suscribir · POST /vincular · POST /contacto · POST /tg/<WEBHOOK_SECRET> (Telegram) · GET /salud
          POST /stripe (aviso de pago de Stripe → activa o quita Premium) · POST /plan (la web comprueba si el pago entró)
          POST /chat (asistente de la web con IA; si no hay IA, la web usa sus respuestas fijas)
   Motor 8 · ventas y cobros: no crea productos ni enlaces de pago; solo escucha los avisos firmados de Stripe.
*/
const CORS = { "Access-Control-Allow-Origin": "https://linguaturbo.com", "Access-Control-Allow-Methods": "POST, GET, OPTIONS", "Access-Control-Allow-Headers": "Content-Type" };
const json = (d, s = 200) => new Response(JSON.stringify(d), { status: s, headers: { "Content-Type": "application/json", ...CORS } });
const emailOk = e => typeof e === "string" && e.length < 200 && /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(e);
const limpio = (s, n = 500) => String(s || "").replace(/[<>]/g, "").slice(0, n);

async function tg(env, metodo, datos) {
  if (!env.TELEGRAM_TOKEN) return null;
  const r = await fetch(`https://api.telegram.org/bot${env.TELEGRAM_TOKEN}/${metodo}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(datos) });
  return r.json().catch(() => null);
}
async function leerUsuario(env, email) { const v = await env.USERS.get("u:" + email.toLowerCase()); return v ? JSON.parse(v) : null; }
async function guardarUsuario(env, u) { await env.USERS.put("u:" + u.email.toLowerCase(), JSON.stringify(u)); }


/* ---------- Motor 8 · ventas y cobros: avisos firmados de Stripe ---------- */
const hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, "0")).join("");
async function firmaStripeOk(cuerpo, cabecera, secreto, ahora = Date.now()) {
  if (!cabecera || !secreto) return false;
  const partes = Object.fromEntries(String(cabecera).split(",").map(p => p.split("=")).filter(p => p.length === 2).map(([k, v]) => [k.trim(), v.trim()]));
  const firmas = String(cabecera).split(",").filter(p => p.trim().startsWith("v1=")).map(p => p.trim().slice(3));
  const t = Number(partes.t); if (!t || !firmas.length || Math.abs(ahora / 1000 - t) > 300) return false;
  const k = await crypto.subtle.importKey("raw", new TextEncoder().encode(secreto), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const esperado = hex(await crypto.subtle.sign("HMAC", k, new TextEncoder().encode(t + "." + cuerpo)));
  return firmas.some(f => f.length === esperado.length && [...f].reduce((d, c, i) => d | (c.charCodeAt(0) ^ esperado.charCodeAt(i)), 0) === 0);
}
const ACTIVO = ["active", "trialing"];
async function ponerPlan(env, email, plan, extra = {}) {
  const u = (await leerUsuario(env, email)) || { email: email.toLowerCase(), alta: new Date().toISOString(), idioma: "en" };
  const antes = u.plan; u.plan = plan; Object.assign(u, extra);
  if (plan === "premium" && antes !== "premium") u.premiumDesde = new Date().toISOString();
  await guardarUsuario(env, u); return { u, cambio: antes !== plan };
}
const BIENVENIDA = {
  es: "⭐ ¡Bienvenido a LinguaTurbo Premium! Tu plan ya está activo. Entra en linguaturbo.com → «Mi espacio» para empezar. Cualquier duda, escríbeme aquí.",
  en: "⭐ Welcome to LinguaTurbo Premium! Your plan is active. Go to linguaturbo.com → «My space» to start. Any question, just write here."
};
async function avisoStripe(env, ev) {
  const o = (ev.data && ev.data.object) || {};
  const dueño = txt => env.OWNER_CHAT_ID ? tg(env, "sendMessage", { chat_id: env.OWNER_CHAT_ID, text: txt }) : null;
  if (ev.type === "checkout.session.completed") {
    const email = (o.customer_details && o.customer_details.email) || o.customer_email;
    if (!emailOk(email)) { await dueño("⚠️ LinguaTurbo: pago recibido sin correo del cliente. Revísalo en Stripe."); return "sin-correo"; }
    if (o.payment_status && o.payment_status !== "paid" && o.payment_status !== "no_payment_required") return "pendiente";
    const pagoUnico = o.mode === "payment"; // Exam Pro: pago único de 6 meses
    const { u, cambio } = await ponerPlan(env, email, "premium", { stripeCliente: o.customer || null, premiumHasta: pagoUnico ? new Date(Date.now() + 183 * 864e5).toISOString() : null });
    if (o.customer) await env.USERS.put("cus:" + o.customer, u.email);
    if (o.id) await env.USERS.put("ses:" + o.id, u.email, { expirationTtl: 60 * 60 * 24 * 30 });
    const imp = o.amount_total != null ? ` · ${(o.amount_total / 100).toFixed(2)} ${String(o.currency || "").toUpperCase()}` : "";
    await dueño(`💰 LinguaTurbo: ¡nueva venta Premium!${imp}`);
    if (cambio && u.chat && u.activo !== false) await tg(env, "sendMessage", { chat_id: u.chat, text: BIENVENIDA[u.idioma === "es" ? "es" : "en"] });
    return "premium";
  }
  if (ev.type === "customer.subscription.updated" || ev.type === "customer.subscription.deleted") {
    const email = o.customer ? await env.USERS.get("cus:" + o.customer) : null; if (!email) return "cliente-desconocido";
    const plan = ev.type === "customer.subscription.updated" && ACTIVO.includes(o.status) ? "premium" : "gratis";
    const { cambio } = await ponerPlan(env, email, plan);
    if (cambio && plan === "gratis") await dueño("ℹ️ LinguaTurbo: una suscripción Premium ha terminado.");
    return plan;
  }
  if (ev.type === "invoice.payment_failed") { await dueño("⚠️ LinguaTurbo: un cobro de Premium ha fallado. Stripe lo reintentará solo."); return "fallo-avisado"; }
  return "ignorado";
}

/* ---------- Asistente de la web («Turbo») con IA gratis de Cloudflare ---------- */
const POLITICA = {
  es: "Eres Turbo, el asistente de LinguaTurbo (linguaturbo.com), de Community16 LLC (Albuquerque, Nuevo México, EE. UU.). Tono: cercano, motivador y breve (máximo 4 frases). Ayudas a aprender idiomas y a elegir cómo empezar. Datos reales: 15 idiomas gratis (verbos, frases y estructuras con audio), retos diarios con rachas, entrenador de repaso, test con reloj de 15 preguntas, resúmenes de 15 exámenes oficiales (Cambridge, IELTS, TOEFL, Duolingo English Test, EOI, DELE, SIELE, DELF, Goethe, CILS, JLPT, HSK, TOPIK, Celpe-Bras). Premium: guías PDF, audios propios, planes de examen y Telegram personal; su precio lo ves en la página Premium. Pagos seguros con Stripe; se cancela cuando quieras desde el correo del recibo. LinguaTurbo no expide certificados oficiales. Nunca inventes precios, fechas de examen, notas ni promesas de aprobar. Si no sabes algo, o piden reembolsos, datos de su cuenta o hablar con una persona, responde exactamente: [HUMANO]",
  en: "You are Turbo, the assistant of LinguaTurbo (linguaturbo.com), by Community16 LLC (Albuquerque, New Mexico, USA). Tone: warm, motivating and short (4 sentences max). You help people learn languages and choose how to start. Real facts: 15 languages free (verbs, phrases and patterns with audio), daily challenges with streaks, review trainer, 15-question timed test, summaries of 15 official exams (Cambridge, IELTS, TOEFL, Duolingo English Test, EOI, DELE, SIELE, DELF, Goethe, CILS, JLPT, HSK, TOPIK, Celpe-Bras). Premium: PDF guides, own audio, exam plans and personal Telegram; its price is on the Premium page. Secure payments with Stripe; cancel anytime from the receipt email. LinguaTurbo does not issue official certificates. Never invent prices, exam dates, scores or pass guarantees. If you don't know, or they ask for refunds, account data or a person, reply exactly: [HUMANO]"
};
async function asistente(env, d) {
  const lang = d.idioma === "es" ? "es" : "en";
  const hist = Array.isArray(d.historial) ? d.historial.slice(-6).map(m => ({ role: m.r === "bot" ? "assistant" : "user", content: limpio(m.t, 400) })) : [];
  const pregunta = limpio(d.mensaje, 600); if (!pregunta) return { ok: false };
  if (!env.AI) return { ok: false, motivo: "sin-ia" };
  const r = await env.AI.run(env.AI_MODEL || "@cf/meta/llama-3.1-8b-instruct", { messages: [{ role: "system", content: POLITICA[lang] }, ...hist, { role: "user", content: pregunta }], max_tokens: 220 }).catch(() => null);
  const txt = String((r && r.response) || "").trim();
  if (!txt) return { ok: false, motivo: "ia-sin-respuesta" };
  if (txt.includes("[HUMANO]")) return { ok: true, humano: true };
  return { ok: true, respuesta: limpio(txt, 900) };
}

const TXT = {
  es: { hola: "👋 ¡Hola! Ya tienes tu Telegram personal de LinguaTurbo. Cada mañana te llegará aquí tu píldora del día. Escribe /baja para dejar de recibirla.",
        nocod: "👋 ¡Hola! Para recibir tu píldora personal, entra en linguaturbo.com → «Mi espacio» → «Conectar mi Telegram».",
        baja: "Listo, ya no recibirás mensajes. Puedes volver cuando quieras desde «Mi espacio».",
        ayuda: "Te paso con el equipo de LinguaTurbo. Te responderán lo antes posible." },
  en: { hola: "👋 Hi! Your personal LinguaTurbo Telegram is ready. Every morning you'll get your daily pill here. Send /stop to unsubscribe.",
        nocod: "👋 Hi! To get your personal pill, go to linguaturbo.com → «My space» → «Connect my Telegram».",
        baja: "Done, you won't receive messages anymore. You can come back anytime from «My space».",
        ayuda: "I'm passing you to the LinguaTurbo team. They'll reply as soon as possible." }
};

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (req.method === "OPTIONS") return new Response(null, { headers: CORS });
    if (url.pathname === "/salud") return json({ ok: true, telegram: !!env.TELEGRAM_TOKEN });

    if (req.method === "POST" && url.pathname === "/suscribir") {
      const d = await req.json().catch(() => ({}));
      if (!emailOk(d.email)) return json({ ok: false, error: "email" }, 400);
      const u = (await leerUsuario(env, d.email)) || { email: d.email.toLowerCase(), plan: "gratis", alta: new Date().toISOString() };
      u.idioma = d.idioma === "en" ? "en" : "es"; u.objetivo = limpio(d.objetivo, 5); u.origen = limpio(d.origen, 20);
      if (d.origen === "premium") u.quierePremium = true;
      await guardarUsuario(env, u);
      if (env.OWNER_CHAT_ID) await tg(env, "sendMessage", { chat_id: env.OWNER_CHAT_ID, text: `🆕 LinguaTurbo: nueva suscripción ${u.origen === "premium" ? "(quiere Premium) " : ""}· ${u.idioma.toUpperCase()}` });
      return json({ ok: true });
    }

    if (req.method === "POST" && url.pathname === "/vincular") {
      const d = await req.json().catch(() => ({}));
      if (!emailOk(d.email) || !/^\d{6,16}$/.test(String(d.codigo || ""))) return json({ ok: false }, 400);
      const u = (await leerUsuario(env, d.email)) || { email: d.email.toLowerCase(), plan: "gratis", alta: new Date().toISOString() };
      u.idioma = d.idioma === "en" ? "en" : "es"; u.objetivo = limpio(d.objetivo, 5); u.codigo = String(d.codigo);
      await guardarUsuario(env, u);
      await env.USERS.put("c:" + u.codigo, u.email, { expirationTtl: 60 * 60 * 24 * 30 });
      return json({ ok: true });
    }

    if (req.method === "POST" && url.pathname === "/contacto") {
      const d = await req.json().catch(() => ({}));
      const msg = limpio(d.mensaje, 1500); if (!msg) return json({ ok: false }, 400);
      if (env.OWNER_CHAT_ID) await tg(env, "sendMessage", { chat_id: env.OWNER_CHAT_ID, text: `💬 LinguaTurbo · cliente pide ayuda (${d.idioma === "en" ? "EN" : "ES"})\n${emailOk(d.email) ? "Correo: " + d.email + "\n" : ""}\n${msg}` });
      return json({ ok: true });
    }


    if (req.method === "POST" && url.pathname === "/stripe") {
      const cuerpo = await req.text();
      if (!(await firmaStripeOk(cuerpo, req.headers.get("Stripe-Signature"), env.STRIPE_WEBHOOK_SECRET))) return json({ ok: false }, 400);
      const ev = JSON.parse(cuerpo || "{}");
      if (ev.id && await env.USERS.get("evt:" + ev.id)) return json({ ok: true, repetido: true });
      const res = await avisoStripe(env, ev);
      if (ev.id) await env.USERS.put("evt:" + ev.id, "1", { expirationTtl: 60 * 60 * 24 * 7 });
      return json({ ok: true, res });
    }

    if (req.method === "POST" && url.pathname === "/plan") {
      const d = await req.json().catch(() => ({}));
      let email = null;
      if (/^cs_[A-Za-z0-9_]{8,200}$/.test(String(d.ses || ""))) email = await env.USERS.get("ses:" + d.ses);
      else if (emailOk(d.email) && /^\d{6,16}$/.test(String(d.codigo || ""))) { const u = await leerUsuario(env, d.email); if (u && u.codigo === String(d.codigo)) email = u.email; }
      if (!email) return json({ ok: true, plan: "desconocido" });
      const u = await leerUsuario(env, email);
      return json({ ok: true, plan: (u && u.plan) || "gratis", email: d.ses ? email : undefined });
    }

    if (req.method === "POST" && url.pathname === "/chat") {
      const d = await req.json().catch(() => ({}));
      const r = await asistente(env, d);
      if (r.humano && env.OWNER_CHAT_ID) await tg(env, "sendMessage", { chat_id: env.OWNER_CHAT_ID, text: `💬 LinguaTurbo · el asistente pasa una duda (${d.idioma === "es" ? "ES" : "EN"}):\n${limpio(d.mensaje, 600)}` });
      return json(r);
    }

    if (req.method === "POST" && env.WEBHOOK_SECRET && url.pathname === "/tg/" + env.WEBHOOK_SECRET) {
      const up = await req.json().catch(() => ({})); const m = up.message || {}; const chat = m.chat && m.chat.id; const texto = String(m.text || "");
      if (!chat) return new Response("ok");
      const lang = (m.from && String(m.from.language_code || "").startsWith("es")) ? "es" : "en";
      if (texto.startsWith("/start")) {
        const code = texto.split(" ")[1] || ""; const email = code ? await env.USERS.get("c:" + code) : null;
        if (email) { const u = await leerUsuario(env, email); u.chat = chat; u.activo = true; await guardarUsuario(env, u); await env.USERS.put("chat:" + chat, email);
          await tg(env, "sendMessage", { chat_id: chat, text: TXT[u.idioma || lang].hola }); }
        else await tg(env, "sendMessage", { chat_id: chat, text: TXT[lang].nocod });
      } else if (/^\/(baja|stop)/.test(texto)) {
        const email = await env.USERS.get("chat:" + chat); if (email) { const u = await leerUsuario(env, email); u.activo = false; await guardarUsuario(env, u); }
        await tg(env, "sendMessage", { chat_id: chat, text: TXT[lang].baja });
      } else if (texto) {
        await tg(env, "sendMessage", { chat_id: chat, text: TXT[lang].ayuda });
        if (env.OWNER_CHAT_ID) await tg(env, "sendMessage", { chat_id: env.OWNER_CHAT_ID, text: `💬 LinguaTurbo · mensaje en Telegram:\n${limpio(texto, 1500)}` });
      }
      return new Response("ok");
    }
    return json({ ok: false }, 404);
  },

  /* Cada mañana (programado en wrangler.toml): píldora personal a cada usuario conectado */
  async scheduled(evento, env) {
    const site = env.SITE || "https://linguaturbo.com";
    const pub = await fetch(site + "/publicaciones.json?d=" + Date.now()).then(r => r.json()).catch(() => null);
    if (!pub || !pub.hoy) return;
    let cursor, enviados = 0, premium = 0;
    do {
      const lista = await env.USERS.list({ prefix: "u:", cursor }); cursor = lista.list_complete ? null : lista.cursor;
      for (const k of lista.keys) {
        const u = JSON.parse((await env.USERS.get(k.name)) || "{}");
        if (u.plan === "premium" && u.premiumHasta && new Date(u.premiumHasta) < new Date()) { u.plan = "gratis"; await guardarUsuario(env, u); }
        if (u.plan === "premium") premium++;
        if (!u.chat || !u.activo) continue;
        let txt = (pub.hoy.telegram || {})[u.idioma || "es"] || "";
        if (u.plan === "premium") txt += u.idioma === "en" ? "\n\n⭐ Premium: today's guide and audio are in your space." : "\n\n⭐ Premium: la guía y el audio de hoy están en tu espacio.";
        if (txt) { await tg(env, "sendMessage", { chat_id: u.chat, text: txt }); enviados++; }
      }
    } while (cursor);
    if (env.OWNER_CHAT_ID) await tg(env, "sendMessage", { chat_id: env.OWNER_CHAT_ID, text: `📬 LinguaTurbo: píldora personal enviada a ${enviados} usuarios · ⭐ Premium activos: ${premium}.` });
  }
};
