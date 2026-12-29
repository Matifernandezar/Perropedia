# Estudio 3D de Perropedia (Blender)

1. La imagen · 2. Paleta · 3. `PerroEstudio3D` · 4. Gestos · 5. Biblioteca canina · 6. Maquetas · 7. Blender por código · 8. Rótulos y zonas

## 1. La imagen

Cada plano tiene que parecer filmado en un estudio chico y luminoso:

- **Luz de tres puntos.** Principal cálida (≈ 4000 K) a 45°, relleno frío y suave (≈ 6500 K, a un cuarto de la principal), contra que recorta orejas y lomo. En exteriores, el sol hace de principal y el cielo de relleno.
- **Sombras suaves** (luces de área grandes) y siempre sombra de contacto bajo las patas y los objetos.
- **Foco selectivo.** Lente de 50 a 85 mm para gestos (f/2 a f/2.8) y 28 a 35 mm para lugares (f/4). El foco va en el ojo más cercano, salvo que la voz hable de otra parte.
- **Altura de cámara:** la de los ojos del perro. Desde arriba solo cuando interese lo que ve la persona.
- **Materiales físicos:** pelo con volumen, nariz húmeda, ojos con brillo de ventana, madera, tela, cerámica mate. Sin emisión en el cuerpo del perro.
- **Movimiento:** un plano nuevo cada 2 a 4 segundos, con cámara que se mueve por algo (acercarse a la cola cuando se la nombra).

**Prohibido:** rayos X, cuerpos translúcidos, esqueletos u órganos vistos a través del pelo, hologramas, alambres de luz, vista térmica del animal, fondo negro con partículas. Si una pieza heredada hace algo de eso, no se usa.

**Lugares:** living, cocina, patio, parque, vereda, plaza, consultorio veterinario minimalista y **set de maquetas** (ciclorama crema con pedestal). De día por defecto; la noche solo si la historia lo pide, y con luz de casa.

## 2. Paleta

| Uso | Color | Código |
|---|---|---|
| Vínculo, energía, juego; palabra activa del subtítulo | Ámbar | `#F5A524` |
| Brillo suave, matiz | Dorado claro | `#FFD27A` |
| Dato científico, diagrama | Turquesa | `#27B5B0` |
| Marca, calma, prevención | Azul acero | `#4A7FA7` |
| **Solo** alerta de salud o error | Rojo-naranja | `#F0532D` |
| Fondos y paredes | Crema | `#FFF6E8` |
| Texto y bandas | Tinta | `#17222E` |

Sobre ámbar, dorado y turquesa el texto va en tinta; sobre azul acero, rojo-naranja y tinta, en crema. Esta paleta reemplaza al lima, coral y violeta de Gatopedia.

## 3. `PerroEstudio3D`

**Todavía no existe:** se construye en el primer video que se produzca, en `herramientas/3d/caninos.py`, y desde ahí se reutiliza siempre. No dibujes perros sueltos por video.

Partí del esqueleto de `Felino` (`felinos.py`): ya resuelve huesos con pesos, marcha sin patinar, respiración, pelo, collar y mirada. Lo que hay que hacer propio, porque si no se ve un gato disfrazado:

- **Cabeza:** la forma actual (`sdf_cabeza`) es felina. Hacen falta hocico con caña y *stop*, trufa ancha, belfos y boca que abre larga.
- **Ojos:** pupila **redonda**. La actual es vertical.
- **Orejas:** erguidas, semierguidas y caídas con peso (llegan tarde al movimiento).
- **Cuerpo:** pecho profundo, vientre recogido, patas más largas, uñas siempre visibles.
- **Cola:** en sable, enroscada, corta, con flecos.
- **Marcha:** paso y trote en diagonal, con rebote del lomo.

**Controles que tiene que ofrecer:**

| Control | Valores |
|---|---|
| `cola(altura, barrido, amplitud, rigidez, rapidez)` | `altura` −1 entre las patas … 1 vertical; `barrido` −1 a **su** izquierda … 1 a **su** derecha |
| `orejas(k)` | −1 atrás y pegadas, 0 relajadas, 1 adelante |
| `boca(abre, lengua, comisura)` | `comisura` −1 corta y tensa … 1 suelta |
| `ojos(abre, blanco)`, `mirar_a(punto)` | `blanco` = ojo de ballena |
| `bostezo(k)`, `reverencia(k)`, `sacudida(k)`, `jadeo(k)`, `olfateo(k)` | 0 a 1, para animar entrada y salida |
| `marcha(fase)`, `parado`, `sentado`, `echado`, `panza_arriba` | poses y ciclos |
| `edad`, `tamano`, `hocico`, `orejas_tipo`, `cola_tipo`, `pelaje` | ficha del perro |

**Protagonista por defecto:** un perro mestizo mediano, dorado con pecho crema, orejas semicaídas, cola en sable y collar azul acero liso. Es provisorio: el nombre y el aspecto los elige el usuario. Si el tema es una raza, usá su estándar oficial como referencia.

**Prueba antes de usarlo:** una hoja con frente, perfil, tres cuartos y espalda, más los seis gestos principales.

## 4. Gestos: qué mostrar

Referencias: revisión de Siniscalchi et al. 2018 [S] (`https://pmc.ncbi.nlm.nih.gov/articles/PMC6116041/`) y PetMD, cola [P1] (`https://www.petmd.com/dog/behavior/why-do-dogs-wag-their-tails`) y bostezo [P2] (`https://www.petmd.com/dog/behavior/why-do-dogs-yawn`). Consultadas el 2026-12-29. Son punto de partida: cada episodio relee y cita lo que usa.

| Gesto | Cómo se ve | Suele indicar |
|---|---|---|
| Cola amistosa | Suelta, a media altura, barrido amplio, el cuerpo acompaña | Buena disposición [S][P1] |
| Cola de alerta | Alta, rígida, vibración corta | Amenaza o tensión [S][P1] |
| Cola baja o entre las patas | Pegada al cuerpo, punta que se mueve poco | Miedo, ansiedad, apaciguamiento [S][P1] |
| Orejas | Adelante / atrás y pegadas | Atención / apaciguamiento o miedo [S] |
| Boca y lengua | Lamerse los labios sin comida | Apaciguamiento, estrés [S] |
| Mirada | Blanco del ojo visible, cabeza girada | Tensión, evitar el conflicto [S] |
| Pata delantera levantada | Quieta en el aire | Duda [S] |
| Bostezo | Largo, fuera de la hora de dormir | Puede ser sueño o estrés: lo decide el contexto [P2] |
| Reverencia de juego | Codos al piso, cola arriba | Retomar el juego tras una pausa (Byosiere et al. 2016, `https://pubmed.ncbi.nlm.nih.gov/26923096/`) |

Ningún gesto suelto alcanza. Mostrá al menos dos partes del cuerpo diciendo lo mismo, y tené en cuenta la raza: hay colas enroscadas, orejas que no se mueven y pelo que tapa los ojos [S].

## 5. Biblioteca canina

| Pieza | Detalle | Base disponible |
|---|---|---|
| Parque y vereda | De día: pasto, árboles, sendero, bancos, cordón | `escenarios3d.pasto`; el resto, a crear |
| Living y patio | De día, sillón, alfombra, puerta al patio | `escenarios3d.living(noche=False)`, `alfombra`, `almohadon`; patio, a crear |
| Consultorio | Minimalista, camilla, azul acero y crema | `cosas3d.consultorio` |
| Correa, collar, arnés | Lisos, sin logo; la correa cuelga con peso | a crear |
| Comedero y bebedero | Cerámica o acero, agua que se mueve | `escenarios3d.torno`, `agua3d` |
| Juguetes | Pelota lisa, soga, mordillo, peluche sin personaje | `escenarios3d.bola`, `tubo` |
| Cama y manta | Tela con relieve | `escenarios3d.canasta`, `manta` |
| Mano humana | Entra de costado, deja que el perro huela | `cosas3d.Mano` |
| Hocico largo y braquicéfalo | Dos cabezas de maqueta, misma escala | a crear (sección 6) |

Lo que crees se guarda genérico, con parámetros y sin textos del guion, y se anota en el inventario del `CLAUDE.md` de Perropedia.

## 6. Maquetas didácticas

Reemplazan a los rayos X. Son objetos **opacos**, como de museo: resina mate, corte limpio, piezas de color y un pedestal redondo crema con canto azul acero. Giran despacio (15° a 25° por plano) y el perro real aparece antes o después.

- **Hocico largo vs. braquicéfalo:** dos cabezas cortadas por la mitad, a la misma escala. Vía aérea en turquesa, tejido blando en crema, zona estrechada en rojo-naranja. Los dos volúmenes se apoyan en la fuente que se cite.
- **Cerebro:** dos mitades de resina, ámbar y azul acero, con un cordón de tela hasta una cola de maqueta.
- **Oído, nariz, pata:** pieza grande con corte y partes numeradas.
- **Tamaños y edades:** siluetas macizas de perros en escalera, no una tabla.

## 7. Blender por código

La guía técnica es `herramientas/3d/README.md` (instalación de `bpy`, tomas, tiempos y trampas).

- **Motor:** `CYCLES` por defecto. En la nube no hay GPU y **EEVEE se cae** (falta `libEGL`; probado el 2026-12-29 con `bpy` 5.3.1). Usalo solo en una PC con placa de video, para pruebas rápidas o planos simples.
- **Nombre de EEVEE Next en el código:** en Blender 4.2 a 4.5 es `BLENDER_EEVEE_NEXT`; en 5.x es `BLENDER_EEVEE`. Con `bpy` 5.3.1 el nombre viejo da error.
- **Presupuesto:** 10 a 16 tomas de 40 a 80 cuadros, a unos 15 segundos por cuadro en la nube. Conviene repetir ambientes y reutilizar tomas entre episodios.
- **Colas, orejas y sacudidas** son movimientos rápidos: renderizá todos los cuadros de esos tramos. Interpolados dejan «fantasmas».
- **`.blend`:** es parte de la entrega. Guardá la escena de cada toma con cámara, luces, materiales y perro.

## 8. Rótulos y zonas (Remotion)

- **Rótulo píldora:** 1 a 4 palabras, 40 px o más, entra con la palabra que nombra. Máximo dos a la vez, lejos de la cara y de los subtítulos.
- **Arriba a la izquierda:** marca. **Desde y ≈ 170:** títulos. **y ≈ 600 a 1320:** acción. **y ≈ 1430:** subtítulos.
- **Libres:** 400 px de abajo y 150 px de la derecha.
