# Perropedia — videos verticales sobre perros (Blender + Remotion + ElevenLabs)

Lema: «Ciencia, conducta y curiosidades del mundo canino». Canal hermano de Gatopedia: comparte la fábrica técnica, pero la marca, la estética, la paleta y el criterio son propios.
**Skill: `producir-videos-perropedia`.** Ahí están el guion, la plantilla de salida, la estética y la evidencia; este archivo solo suma las reglas del repositorio.

## 1. Cómo trabajar
- Hablale al usuario en **español rioplatense (voseo)**. Cierre de cada tarea: 3–6 líneas con qué quedó hecho, qué decide el usuario y el link del MP4 si lo hay.
- **Sin preguntar:** corregir fallas visuales o de sincronía, revisar cuadros, renderizar borradores, commit y push a `main`.
- **Con OK previo:** generar voz o sonidos en ElevenLabs (gasta créditos), cambiar el guion del usuario, borrar entregas, abrir un PR.
- **Nunca:** publicar o programar en redes; leer, mostrar o pedir claves por chat; subir datos personales o secretos al repo; anunciar un MP4 que no se renderizó; tocar el repositorio de Gatopedia desde acá.
- El **guion del usuario va textual**. Si una frase no tiene fuente o la duración no cierra, avisá con una propuesta y esperá.
- Verificá cada afirmación contra la fuente antes de escribirla y anotala en `fuentes.md`.
- **Este repositorio es público** (decisión del usuario, 2026-12-29): todo lo que se sube, incluidos los MP4 de Releases, lo ve cualquiera. Nada de datos personales, claves ni material de terceros sin permiso.

## 2. Reglas del canal
- 1080×1920, 30 fps, **60 a 75 s** con la placa final (4 a 6 s) incluida. 170–185 palabras.
- **3D sólido de estudio en Blender. Prohibidos los rayos X**, los cuerpos translúcidos y los alambres de luz.
- Ámbar o dorado = vínculo y juego. Turquesa o azul acero = dato, calma y prevención. Rojo-naranja = solo alerta o error.
- Números en letras en la voz; cifras en los rótulos. Subtítulos de 2 a 4 palabras con banda oscura translúcida.
- Un sonido por acción. Ninguna marca comercial en los objetos.
- Salud y emergencias: aviso veterinario en la voz, en pantalla y en la descripción. Nada de remedios caseros.

## 3. Pendientes antes del primer video
1. **Arrobas:** `@perropedia` es provisorio en Instagram y YouTube. Al confirmarlos, corregir `config/canal.json` (`usuario`, `redes`, `"usuarioConfirmado": true`, `redesPendientes` vacío). Hasta entonces `entregar.mjs` se niega a marcar la entrega.
2. **Voz:** Malena Tango es provisoria. Al confirmarla, `"elegida": true` en `voz`. Hasta entonces `narrar-api.mjs` no genera.
3. **`PerroEstudio3D`:** no existe todavía. Se construye en `herramientas/3d/caninos.py` con el primer video (especificación en `references/estudio-3d.md` de la skill).
4. **Sonidos de perro:** los nueve pedidos están escritos en `scripts/datos/sfx-elevenlabs.json`, sin generar (créditos: pedir OK).

## 4. Flujo
Paso a paso en `references/fabrica.md` de la skill. En corto:
`nuevo-video` → prompt, fuentes y guion → tomas 3D → escenas de Remotion → `voz-estimada` + `sincronizar` + `borrador-mudo.sh` → **OK del usuario** → borrar marcadores → `narrar-api` → `sincronizar` + `ajustar-pausas` + `control-mezcla.sh` → `renderizar --solo-qa` → `entregar` → commit y push → `entregar --estado`.

## 5. Inventario reutilizable
Antes de crear algo, buscalo acá. Todo lo reutilizable que hagas (perro, gesto, objeto, escenario, cámara, sonido) se guarda como pieza genérica y se anota en esta sección en el mismo commit.

- **Marca:** `Insignia` y `MarcaDeAgua` (`src/componentes/`), `PlacaFinal` e `IconoRed` (`src/especiales/kit/redes.tsx`); composición `Placa-Final`. Colores en `src/marca/tema.ts` (los nombres `lima`, `coral`… vienen de la fábrica original; no cambiarlos).
- **3D:** `herramientas/3d/` (ver su `README.md`): `estudio.py` (escena, materiales, luces, cámara con foco), `felinos.py` + `gato3d.py` + `michi3d.py` (**base del esqueleto y el pelo para construir el perro; no usarlos como personaje**), `escenarios3d.py` (living, pasto, objetos), `cosas3d.py` (mano, celular, consultorio, auto, ventilador), `agua3d.py`, `rodaje.py` (corre las tomas; `--blend` guarda la escena editable), `rapidos.py`, `montar.sh`.
- **Montaje:** `Montaje3D`, `Clip3D` y `Toma3D` (kit `montaje` y `tresd`): clips 3D enganchados a la voz.
- **Rótulos:** `ChipLuz`, `CalloutLuz`, `PasosLuz`, `MarcadorGuardado` (kit `rotulos`), `Aparecer`, `Sello`, `Tachado` (kit `efectos`), `VotacionAB`, `VotacionLado` (kit `votacion`), `Contador`, `BarraDato` (kit `graficos`), `TermometroFelino` (kit `calor`; pasarle los rangos del perro), `PortadaShort` (kit `portada`).
- **Enganche con la voz:** `useMomento("palabra")`, `Sfx`, `SfxBucle`, `conNivelSfx` (`src/especiales/comun.tsx`).
- **Sonidos:** `producciones/_plantilla/recursos/sfx/CATALOGO.md`.
- **No usar del kit:** `luminoso`, `wireframe`, `energia`, `cerebro` (estética de Gatopedia). Quedan porque otras piezas los importan. Varias piezas traen colores de Gatopedia por defecto: pasales siempre `color`.

## 6. Trampas conocidas
- `useMomento("x")` toma la **primera** vez que se dice la palabra en la escena y compara por prefijo: usar una palabra única.
- Pausa final: `enSeg` apenas mayor que el fin de la última palabra; si es igual, la placa no aparece.
- Commitear la voz y `entrega.json` **juntos**. No commitear marcadores mudos.
- EEVEE se cae en la nube (no hay placa de video): usar Cycles. En Blender 5.x el motor se llama `BLENDER_EEVEE`, no `BLENDER_EEVEE_NEXT`.
- Tareas largas en segundo plano, con `timeout`; el rodaje saltea lo ya hecho, así que se puede relanzar.
- Lo rápido (cola que se mueve, pelota, salto) necesita todos los cuadros reales: con cuadros intermedios deja «fantasmas».
- Red de la nube: responden PubMed (`eutils.ncbi.nlm.nih.gov`), `petmd.com` y `vet.cornell.edu`; varias webs veterinarias están bloqueadas.

## 7. Ahorro de tokens
Una sola hoja de cuadros por revisión (`bash scripts/cuadros.sh`). `npx tsc --noEmit -p .` antes de renderizar. Filtrar salidas con `grep -v -i "undici\|trace-warn"`. Cambios puntuales, no reescribir archivos grandes.

## 8. Historial
- 2026-12-29: repositorio armado a partir de la fábrica de Gatopedia, sin escenas ni sonidos de gatos. Compila, pasó la prueba de render y la cadena completa con un borrador (voz estimada, sincronía, frenos de voz y arrobas, `--blend`). Todavía no hay ningún video producido.
