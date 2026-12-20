# Webs de casas con vídeo al hacer scroll

Tu fábrica de webs inmobiliarias: un vídeo de la casa que avanza al hacer scroll, con textos, cifras, planos, galería, mapa y formulario. **Cada web con su propio diseño.**

## Cómo se usa

1. Abre esta carpeta (`proyecto`) en Claude Code.
2. Escribe **«nueva casa»**.
3. Claude te hará unas preguntas (real o IA, material, formulario, idiomas...) y hará el resto: preparar el vídeo, escribir los textos, diseñar un estilo nuevo, construir la web y revisarla.
4. La web queda en `casas/<nombre>/web/`. Esa carpeta es la que se publica (ver `guias/publicar.md`).

Para cambiar algo luego, pídeselo a Claude: «en villa-albada cambia el precio a 1.150.000 €», «pon la web también en inglés», «quiero el formulario con Formspree».

## Qué necesitas para cada casa

- **Vídeo**: de una casa real (`guias/grabar_casa_real.md`) o hecho con IA (`guias/video_con_ia.md`).
- **Datos**: m², dormitorios, baños, parcela, precio, materiales, qué hay cerca.
- **Opcional**: planos, fotos y logo.

## Carpetas

| carpeta | qué hay |
|---|---|
| `casas/` | una carpeta por casa; `villa-albada` es el ejemplo |
| `guias/` | cómo grabar, cómo hacer vídeo con IA, formularios y publicar |
| `estilos/` | estilos de partida y la lista de los ya usados (para no repetir) |
| `referencia/` | la primera prueba con IA: plano, maqueta 3D, prompts |
| `motor/`, `herramientas/`, `plantilla/` | las piezas internas (no hace falta tocarlas) |

## Ver una web en tu ordenador

```bash
python3 herramientas/ver.py casas/villa-albada
```

## Límites

- El mapa necesita internet.
- Cada web pesa entre 20 y 35 MB (son fotogramas). Cada visitante descarga solo la versión de su pantalla.
- Con el formulario en modo webhook, la web no puede comprobar que el mensaje llegó: pruébalo una vez.
