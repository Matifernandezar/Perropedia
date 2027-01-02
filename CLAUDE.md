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
2. **Protagonista:** el mestizo dorado de collar azul acero es provisorio y no tiene nombre. Los elige el usuario; cambiarlo es cambiar una ficha en `caninos.py`.

Ya resuelto: voz Malena Tango confirmada (2026-12-30), nueve sonidos de perro, perro 3D, escenarios y tomas de base.

## 4. Flujo
Paso a paso en `references/fabrica.md` de la skill. En corto:
`nuevo-video` → prompt, fuentes y guion → tomas 3D → escenas de Remotion → `voz-estimada` + `sincronizar` + `borrador-mudo.sh` → **OK del usuario** → borrar marcadores → `narrar-api` → `sincronizar` + `ajustar-pausas` + `control-mezcla.sh` → `renderizar --solo-qa` → `entregar` → commit y push → `entregar --estado`.

## 5. Inventario reutilizable
Antes de crear algo, buscalo acá. Todo lo reutilizable que hagas (perro, gesto, objeto, escenario, cámara, sonido) se guarda como pieza genérica y se anota en esta sección en el mismo commit.

- **Marca:** `Insignia` y `MarcaDeAgua` (`src/componentes/`), `PlacaFinal` e `IconoRed` (`src/especiales/kit/redes.tsx`); composición `Placa-Final`. Colores en `src/marca/tema.ts` (los nombres `lima`, `coral`… vienen de la fábrica original; no cambiarlos).
- **3D:** `herramientas/3d/` (ver su `README.md`): `estudio.py` (escena, materiales, luces, cámara con foco), `gato3d.py` (campos de distancia, pelo y ruido que usa el perro), `felinos.py` + `michi3d.py` (heredados del canal hermano; **no usarlos como personaje**), `escenarios3d.py` (piezas sueltas: caja, tubo, torno, pasto, alfombra, almohadón), `cosas3d.py` (mano, celular, consultorio, auto, ventilador), `agua3d.py`, `rodaje.py` (corre las tomas; `--blend` guarda la escena editable), `rapidos.py`, `montar.sh`.
- **Perro 3D** `herramientas/3d/caninos.py` → `Perro(ficha, dens, pos, giro)`: un solo esqueleto para todos, pelo hebra por hebra, pupila redonda, boca con dientes y lengua, orejas con peso, uñas, collar y chapita.
  - **Fichas** (`FAMILIA`): `mestizo` (protagonista provisorio), `cachorro`, `grande` (negro y fuego, orejas paradas), `chico` (blanco con manchas), `chato` (hocico corto), `labrador` (chocolate), `mayor` (canas). Otro perro: `ficha(pelaje=…, tamano=…, hocico=…, orejas="erguida|semicaida|caida", cola="sable|enroscada|corta", canas=…)`. Son tipos de perro, no estándares de raza: para hablar de una raza, contrastar con su estándar.
  - **Poses** (`POSES`): `parado, sentado, echado, descanso, reverencia, encogido, alerta, olfatea, come, da_la_pata, duda` (pata levantada), `panza`; se combinan con `mezclar(a, b, k)` y `con(pose, …)`.
  - **Marcha:** `pose_marcha(fase, "paso"|"trote")`, sin patinar con `fase = distancia / avance(tipo, tamano)`.
- **Animaciones del perro** `herramientas/3d/acciones_perro.py` (capas que se suman, en segundos; cada una dice qué significa): `vivir, cola_amistosa, cola_alerta, cola_miedo, jadear, bostezar, lamerse, ojo_de_ballena, grunir, ladear, contento, ladrar, olfatear, beber, masticar, sacudirse, reverencia, panza_arriba, transicion, marcha`.
- **Escenarios de Perropedia** `herramientas/3d/escenarios_perro.py` (a escala del perro, luminosos, con sus luces): `parque(hora="mediodia"|"tarde")`, `vereda`, `patio` (con cucha), `living_dia(cama=…)`, `consultorio_perro(mesa=…)`, `estudio(tono, con_pedestal)`. **Objetos:** `comedero, bebedero, pelota, soga, mordillo, peluche, cama_perro, cucha, pedestal, banco, arbol, maceta, Correa`. Luces: `tres_puntos`, `sol`, `cielo`.
- **Maquetas opacas** `herramientas/3d/maquetas_perro.py`: `maqueta_hocico(ficha)` (cabeza cortada por la mitad: vía aérea turquesa, tramo angosto rojo-naranja si el hocico es corto), `exhibidor([ficha, ficha])` (mueble de museo para comparar) y `puntos_hocico` (dónde poner rótulos). Es un esquema de proporciones: lo que se diga de cada parte sale de la fuente del episodio.
- **Tomas listas** `herramientas/3d/tomas_perro.py` (22): `parque_trota, parque_juego, parque_retrato, vereda_paseo, vereda_olfatea, patio_sacude, patio_bebe, patio_ladra, living_ladea, living_bosteza, living_panza, consultorio_pata, cola_amistosa, cola_alerta, cola_miedo, cara_ballena, cara_grunido, cara_relame, familia, maqueta_hocicos, juguetes, consultorio_mesa`. Con otro perro: `PERRO=labrador python rodaje.py tomas_perro …`. Clips ya renderizados: `producciones/_biblioteca/3d/` (ver su `README.md`): **copiarlos, no volver a renderizar**.
- **Lenguaje corporal y experimento de la cola** (episodio «Mueve la cola»):
  - `caninos.py` → fichas `gris` (pelo corto), `rosca` (cola enroscada) y `rabon` (casi sin cola) en `FAMILIA`.
  - `escenarios_perro.py` → `Piernas` (persona de la cintura para abajo; `poner(pos, giro)`), `recinto_prueba()` (sala de ensayo con abertura al fondo), `camara_filmacion(c, hacia, t)` (cámara en brazo) y `Pantalla` (pantalla luminosa con un perro en silueta opaca, `.D`). `cosas3d.py` → `Mano(largo=…)` = largo de la manga.
  - `maquetas_perro.py` → `MaquetaCerebro(pos, t)` + `tirar(k)`: dos mitades opacas de color con cables cruzados que mueven una cola (control del lado contrario).
  - `tomas_cola.py` (15 tomas): `gancho, detalle, tieso, retira, saludo, cuerpo, lado, llega, bari, bhumano, bperro, cerebro, pantalla, ansioso, colas`. Clips en `producciones/2026-12-30-mueve-la-cola/recursos/3d/`.
  - Kit `lenguaje` → `ArcoCola` (flecha curva que marca para dónde va la cola), `SoloAca` (oscurece todo menos un óvalo) y `ChipTachado`. `Plano` y `Flecha` en `cola/escenas.tsx`.
- **Calor y primeros auxilios** (episodio «Golpe de calor»):
  - `emergencia_perro.py` → `Mojado(D).poner(w)` + `zona_mojada(p, cuello, tronco, panza)` (pelo que se oscurece y se junta en mechones; la cabeza queda seca), `Chorro`, `Goteo`, `Charco`, `manguera`, `canilla`, `Baba(D)`, `Encias(D).rojo(k)`, `ToallaLomo(D)` (baja, apoya y se entibia de color), `ManoAgarra(r)` (mano cerrada sobre algo; `espejo` = la otra mano), `Telefono("busca"|"llama")`, `Ficha(n)` (moneda con número que cae), `ventilador_pie`, `Cintas` (aire macizo), `patio_toldo()` (sol a la izquierda, sombra en el origen), `manta_camilla`, `gota_escultura`, `autito`, `botella`, `cuenco_plegable`.
  - `escenarios_perro.py` → `pared_lisa()` (pared petróleo de `vereda()` para portadas).
  - `tomas_calor.py` (15 tomas + `portada`): `gancho, celular, paseo, cara_calor, tambalea, regla, frena, sombra, agua, toalla, aire, llama, camilla, camilla_cara, cierre`. Gestos sueltos ahí mismo: `acalorado(S, t)` (jadeo de calor, no de contento) y `aliviado(S, t)`. Clips en `producciones/2027-01-02-golpe-de-calor/recursos/3d/`.
  - Escenas `calor/` (`src/especiales/calor/escenas.tsx`) y portada `Portada-Calor`.
- **Subtítulos con dos colores:** `video.json → subtitulosDestacados` acepta una lista de `{ frases, color }` (rojo-naranja para alertas, turquesa para pasos seguros).
- **Render de un episodio** `herramientas/3d/episodio.sh`: vuelta 1 = todas las tomas a medio paso en calidad final (alcanza para el borrador, la mitad del tiempo); vuelta 2 = completa los cuadros que faltan. Se puede cortar y relanzar.
- **Música** `cuerdas-pulsadas` (16 s, bucle sin costura; `video.json → musica`, volumen 0,05).
- **Montaje:** `Montaje3D`, `Clip3D` y `Toma3D` (kit `montaje` y `tresd`): clips 3D enganchados a la voz.
- **Portada:** `PortadaShort` (kit `portada`; `velo` = cuánto oscurece detrás del título). Patrón en `src/especiales/cola/portada.tsx` (`Portada-Cola`) + toma `portada` de `tomas_cola.py`: perro grande de reojo, pared petróleo lisa, título de tres palabras, rayitas de vibración en la cola. Fondo con `rodaje.py tomas_cola <carpeta> portada --cuadros 0 --escala 150 --spp 40` → `recursos/portada-3d.jpg` → `npx remotion still src/index.ts Portada-Cola <id>/portada.png --frame=20 --public-dir=<id>/recursos`. Título y cara entre y 240 y 1680: la grilla de Instagram recorta el resto. Lleva el logo sin arroba.
- **Rótulos:** `ChipLuz`, `CalloutLuz`, `PasosLuz`, `MarcadorGuardado` (kit `rotulos`), `Aparecer`, `Sello`, `Tachado` (kit `efectos`), `VotacionAB`, `VotacionLado` (kit `votacion`), `Contador`, `BarraDato` (kit `graficos`), `TermometroFelino` (kit `calor`; pasarle los rangos del perro), `PortadaShort` (kit `portada`).
- **Enganche con la voz:** `useMomento("palabra")`, `Sfx`, `SfxBucle`, `conNivelSfx` (`src/especiales/comun.tsx`).
- **Sonidos:** `producciones/_plantilla/recursos/sfx/CATALOGO.md`. De perro: `ladrido-cercano, jadeo-perro, gemido-perro, grunido-perro, unas-piso, sacudida-perro, toma-agua-perro, pelota-pica, olfateo-perro` (y `ladrido`, lejano). Agua: `agua-canilla` (bucle).
- **No usar del kit:** `luminoso`, `wireframe`, `energia`, `cerebro` (estética de Gatopedia). Quedan porque otras piezas los importan. Varias piezas traen colores de Gatopedia por defecto: pasales siempre `color`.

## 6. Trampas conocidas
- `useMomento("x")` toma la **primera** vez que se dice la palabra en la escena y compara por prefijo: usar una palabra única.
- Pausa final: `enSeg` apenas mayor que el fin de la última palabra; si es igual, la placa no aparece.
- Commitear la voz y `entrega.json` **juntos**. No commitear marcadores mudos.
- La voz real sale más pausada que la estimada: al generarla, comparar cuánto dura cada plano con los cuadros de su clip. Si la toma se queda corta se congela: usar `ida` (va y vuelve) en el `Plano` de `cola/escenas.tsx` o `tramos` enganchados a la palabra.
- Después de la voz, correr `scripts/control-mezcla.sh <id>`: los que más tapan son los latidos, `suspenso`, `calidez` y los acordes cuando caen sobre el final de una frase.
- Dos cajas cruzadas del mismo espesor (una cruz) se ven negras en el medio: darles espesores apenas distintos.
- Vidrio o agua con transmisión apoyados en el piso salen negros: para un charco usar `Alpha` con brillo (`Charco`).
- Duración: estimar con `voz-estimada` y sumar 6 % (ritmo real de Malena Tango en el episodio 1). Mandan las letras, no solo las palabras.
- EEVEE se cae en la nube (no hay placa de video): usar Cycles. En Blender 5.x el motor se llama `BLENDER_EEVEE`, no `BLENDER_EEVEE_NEXT`.
- Tareas largas en segundo plano, con `timeout`; el rodaje saltea lo ya hecho, así que se puede relanzar.
- Lo rápido (cola que se mueve, pelota, salto) necesita todos los cuadros reales: con cuadros intermedios deja «fantasmas».
- Muestreo antes del render final: `--escala 30 --spp 4 --dens 0.12` y un cuadro de cada nueve (≈ 2 s por cuadro) alcanza para juzgar el movimiento de una toma.
- `scripts/cuadros.sh`: hasta dos a la vez; con tres se pisan la caché y una falla.
- En `episodio.sh`, `retira`, `saludo` y todo lo que tenga la cola en movimiento van con modo `todos`.
- Red de la nube: responden PubMed (`eutils.ncbi.nlm.nih.gov`), `petmd.com`, `vet.cornell.edu` y `bvna.org.uk` (`rvc.ac.uk` rechaza la lectura automática); varias webs veterinarias están bloqueadas.

## 7. Ahorro de tokens
Una sola hoja de cuadros por revisión (`bash scripts/cuadros.sh`). `npx tsc --noEmit -p .` antes de renderizar. Filtrar salidas con `grep -v -i "undici\|trace-warn"`. Cambios puntuales, no reescribir archivos grandes.

## 8. Historial
- 2026-12-29: repositorio armado a partir de la fábrica de Gatopedia, sin escenas ni sonidos de gatos. Compila, pasó la prueba de render y la cadena completa con un borrador (voz estimada, sincronía, frenos de voz y arrobas, `--blend`). Todavía no hay ningún video producido.
- 2026-12-30: voz confirmada, nueve sonidos de perro generados, `PerroEstudio3D` construido (`caninos.py`) con 7 perros, 12 poses y 20 animaciones, 6 escenarios con objetos, una maqueta de hocicos y 22 tomas de biblioteca. Los 22 clips finales (1080×1920) ya están en `producciones/_biblioteca/3d/`: copiarlos, no volver a renderizarlos.
- 2026-12-30, episodio 1 `2026-12-30-mueve-la-cola` («Mueve la cola, pero no quiere que lo toques»): fuentes, guion (183 palabras, ≈ 64 s + 2,4 s de placa), 15 tomas nuevas, 10 escenas `cola/` y música. Clips finales y `.blend` (uno por escenario, carpeta `blender/`) subidos. Voz Malena Tango generada con OK del usuario el 2027-01-01 (68,2 s, sincronía 100 %, pausa final 2,4 s, ≈ 1:11). **Faltan los arrobas definitivos** para la entrega.
- 2027-01-02, episodio 2 `2027-01-02-golpe-de-calor` («Golpe de calor: enfriá primero, trasladá después»): guion del usuario textual (193 palabras), nueve fuentes, 15 tomas nuevas, 10 escenas `calor/`, portada y borrador mudo de 73,8 s enviado. **Falta el OK del usuario** para la voz (con el ritmo del episodio 1 se iría a ≈ 81 s: el borrador supone la voz 12 % más ágil).
