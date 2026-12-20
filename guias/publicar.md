# Publicar una web

Lo que se publica es **solo la carpeta `casas/<slug>/web/`**: tiene todo dentro (index.html, fotogramas e imágenes) y no necesita servidor especial.

## Opción rápida: Netlify Drop (gratis)

1. Entra en **app.netlify.com/drop** (crea una cuenta gratuita para que la web no caduque).
2. Arrastra la carpeta `web` a la página.
3. En un minuto te da una dirección `https://algo-raro.netlify.app`. En *Site configuration → Change site name* puedes poner `villa-albada.netlify.app`.
4. Para actualizarla: en el sitio → *Deploys* → arrastra la carpeta `web` otra vez.

Dominio propio (`villaalbada.com`): cómpralo y en Netlify → *Domain management* sigue los pasos. El certificado https es automático.

## Otras opciones

- **Cloudflare Pages** (gratis, también se arrastra la carpeta).
- **Tu hosting de siempre** (cPanel, FTP): sube el contenido de `web/` a una carpeta, por ejemplo `tudominio.com/villa-albada/`.
- **GitHub Pages**: si algún día usas GitHub.

## Antes de publicar

- Formulario en el modo correcto (no `demo`) y probado.
- En casas reales: permiso del propietario, ubicación aproximada y sin datos personales en fotos.
- Pie con el aviso legal (y «imágenes generadas con IA» si es el caso).
- Míralo en el móvil.

## Ver la web en tu ordenador

```bash
python3 herramientas/ver.py casas/<slug>
```

Se abre en el navegador. Para pararlo, pulsa Ctrl+C en la terminal.
