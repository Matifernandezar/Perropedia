# Fábrica de Perropedia: qué hay y cómo producir

## 1. Estado de la fábrica

Este repositorio ya es la fábrica de Perropedia: motor de Remotion, kit, scripts, render en la nube y base de Blender, sin escenas ni sonidos de gatos. El inventario está en el `CLAUDE.md`, sección 5.

**Falta, y bloquea el primer video:**

| Qué | Dónde | Mientras tanto |
|---|---|---|
| Confirmar los arrobas de Instagram y YouTube | `config/canal.json`: `usuario`, `redes`, `usuarioConfirmado` | `entregar.mjs` se niega a marcar la entrega |
| Confirmar la voz | `config/canal.json`: `voz.elegida` | `narrar-api.mjs` no genera |
| Construir `PerroEstudio3D` | `herramientas/3d/caninos.py` | Se puede escribir y validar el prompt, no rodar |
| Generar los sonidos de perro (gasta créditos: pedí OK) | `scripts/datos/sfx-elevenlabs.json` | `ladrido` es lejano y con eco: sirve solo fuera de cuadro |

Del kit, no uses `luminoso`, `wireframe`, `energia` ni `cerebro`: son la estética luminosa del canal hermano. Siguen en el repositorio porque otras piezas los importan. Varias piezas traen colores de Gatopedia por defecto: pasales siempre `color`.

**Comprobar que todo anda:** `npx tsc --noEmit -p .` y `node scripts/prueba-render.mjs`. El entorno de la nube necesita el secreto de red de ElevenLabs (`guia-produccion/nube.md`).

## 2. Producir un episodio

Requisito: prompt aprobado y `config/canal.json → nombre` = `Perropedia`.

1. **Carpeta:** `node scripts/nuevo-video.mjs <tema>`. Guardá el prompt en `prompt.md` y completá `guion.md` (con `[F1]`), `fuentes.md` y `youtube.md` (título de hasta 100 caracteres, descripción con fuentes y aviso).
2. **`video.json`:** una escena por cada escena del prompt: `{ "id", "tipo": "animada", "componente", "narracion" }`, con la frase exacta en `narracion`. Opciones: `"acabado": true`, `"subtitulosBanda": true`, `"marcaDeAgua": true`, `"colorSubtitulo": "#F5A524"`.
3. **3D:** tomas en `herramientas/3d/tomas_<tema>.py`. Prueba de un cuadro por toma, corrección, y recién ahí el final en segundo plano. Clips a `recursos/3d/`, escenas a `producciones/<id>/blender/*.blend` con `rodaje.py … --blend`.
4. **Remotion:** escenas en `src/especiales/<tema>/`, con `Montaje3D` para los clips, `useMomento("palabra")` para enganchar rótulos, `Sfx` para efectos y `PlacaFinal` (kit `redes`) para el cierre. Registralas en `src/especiales/index.tsx`.
5. **Borrador mudo:** `node scripts/voz-estimada.mjs <id>` → `node scripts/sincronizar.mjs <id>` → `bash scripts/borrador-mudo.sh <id>`. Mandalo al usuario aclarando que no tiene voz.
6. **Voz, solo con OK:** borrá los marcadores (`narracion.mp3`, `palabras.json`, `sincronia.json`, `narracion.meta.json`) y corré `NODE_USE_ENV_PROXY=1 node scripts/narrar-api.mjs <id>`. Si falla, entendé el error antes de repetir. Nunca leas ni muestres la clave.
7. **Sincronía con el audio real:** `sincronizar` → pausa final en `pausas` (`enSeg` apenas mayor que el fin de la última palabra) para que la placa dure 4 a 6 s → `node scripts/ajustar-pausas.mjs <id>` → `bash scripts/control-mezcla.sh <id>` (mediana de 13 dB o más).
8. **Revisión:** `npx tsc --noEmit -p .` y `node scripts/renderizar.mjs <id> --solo-qa`. Mirá los cuadros con la lista de abajo.
9. **Entrega:** `node scripts/entregar.mjs <id>`, commit, push y `node scripts/entregar.mjs <id> --estado` hasta «MP4 listo».

Voz y arrobas: si `voz` o `redesPendientes` siguen sin confirmar, preguntá **antes** de narrar y de hacer el render final. Un arroba equivocado queda grabado en el video.

## 3. Lista de revisión

- Duración total entre 60 y 75 s; placa final de 4 a 6 s.
- El primer cuadro se entiende sin sonido.
- Ningún rayo X, transparencia de cuerpo ni alambre de luz.
- Rojo-naranja solo en alertas o errores.
- Patas apoyadas, collar que no atraviesa el pelo, cola y orejas que dicen lo mismo que la voz.
- El mismo perro en todas las escenas.
- Rótulos legibles, sin tapar cara ni subtítulos; zonas de las redes libres.
- Sin marcas en ningún objeto.
- Aviso veterinario en la descripción y, si es de salud, en pantalla y en la voz.
- `.blend` de las tomas y proyecto Remotion en la carpeta. Nada publicado.
