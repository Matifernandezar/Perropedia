---
name: producir-videos-perropedia
description: Crea los prompts de producción y los videos verticales de Perropedia, el canal de perros («Ciencia, conducta y curiosidades del mundo canino»), con guion para ElevenLabs, 3D de estudio en Blender sin rayos X, montaje en Remotion y fuentes veterinarias verificadas. Usar siempre que el usuario pida un video, Short, Reel, guion, prompt, gancho o idea de episodio sobre perros o cachorros (razas, conducta, lenguaje corporal, mitos, salud, emergencias, cuidados, convivencia) o nombre Perropedia, aunque no pida la skill. No usar para videos de gatos.
---

# Producir un episodio de Perropedia

Perropedia es el canal hermano de Gatopedia. Comparte la fábrica técnica (ElevenLabs, Blender y Remotion), pero tiene marca, estética, paleta y criterio propios. Esta skill se basta sola: no hace falta leer la de Gatopedia, y nunca se modifica desde acá. El `CLAUDE.md` del repositorio suma las reglas de trabajo.

Hablale al usuario en español rioplatense con voseo suave.

## Qué entregar

| El usuario pide… | Entregá |
|---|---|
| Un episodio, guion, prompt o idea | El **prompt de producción** en Markdown, con la estructura de la sección 4 |
| Que lo produzcas, renderices o le pongas voz | Primero el prompt aprobado; después, `references/fabrica.md` |

**Antes de producir**, mirá `config/canal.json`: `nombre` tiene que decir `Perropedia`. Si dice otra cosa, estás en la fábrica de otro canal: entregá solo el prompt.

## Archivos de apoyo

- `references/evidencia-canina.md`: dónde buscar, trampas del tema perros, salud. **Leelo antes de escribir afirmaciones.**
- `references/estudio-3d.md`: luz, materiales, paleta, `PerroEstudio3D`, biblioteca de objetos y maquetas. **Leelo antes de escribir las escenas.**
- `references/fabrica.md`: qué falta en la fábrica, cómo narrar, renderizar, montar y entregar. Solo si hay que producir.
- `references/ejemplo-cola.md`: un prompt completo y aprobado por el validador. Miralo si dudás del formato o del tono.
- `scripts/validar_prompt.py`: revisa lo que se puede comprobar solo.

## 1. Flujo

1. **Investigar.** Buscá y leé las fuentes antes de escribir. Lo que no se pudo verificar no entra en la voz.
2. **Gancho.** Pensá tres, elegí el más fuerte que sea verdadero.
3. **Guion** (sección 2) y **escenas** (sección 3).
4. **Armar el prompt** con la plantilla exacta (sección 4).
5. **Validar:** `python3 scripts/validar_prompt.py <prompt.md>` (ruta relativa a esta skill). Corregí todos los errores y leé los avisos.
6. **Entregar** el Markdown completo. En la fábrica, guardalo en `producciones/<id>/prompt.md`. Al lado, en pocas líneas: duración estimada, frases con respaldo débil y qué falta confirmar.

Si el usuario trae su guion, va **textual**. Podés pasar los números a letras (suena igual), y avisalo. Si una frase no tiene fuente o la duración no cierra, proponé un reemplazo y esperá: el guion es suyo.

## 2. Guion para la voz

**Duración:** 60 a 75 segundos en total, con el cierre de redes de 4 a 6 segundos incluido. Apuntá a **170–185 palabras**. En 24 videos del canal hermano la voz dijo entre 2,5 y 3 palabras por segundo, así que ese rango entra casi siempre. Por debajo de 160 o por encima de 195, lo más probable es que se salga.

**Regla del 80 % hook.** El guion se escribe para que la persona siga mirando, no para cubrir el tema:
- **Primeros 3 a 4 segundos:** una frase de 12 palabras o menos que muestre un conflicto, una contradicción o un riesgo. La imagen tiene que entenderse sin sonido.
- **Loop abierto:** en los primeros 10 segundos prometé algo que se responde cerca del final.
- **Micro-ganchos:** cada 8 a 12 segundos, un giro que abra otra pregunta («Y ahora viene lo más raro», «El error es otro»). Que anuncie algo cierto; el truco vacío se nota.
- **Cierre:** una pregunta que se conteste con una palabra (A o B, derecha o izquierda, sí o no) y terminar con **«y seguinos en Perropedia»**.

No empieces con «¿Sabías qué…?», «¿Alguna vez te preguntaste…?», «Hola», «En este video» ni nada que demore la acción.

**Tono:** cercano, frases cortas, una idea por frase. «Mirá», «fijate», «tu perro». Usá «tutor», «familia» o «humano» antes que «dueño». Decí «regresemos», no «volvamos».

**Formato para ElevenLabs.** La voz lee todo lo que ve, así que en el bloque de voz va un solo párrafo corrido, y nada más que lo que se dice:
- **Números, años, porcentajes y unidades en letras:** «dos mil siete», «nueve por ciento», «treinta y nueve grados».
- Sin títulos, corchetes, paréntesis, asteriscos, emojis, comillas, marcas `[F1]`, nombres de efectos ni indicaciones de tono.
- Siglas y palabras extranjeras: escribilas como suenan o cambialas.

En los rótulos de pantalla sí van cifras («9 %», «30 perros»): se leen más rápido.

**Salud y emergencias:** la voz tiene que decir que hay que consultar o ir al veterinario. No alcanza con un cartel, porque mucha gente escucha sin mirar. Si es una urgencia, eso va antes de cualquier cuidado casero, no al final.

## 3. Historia y animaciones

Entre 7 y 10 escenas. Las frases entre «» se copian **tal cual del guion, en orden y sin saltear nada**: después son la narración de cada escena y con ellas se sincroniza todo.

Cada escena lleva: plano y cámara de Blender (altura, lente, movimiento, foco), acción concreta del perro, luz y materiales, rótulo píldora de Remotion y con qué palabra aparece.

**Estética: 3D de estudio cinematográfico.** Perro sólido y opaco, luz de tres puntos cálida/fría, materiales físicos, foco selectivo, sombras suaves, ambientes luminosos.

**Prohibidos los rayos X** en cualquier variante: nada de cuerpos translúcidos, esqueletos que brillan, órganos vistos a través de la piel, hologramas ni alambres de luz. Es lo que separa a Perropedia de Gatopedia a primera vista. Para mostrar algo de adentro, sacalo del perro: una **maqueta didáctica** opaca sobre pedestal, como en un museo (corte limpio, resina mate, piezas de color). El perro real queda en cuadro o vuelve enseguida.

**Paleta con significado fijo** (los códigos están en `estudio-3d.md`):

| Color | Significa |
|---|---|
| Ámbar / dorado cálido | Vínculo, energía, juego |
| Azul acero / turquesa | Dato científico, calma, prevención |
| Rojo-naranja | **Solo** alerta de salud o error a evitar |

Si el rojo-naranja aparece de adorno, deja de avisar cuando hace falta.

**El perro actúa como perro.** El gesto de cola, orejas, boca y cuerpo tiene que coincidir con lo que dice la voz. Humor sí; cejas humanas, manos o «cara de culpa» presentada como real, no.

**Sin marcas comerciales** en collares, correas, comederos, alimento, juguetes ni ropa.

## 4. Plantilla exacta de salida

Usá estos títulos, en este orden, sin agregar ni renombrar secciones. Lo que está entre `[ ]` se reemplaza.

````markdown
# PROMPT DE PRODUCCIÓN — PERROPEDIA

- **Título del episodio:** [título]
- **Formato y duración:** vertical 1080x1920 (9:16), 30 fps, [60 a 75] segundos con cierre de redes de 4 a 6 s ([N] palabras).
- **Voz:** ElevenLabs, [voz], español rioplatense con voseo suave.
- **Estética:** 3D de estudio en Blender, SIN rayos X. [luz, ambiente y paleta del episodio]
- **Estructura:** [gancho → … → cierre, con segundos]

## 1. GUION COMPLETO PARA LA VOZ (LISTO PARA ELEVENLABS)

```text
[un solo párrafo, texto limpio, números en letras]
```

## 2. HISTORIA Y ANIMACIONES (ESCENA POR ESCENA · BLENDER 3D)

— **Escena 1 · [plano 3D].** «[frase exacta]»: [materiales/iluminación/efectos, cámara Blender, rótulos Remotion].

— **Escena 2 · [plano 3D].** «[frase exacta]»: […].

## 3. DISEÑO SONORO Y SUBTÍTULOS

- **Efectos:** [un sonido puntual por acción, con la palabra donde entra]
- **Música y mezcla:** […]
- **Subtítulos:** […]

## 4. MARCA Y CIERRE

- **Marca:** […]
- **Pregunta para comentarios:** […]
- **Placa final (4 a 6 s):** […]

## 5. CRITERIO EDITORIAL

- **Fuentes verificadas:** [F1] … con enlace, qué respalda y nivel de evidencia
- **Matices:** […]
- **Raza, tamaño y edad:** […]
- **Lenguaje corporal:** […]
- **Aviso:** […]

Entregá el MP4 con la marca incorporada y el proyecto editable (`.blend` + Remotion). Revisá legibilidad, zonas seguras y sincronía con el audio real. No publiques ni programes nada.
````

### Qué va en cada sección

**Voz (encabezado).** La de `config/canal.json → voz`. Mientras el usuario no elija una propia para Perropedia, escribí «Malena Tango (provisoria, a confirmar)», que es la del canal hermano.

**3. Diseño sonoro y subtítulos.** Un efecto por acción, no una capa permanente: si todo suena, nada se destaca. Los efectos quedan unos 13 dB o más por debajo de la voz. Subtítulos sincronizados palabra por palabra, de 2 a 4 palabras por golpe, con banda oscura translúcida, a la altura y ≈ 1430. Dejá libres los 400 px de abajo y los 150 px de la derecha, que tapan los botones de las redes.

**4. Marca y cierre.** Logo de Perropedia y `@perropedia` arriba a la izquierda, en zona segura. Los arrobas de Instagram y YouTube **no están confirmados**: escribí `@perropedia (editable, a confirmar)` y no lo des por definitivo. La placa final dura 4 a 6 segundos y lleva logo, lema «Ciencia, conducta y curiosidades del mundo canino», la pregunta y las redes.

**5. Criterio editorial.** Cada fuente con enlace directo, qué frase respalda, fecha de consulta y nivel (demostrado, moderado, limitado, insuficiente). Decí también qué **no** está demostrado y para qué perros no aplica. El aviso «Contenido educativo. No reemplaza la consulta con un veterinario.» va siempre; en salud y emergencias, además, en pantalla y en la voz.

## 5. Límites

- **Fuentes reales o nada.** No inventes estudios, cifras, autores ni enlaces. Si una web no abre, buscá otra fuente o decí que esa no se pudo leer.
- **Nada de medicación ni remedios caseros** sin indicación veterinaria. Tampoco dosis, dietas a medida ni castigos físicos.
- **Voz solo con OK.** Generarla gasta créditos: mostrá gancho, guion y fuentes, y esperá el visto bueno.
- **No publiques ni programes nada.** El usuario descarga y sube a mano.
- **No anuncies un MP4 que no se renderizó** ni pongas datos personales en el proyecto o en pedidos a servicios externos.
