# Worker privado de LinguaTurbo (Cloudflare, gratis)

Qué hace:
- Guarda a los suscriptores (correo, plan, idioma y su chat de Telegram) en **Cloudflare KV**, que es privado. Nada de eso va al repositorio público.
- **Telegram personal:** cada usuario pulsa «Conectar mi Telegram» en «Mi espacio», abre el bot con su código y desde ese momento recibe su píldora en privado cada mañana.
- **Atención al cliente:** cuando alguien pide «hablar con una persona» en el chat de la web, el mensaje llega a tu Telegram.
- Te avisa por Telegram de cada nueva suscripción.

Para encenderlo (lo hace Claude con tu permiso, ver `noche/autorizaciones.md` en YARVIS):
1. Crear el bot con @BotFather (nombre «LinguaTurbo», usuario @LinguaTurboBot o parecido).
2. En Cloudflare: crear el KV «linguaturbo-users» y el Worker «linguaturbo-api» con este código y `wrangler.toml`.
3. Secretos del Worker: `TELEGRAM_TOKEN`, `OWNER_CHAT_ID`, `WEBHOOK_SECRET`.
4. Conectar el bot al Worker: `https://api.telegram.org/bot<TOKEN>/setWebhook?url=https://linguaturbo-api.<tu-subdominio>.workers.dev/tg/<WEBHOOK_SECRET>`
5. En `turbo.js` poner `api` (dirección del Worker) y `telegramBot` (usuario del bot). La web activa sola el botón de Telegram y el formulario de suscripción.

Prueba sin riesgo: `node cloudflare/prueba_worker.mjs` (simula Telegram y KV; no envía nada real).
