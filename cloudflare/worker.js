/* LinguaTurbo · Worker privado de Cloudflare (gratis)
   - Guarda suscriptores (correo, plan, idioma, chat de Telegram) en Cloudflare KV: NUNCA en el repositorio público.
   - Telegram personal: cada usuario abre t.me/<bot>?start=<código> desde «Mi espacio» y recibe sus avisos en privado.
   - Chat de atención: lo que el asistente no resuelve llega al Telegram del dueño.
   - Cada mañana manda a cada usuario su píldora del día (y extras si es Premium).

   Variables (Cloudflare → Worker → Settings):
     KV namespace ligado como  USERS
     Secretos: TELEGRAM_TOKEN (bot de LinguaTurbo), OWNER_CHAT_ID (Telegram del dueño), WEBHOOK_SECRET (texto al azar)
     Texto:    SITE = https://linguaturbo.com
   Rutas: POST /suscribir · POST /vincular · POST /contacto · POST /tg/<WEBHOOK_SECRET> (Telegram) · GET /salud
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
    let cursor, enviados = 0;
    do {
      const lista = await env.USERS.list({ prefix: "u:", cursor }); cursor = lista.list_complete ? null : lista.cursor;
      for (const k of lista.keys) {
        const u = JSON.parse((await env.USERS.get(k.name)) || "{}");
        if (!u.chat || !u.activo) continue;
        let txt = (pub.hoy.telegram || {})[u.idioma || "es"] || "";
        if (u.plan === "premium") txt += u.idioma === "en" ? "\n\n⭐ Premium: today's guide and audio are in your space." : "\n\n⭐ Premium: la guía y el audio de hoy están en tu espacio.";
        if (txt) { await tg(env, "sendMessage", { chat_id: u.chat, text: txt }); enviados++; }
      }
    } while (cursor);
    if (env.OWNER_CHAT_ID) await tg(env, "sendMessage", { chat_id: env.OWNER_CHAT_ID, text: `📬 LinguaTurbo: píldora personal enviada a ${enviados} usuarios.` });
  }
};
