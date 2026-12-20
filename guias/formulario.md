# Formulario de contacto

En cada casa eliges en `casa.json` → `formulario`:

| tipo | qué hace | cuándo |
|---|---|---|
| `demo` | no envía nada; muestra «es una demo» | pruebas y presentaciones |
| `formspree` | te llega un email con cada solicitud | lo más fácil para una web real |
| `webhook` | manda los datos a una URL (n8n, Make, Zapier...) | si quieres guardarlos en un CRM, una hoja de cálculo o WhatsApp |

Campos que se envían: `nombre`, `telefono`, `email`, `mensaje`, `casa` (el slug), `pagina` (la dirección) e `idioma`. Hay además una trampa invisible para bots: si un robot la rellena, no se envía nada.

## Formspree (gratis hasta 50 mensajes al mes)

1. Crea una cuenta en formspree.io.
2. *New form*: ponle el nombre de la casa y el email donde quieres recibirlo.
3. Copia la URL del formulario (`https://formspree.io/f/abcdwxyz`).
4. Dile a Claude: «formulario formspree, URL ...». Quedará así:
   ```json
   "formulario": { "tipo": "formspree", "url": "https://formspree.io/f/abcdwxyz" }
   ```
5. Publica la web y haz un envío de prueba. La primera vez, Formspree te pide confirmar por email.

## Webhook con n8n

1. En n8n crea un workflow con un nodo **Webhook**: método POST y *Respond: Immediately*.
2. Copia la **Production URL** y activa el workflow.
3. Detrás pon lo que quieras: Google Sheets, un email, Telegram, tu CRM...
4. En `casa.json`:
   ```json
   "formulario": { "tipo": "webhook", "url": "https://tu-n8n.com/webhook/xxxx" }
   ```

Los datos llegan como formulario normal (`application/x-www-form-urlencoded`), en `body.nombre`, `body.telefono`...

**Ojo:** para no tener que configurar CORS, la web envía «a ciegas». Siempre muestra «gracias», aunque n8n esté caído. Haz una prueba real y mira la ejecución en n8n.
