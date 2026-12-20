# Webs de casas con vídeo al hacer scroll

Este proyecto sirve para hacer, en poco tiempo, webs de venta de una casa (real o hecha con IA) en las que un vídeo avanza al hacer scroll. La lógica es siempre la misma. **El aspecto de cada web debe ser distinto y no parecer hecho con IA.**

El usuario habla en español, no es programador y trabaja en macOS. Explícale las cosas sin jerga y dile siempre qué tiene que hacer él.

## Estructura

```
motor/        base.css + motor.js — lógica común. Solo se toca para arreglar fallos o añadir funciones para TODAS las casas.
estilos/      estilos de partida (piedra, lino, hormigon) + usados.md (registro de lo ya usado)
herramientas/ nueva_casa.py · preparar_video.py · construir.py · ver.py
plantilla/    casa.json de partida
casas/<slug>/ casa.json + estilo.css + media/   →   web/ (generada: lo que se publica)
guias/        guías para el usuario (grabar casa real, vídeo con IA, formulario, publicar)
referencia/   la primera prueba (Villa Albada con IA): plano, maqueta 3D, prompts usados
```

`casas/villa-albada` es el ejemplo completo y funcionando: míralo antes de montar una casa nueva.

## Cuando el usuario diga «nueva casa»

### 1. Preguntar primero (con AskUserQuestion, de una vez)

- ¿Casa **real** o **IA**? Nombre y localidad.
- ¿Qué material tiene ya? Vídeo(s) (ruta), fotos, planos, datos (m², dormitorios, baños, parcela, precio).
- ¿Quiere mapa? ¿Ubicación **aproximada** (por defecto, `exacto: false`) o exacta?
- Formulario: `demo`, Formspree (necesita su URL) o webhook / n8n (necesita su URL). Ver `guias/formulario.md`.
- Idiomas (por defecto solo `es`).
- Algún gusto de diseño o una web que le guste como referencia (opcional).

Si no tiene vídeo: para casa real → `guias/grabar_casa_real.md`; para IA → `guias/video_con_ia.md`. No continúes hasta que haya vídeo.

### 2. Crear la carpeta y estudiar el vídeo

```bash
python3 herramientas/nueva_casa.py <slug> --video "<ruta del vídeo>" [--video2 "<otro>"]
python3 herramientas/preparar_video.py --hoja casas/<slug>/media/video.mp4
```

Abre la hoja de contacto (`media/video_hoja.jpg`) con Read y **mírala**: decide los tramos (qué segundos son aéreo, fachada, interior...) y dónde poner cada texto. La herramienta avisa de los cortes bruscos: un corte = tramo nuevo. Copia a `media/` las fotos y planos. Si faltan imágenes para detalle o galería, sácalas del vídeo con ffmpeg (`-ss <s> -frames:v 1 -q:v 2`) y recórtalas.

### 3. Rellenar `casa.json`

- `tramos`: `{"id": {"video": "media/video.mp4", "inicio": s, "fin": s}}`. Lo ideal es un tramo por plano de cámara, de 3 a 8 s.
- Escribe textos **concretos** de esta casa: medidas, materiales, orientación, lo que se ve en ese momento del vídeo. Cada texto `video` aparece entre `desde` y `hasta` (de 0 a 1 dentro de su tramo), así que haz que coincida con lo que se ve.
- **Casa real:** solo datos que dé el usuario. Si falta algo, pregunta o quita la sección. Nunca inventes m², precios ni calidades.
- **Casa IA:** puedes inventar, pero que sea coherente con las imágenes. Pon en `pie.texto` que es ficticia o que las imágenes son recreaciones.

```bash
python3 herramientas/preparar_video.py casas/<slug>
```

### 4. Diseño propio (lo más importante)

Cada casa lleva su **propio `casas/<slug>/estilo.css`**, que tiene prioridad sobre `diseno.estilo`. Los de `estilos/` son puntos de partida y ejemplos de cómo se hace, no plantillas para repetir.

1. Lee `estilos/usados.md`. **No repitas** ni la pareja de tipografías, ni el color de acento, ni la combinación de `portada` + `textos` de las últimas casas.
2. Saca la identidad **de la propia casa**: colores de sus materiales (piedra, madera, mar, tierra, pizarra...), época y carácter (rústica, moderna, señorial, de playa, urbana). Toma colores del vídeo (fotogramas) en lugar de elegirlos de memoria.
3. Cambia, como mínimo:
   - las variables de `:root` (ver la lista en `motor/base.css`): colores, `--display`, `--texto`, pesos, tracking, tamaños, `--radio`, `--sombra`, `--velo`, `--zoom-video`, `--mapa-filtro`;
   - `diseno.portada` (`centro` | `izq` | `abajo`) y `diseno.textos` (`lados` | `abajo` | `tarjeta`);
   - el **orden y la selección de secciones**: no todas las casas llevan todas, ni en el mismo orden. Por ejemplo, galería antes de los planos, dos pausas, mapa al final, sin cifras...;
   - algún detalle propio en CSS: tratamiento de la marca, números de las cifras, filetes, cursivas, mayúsculas...
   Para clases extra en `<body>` usa `diseno.clases`.
4. **Evita lo que delata a la IA:** degradados morados o azules, glassmorphism, emojis, iconos genéricos, todo centrado, Inter/Poppins/Montserrat por defecto, sombras grandes y difusas, bordes muy redondeados en todo, textos de relleno («descubre», «experiencia única», «oasis de paz», «lujo sin igual», «sumérgete»), tres columnas de «ventajas» con icono. Tipografías con carácter (Google Fonts) y una sola idea fuerte de diseño.
5. Si el usuario ha instalado una skill de diseño, úsala en este paso.
6. Al terminar, añade una línea a `estilos/usados.md`.

### 5. Construir, revisar y entregar

```bash
python3 herramientas/construir.py casas/<slug>
python3 herramientas/ver.py casas/<slug> --sin-abrir      # en segundo plano; sirve en http://localhost:8800
```

Revísala tú en el navegador integrado (`navigate` a http://localhost:8800):
- portada;
- scroll por cada tramo, con los textos coincidiendo con lo que se ve;
- cifras, planos (clic → visor), galería, mapa, formulario;
- **móvil** (`resize_window` preset mobile): sin scroll horizontal (`document.documentElement.scrollWidth` igual al ancho) y el menú sin partirse.

Haz capturas a mitad de un tramo con un scroll por JS y espera 1,5 s. Al acabar, para el servidor (solo el tuyo) y vuelve a la vista `desktop`.

Corrige los avisos de `construir.py` (archivos que faltan, textos sin traducir). Entrega: qué se ha hecho, el tamaño de la web y cómo publicarla (`guias/publicar.md`).

## Referencia de `casa.json`

Cualquier texto puede ser una cadena o `{"es": "...", "en": "..."}`. Se admite `<br>` en los títulos.

| clave | qué es |
|---|---|
| `slug`, `idioma`, `idiomas` | id de la carpeta; idioma por defecto; lista (con más de 1 aparece el selector) |
| `meta` | `titulo`, `descripcion`, `imagen` (og; por defecto, el primer fotograma) |
| `marca` | `nombre`, `subtitulo`, `boton` (false = sin botón), `logo` (ruta en media/) |
| `diseno` | `estilo` (archivo de estilos/, si no hay estilo.css), `portada`, `textos`, `clases` |
| `formulario` | `{"tipo": "demo"}` · `{"tipo": "formspree", "url": "https://formspree.io/f/xxx"}` · `{"tipo": "webhook", "url": "https://.../webhook/xxx"}` |
| `tramos` | `{id: {video, inicio, fin}}` |
| `pie.texto` | línea legal del pie |

Secciones (`secciones`: lista, en el orden en que aparecen):

- `video`: `tramo`, `alto` (vh de scroll; unos 60 vh por segundo de vídeo; de 350 a 600), `portada` opcional {`ante`, `titulo`, `texto`, `pista`, `hasta`}, `textos` [{`desde`, `hasta`, `lado` izq|der, `ante`, `titulo`, `texto`}]. La primera sección de vídeo es la que carga primero.
- `cifras`: `items` [{`valor`, `unidad`, `etiqueta`}]. De 3 a 5 queda bien.
- `pausa`: `ante`, `titulo`, `texto`, `flecha` (true por defecto). Separa dos tramos de vídeo.
- `planos`: `ante`, `titulo`, `texto`, `plantas` [{`imagen`, `titulo`, `meta`, `estancias` [[nombre, m²]]}].
- `detalle`: `lado` izq|der, `imagen`, `ante`, `titulo`, `texto`, `datos` [[clave, valor]].
- `galeria`: `ante`, `titulo`, `imagenes` [{`src`, `pie`, `ajuste`: "contener" para planos}].
- `mapa`: `ante`, `titulo`, `texto`, `centro` [lat, lon], `zoom`, `exacto` (false = círculo de `radio` m, sin chincheta), `encuadre_km` (20), `puntos` [{`nombre`, `lat`, `lon`, `distancia` opcional}]. Las distancias se calculan en línea recta.
- `contacto`: `imagen`, `ante`, `titulo`, `precio`, `nota`, `boton`, `legal`, `campos` {`nombre`, `telefono`, `email`, `mensaje`}, `ok`, `error`.

## Límites y reglas

- **Peso:** `preparar_video.py` limita a 170 fotogramas por tramo y genera dos juegos, `d_` (escritorio) y `m_` (móvil, 960 px). Cada visitante descarga solo uno. Si `web/` pasa de 40 MB, acorta tramos o baja `MAX_FOTOGRAMAS`.
- **Mapa:** necesita internet (Leaflet + OpenStreetMap). En casas reales, ubicación aproximada salvo que el usuario diga lo contrario.
- **Webhook:** se envía en modo `no-cors`, así que la web no puede saber si llegó. Pruébalo con el usuario.
- **Casas reales:** permiso del propietario para publicar. No muestres matrículas, caras ni fotos familiares. Si se amuebla o retoca con IA, dilo en el pie («imágenes con amueblado virtual»).
- **Dron (casa real):** ver `guias/grabar_casa_real.md` (normas AESA y zonas ENAIRE). Que vuele un operador registrado.
- **No uses las herramientas de Lupa AI** (gastan créditos). En Google Flow o Gemini **no generes ni subas nada por el usuario**: gasta sus puntos. Dale los prompts y que lo haga él.
- Python 3.9 (sin `match` ni `X | Y` en tipos). ffmpeg en /opt/homebrew/bin.
- Si cambias `motor/` o `herramientas/`, reconstruye `casas/villa-albada` y compruébala.
