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
console.log("Todas las pruebas del worker OK");
