// Prueba en seco del worker: KV y Telegram simulados, no se envía nada real.
import w from "./worker.js";
const kv = new Map();
const USERS = { get: async k => kv.get(k) ?? null, put: async (k, v) => { kv.set(k, v); },
  list: async ({ prefix }) => ({ keys: [...kv.keys()].filter(k => k.startsWith(prefix)).map(name => ({ name })), list_complete: true }) };
const enviados = [];
globalThis.fetch = async (url, op) => {
  if (String(url).includes("api.telegram.org")) { enviados.push(JSON.parse(op.body)); return new Response(JSON.stringify({ ok: true })); }
  if (String(url).includes("publicaciones.json")) return new Response(JSON.stringify({ hoy: { telegram: { es: "Píldora ES", en: "Pill EN" } } }));
  throw new Error("red no permitida en la prueba: " + url);
};
const env = { USERS, TELEGRAM_TOKEN: "x", OWNER_CHAT_ID: "999", WEBHOOK_SECRET: "s3cr3t", SITE: "https://linguaturbo.com" };
const post = (p, b) => w.fetch(new Request("https://w.dev" + p, { method: "POST", body: JSON.stringify(b) }), env);
const ok = (c, m) => { if (!c) { console.error("FALLO:", m); process.exit(1); } console.log("OK ·", m); };
ok((await post("/suscribir", { email: "malo" })).status === 400, "rechaza correo no válido");
ok((await post("/suscribir", { email: "ana@example.com", idioma: "en", origen: "premium" })).status === 200, "suscripción guardada");
ok(JSON.parse(kv.get("u:ana@example.com")).quierePremium === true, "marca interés en Premium");
ok(enviados.some(e => e.chat_id === "999"), "avisa al dueño de la nueva suscripción");
ok((await post("/vincular", { email: "ana@example.com", codigo: "123456789", idioma: "en" })).status === 200, "código personal guardado");
ok((await post("/tg/s3cr3t", { message: { chat: { id: 42 }, text: "/start 123456789", from: { language_code: "en" } } })).status === 200, "webhook de Telegram");
ok(JSON.parse(kv.get("u:ana@example.com")).chat === 42, "chat personal vinculado al usuario");
ok((await post("/tg/otro", { message: { chat: { id: 1 }, text: "/start 1" } })).status === 404, "webhook rechaza secreto falso");
enviados.length = 0; await w.scheduled({}, env);
ok(enviados.some(e => e.chat_id === 42 && e.text.startsWith("Pill EN")), "píldora diaria personal en su idioma");
ok((await post("/contacto", { mensaje: "Necesito ayuda", email: "ana@example.com" })).status === 200 && enviados.some(e => /cliente pide ayuda/.test(e.text)), "chat de atención llega al dueño");
await post("/tg/s3cr3t", { message: { chat: { id: 42 }, text: "/stop", from: { language_code: "en" } } });
ok(JSON.parse(kv.get("u:ana@example.com")).activo === false, "baja desde Telegram");

// ---- Motor 8: avisos de pago de Stripe (firmados) ----
env.STRIPE_WEBHOOK_SECRET = "whsec_prueba";
const firmar = async (cuerpo, secreto = "whsec_prueba", t = Math.floor(Date.now() / 1000)) => {
  const k = await crypto.subtle.importKey("raw", new TextEncoder().encode(secreto), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const f = [...new Uint8Array(await crypto.subtle.sign("HMAC", k, new TextEncoder().encode(t + "." + cuerpo)))].map(x => x.toString(16).padStart(2, "0")).join("");
  return `t=${t},v1=${f}`;
};
const stripe = async (ev, firma) => { const c = JSON.stringify(ev); return w.fetch(new Request("https://w.dev/stripe", { method: "POST", body: c, headers: { "Stripe-Signature": firma ?? await firmar(c) } }), env); };
const pago = { id: "evt_1", type: "checkout.session.completed", data: { object: { id: "cs_test_abc12345", mode: "subscription", customer: "cus_1", payment_status: "paid", amount_total: 1299, currency: "usd", customer_details: { email: "Ana@Example.com" } } } };
ok((await stripe(pago, "t=1,v1=falsa")).status === 400, "Stripe: rechaza firma falsa");
ok((await stripe(pago, await firmar(JSON.stringify(pago), "otro"))).status === 400, "Stripe: rechaza secreto equivocado");
ok((await stripe(pago, await firmar(JSON.stringify(pago), "whsec_prueba", Math.floor(Date.now() / 1000) - 900))).status === 400, "Stripe: rechaza aviso caducado (repetición)");
enviados.length = 0;
ok((await stripe(pago)).status === 200 && JSON.parse(kv.get("u:ana@example.com")).plan === "premium", "Stripe: el pago activa Premium al momento");
ok(enviados.some(e => e.chat_id === "999" && /nueva venta Premium.*12\.99 USD/.test(e.text)), "Stripe: avisa al dueño de la venta con importe");
ok(enviados.some(e => e.chat_id === 42) === false, "Stripe: no escribe a quien se dio de baja en Telegram");
enviados.length = 0; await stripe(pago);
ok(enviados.length === 0, "Stripe: un aviso repetido no se cuenta dos veces");
const plan = async b => (await (await post("/plan", b)).json()).plan;
ok(await plan({ ses: "cs_test_abc12345" }) === "premium", "web: comprueba el pago con la sesión de Stripe");
ok(await plan({ ses: "cs_test_otro99999" }) === "desconocido", "web: una sesión ajena no da información");
ok(await plan({ email: "ana@example.com", codigo: "123456789" }) === "premium", "web: comprueba el plan con su código personal");
ok(await plan({ email: "ana@example.com", codigo: "000000000" }) === "desconocido", "web: sin su código no se ve el plan de nadie");
await stripe({ id: "evt_2", type: "customer.subscription.updated", data: { object: { customer: "cus_1", status: "past_due" } } });
ok(JSON.parse(kv.get("u:ana@example.com")).plan === "gratis", "Stripe: cobro pendiente quita Premium");
await stripe({ id: "evt_3", type: "customer.subscription.updated", data: { object: { customer: "cus_1", status: "active" } } });
ok(JSON.parse(kv.get("u:ana@example.com")).plan === "premium", "Stripe: al pagar vuelve Premium");
enviados.length = 0; await stripe({ id: "evt_4", type: "customer.subscription.deleted", data: { object: { customer: "cus_1" } } });
ok(JSON.parse(kv.get("u:ana@example.com")).plan === "gratis" && enviados.some(e => /ha terminado/.test(e.text)), "Stripe: la baja quita Premium y avisa");
const unico = { id: "evt_5", type: "checkout.session.completed", data: { object: { id: "cs_test_unico0001", mode: "payment", payment_status: "paid", amount_total: 12900, currency: "usd", customer_details: { email: "leo@example.com" } } } };
await stripe(unico); const leo = JSON.parse(kv.get("u:leo@example.com"));
ok(leo.plan === "premium" && new Date(leo.premiumHasta) > new Date(Date.now() + 180 * 864e5), "Exam Pro: pago único da 6 meses");
leo.premiumHasta = new Date(Date.now() - 1000).toISOString(); kv.set("u:leo@example.com", JSON.stringify(leo));
await w.scheduled({}, env);
ok(JSON.parse(kv.get("u:leo@example.com")).plan === "gratis", "Exam Pro: al acabar los 6 meses vuelve a gratis");
// ---- Asistente con IA ----
let respuestaIA = "¡Empieza por el test con reloj!";
env.AI = { run: async (_m, o) => { if (!o.messages[0].content.includes("Turbo")) throw new Error("sin política"); return { response: respuestaIA }; } };
ok((await (await post("/chat", { mensaje: "¿Por dónde empiezo?", idioma: "es" })).json()).respuesta === respuestaIA, "asistente: responde con la IA y la política de la marca");
respuestaIA = "[HUMANO]"; enviados.length = 0;
const h = await (await post("/chat", { mensaje: "Quiero un reembolso", idioma: "es" })).json();
ok(h.humano === true && enviados.some(e => e.chat_id === "999"), "asistente: lo que no sabe pasa al dueño");
delete env.AI;
ok((await (await post("/chat", { mensaje: "hola" })).json()).ok === false, "asistente: sin IA la web usa sus respuestas fijas");
console.log("Todas las pruebas del worker OK");
