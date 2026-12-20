# Villa Albada · Paso 5 · Vídeo con fotograma inicial y final (Veo / Google Flow)

## Dónde hacerlo

- **Google Flow** (labs.google/flow), incluido en tu suscripción de Google AI. Es el sitio de Google que
  permite **primer Y último fotograma** a la vez (modo *Frames to Video* / *Fotogramas a vídeo*).
- La app de Gemini normal solo admite una imagen de partida: sirve para animar la foto inicial, pero
  no garantiza terminar en la foto final.

## Configuración

| Campo | Valor |
|---|---|
| Modo | Frames to Video (Fotogramas a vídeo) |
| First frame / Primer fotograma | `foto_inicio.png` (la aérea) |
| Last frame / Último fotograma | `foto_final.png` (la fachada) |
| Modelo | Veo 3.1 – Quality (mejor resultado) · Veo 3.1 – Fast para pruebas baratas |
| Formato | 16:9 horizontal |
| Duración | 8 s (máximo de Veo por clip; el recorrido 3D de 10 s se comprime a 8 s) |
| Resultados por prompt | 2 (para elegir el mejor) |
| Prompt | el de abajo |
| Resolución | 720p al generar; después «Upscale» a 1080p en el que te guste |

## Movimiento (guía del recorrido 3D)

- 0–2 s: aérea alta (~40 m), arranque muy suave; empieza a orbitar hacia la derecha y a bajar.
- 2–5 s: arco amplio pasando por delante de la piscina y la pérgola, luego sobre el ala de piedra; baja a ~15 m.
- 5–7 s: rodea hasta el lado de la entrada (el camino de tierra del fondo), se alinea con la puerta y baja casi al suelo.
- 7–8 s: llega a 1,65 m de altura frente a la cancela y frena suavemente hasta pararse en la foto final.

Giro total ≈ 230° en sentido antihorario visto desde arriba (la cámara se desplaza hacia su derecha), con la casa siempre centrada.

## Prompt (pegar tal cual)

```
One single continuous cinematic drone shot, no cuts, no transitions, no fades. The video starts exactly on the first frame (a high aerial view of a white contemporary Mediterranean villa with a pool, cypresses and olive groves on a hillside near Altea, Spain, at golden hour) and ends exactly on the last frame (an eye-level frontal view of the villa's white entrance facade with the wooden front door, seen through the open gateway in the limestone boundary wall).

CAMERA MOVE: a smooth, slow-starting and slow-ending descending orbit. From about 40 m altitude the drone glides to the right, orbiting counter-clockwise around the villa and keeping the house centred in frame the whole time. It sweeps in a wide arc past the pool and the timber pergola, continues around over the single-storey limestone wing, then swings round to the entrance side, lining up with the front door while descending steadily. In the last two seconds it lowers gently to human eye height (1.65 m) on the lane outside the gate and eases to a complete stop, perfectly centred on the front door, matching the last frame. Constant gentle motion with ease-in and ease-out, like a professional gimbal-stabilised drone; no shaking, no zoom jumps, no sudden turns, no speed ramps.

CONSISTENCY: the architecture is a rigid, real building: the white rendered cube, every window, the wooden door, the stone wing, the pool, the pergola, the boundary wall and the gate pillars keep exactly the same shape, size and position throughout; nothing morphs, melts, duplicates or appears. Parallax is physically correct: foreground cypresses and olive trees pass in front of the house as the camera moves around it. Same summer golden-hour light during the whole shot, sun low from the west, long soft shadows, warm rim light on the trees; light olive leaves and lavender sway slightly in a light breeze; the pool water shimmers.

STYLE: photorealistic high-end architectural real-estate film, 35 mm lens look, natural colour grade, sharp detail, 24 fps cinematic motion blur.

AUDIO: natural ambience only: cicadas, distant birds, a soft Mediterranean breeze through the trees. No music, no voices, no narration, no text on screen.
```

## Si sale mal

- **Hace un corte o un fundido en vez de girar:** genera de nuevo añadiendo al principio
  `Continuous one-take camera movement, absolutely no cut.`
- **La casa se deforma:** usa Quality en vez de Fast y quita del prompt lo de la brisa.
- **El giro es demasiado brusco** (230° en 8 s es mucho para la IA): divide en dos clips.
  1. Clip A: foto inicial → `villa_albada_intermedio_t06.png` (lado este, ~29 m de altura, ya capturada) pasada antes por Gemini con el prompt 1 del paso 4, añadiendo al final «Same light and materials as the previous images.».
  2. Clip B: esa imagen → foto final.
  Luego únelos en Flow (Scenebuilder) o en cualquier editor.

## Alternativa Kling (si algún día la usas)

Kling 2.1 / 2.5 · Image to Video · *Start frame* y *End frame* · 10 s (encaja con los 10 s del 3D) ·
16:9 · mismo prompt (Kling no genera audio en este modo) · *Camera movement*: vacío, el movimiento va en el prompt.

---

## Versión para la APP de Gemini (sin Flow)

En la app solo se puede fijar **la imagen de partida**; el final se describe con texto y no quedará
idéntico a `foto_final.png`.

1. Abre Gemini → toca **Vídeo** (Crear vídeos con Veo).
2. Pulsa **+** y sube `foto_inicio.png`.
3. Pega este prompt:

```
Animate this exact image as the first frame of one single continuous cinematic drone shot, no cuts, no fades, 8 seconds. The drone starts high above this white contemporary Mediterranean villa at golden hour and performs a smooth, slow-starting, slow-ending descending orbit: it glides to the right, orbiting counter-clockwise around the house and keeping it centred, sweeping past the pool and the timber pergola, then over the single-storey limestone wing, then swings round to the entrance side and descends to human eye height on the lane outside the gate. The shot ends perfectly still, frontal and centred on the white two-storey entrance facade: a tall wooden front door in the centre, seen through an open gateway between two white rendered pillars in a 1.2 m limestone boundary wall, a gravel path leading to the door, lavender at the foot of the facade, olive trees at the left and right edges, cypresses behind. The architecture is rigid and never morphs; same golden-hour light all the time; correct parallax of the trees. Photorealistic architectural real-estate film, 35 mm lens look. Audio: cicadas, distant birds, soft breeze. No music, no voices, no text.
```

Truco para que el FINAL sí sea exacto: sube `foto_final.png` y pide el movimiento al revés
(«the camera rises from eye level and flies backwards up and around the villa to a high aerial view»);
luego invierte el clip en cualquier editor (CapCut, iMovie, Fotos de Windows). Así el vídeo termina
exactamente en tu foto final, aunque el inicio no será idéntico a la aérea.
