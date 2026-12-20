# Hacer el vídeo con IA (Gemini + Google Flow)

Es el método de la primera prueba (Villa Albada). Los archivos de esa prueba están en `referencia/villa-albada-ia/`: el plano, la maqueta 3D, los prompts y las imágenes de inicio y fin.

## Idea

1. **Imágenes clave** en Gemini: una por cada «parada» del recorrido (aérea, fachada, salón, terraza...). Todas de la misma casa y con la misma luz.
2. **Vídeos entre imágenes** en Google Flow: cada clip va de una imagen a la siguiente («Fotogramas»: inicio → fin).
3. Encadenar los clips: **el fotograma final de un clip es el inicial del siguiente**. Así el recorrido parece una sola toma.

## Paso a paso en Google Flow (labs.google/flow)

1. *Proyectos* → **Nuevo proyecto**.
2. Cierra el panel del agente (la X) y **desactiva «Activar agente de Flow»** en la barra de abajo.
3. Botón del modelo → **Vídeo** → modo **Fotogramas** (Inicio ⇄ Fin).
4. Ajustes: 16:9 · 720p · 8 s · x2 resultados. Cuesta unos **48 puntos** por tanda de dos.
5. Modelos: **Veo 3.1 – Lite** u **Omni 1.2 Flash** (prueba los dos; el que mejor mantenga la casa).
6. Sube la imagen de inicio y la de fin y pega el prompt (abajo).
7. Descarga el mejor resultado (MP4).

## Prompt base

```
One single continuous shot, smooth forward camera movement, no cuts, no crossfade, no transitions.
Starts exactly on the first frame and ends exactly on the last frame.
[DESCRIBE EL MOVIMIENTO: p. ej. the drone slowly descends and glides towards the entrance, keeping the house centred]
The building is rigid and real: walls, windows, doors, pool keep exactly the same shape and position; nothing morphs or appears.
Same light during the whole shot. Gentle ease-in and ease-out, gimbal-stabilised, no shaking, no zoom jumps.
```

El prompt completo que se usó está en `referencia/villa-albada-ia/3_prompts/prompt_video_veo.md`.

## Consejos

- Que las dos imágenes se parezcan lo bastante para que el paso sea creíble. Si saltan de la cara norte a la sur, Veo hará un fundido o una transformación rara.
- Si sale un **fundido** (se ve una imagen encima de otra), la web lo mostrará tal cual. Repite el clip o pon una imagen intermedia y haz dos clips.
- Revisa que la casa no «se derrita»: ventanas que aparecen, piscina que cambia de sitio...
- Varios clips: pásalos todos a Claude (`--video`, `--video2`...). Cada uno será un tramo.

## Aviso

Pon en el pie de la web que las imágenes y el vídeo están generados con IA.
