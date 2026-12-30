# Escenas 3D editables (Blender 5.x, Cycles)

Una por escenario. Traen modelos, materiales, luces, cámara y render configurados; la cámara y los objetos están animados con claves.

| Archivo | Qué es | Tomas que usan el mismo escenario |
|---|---|---|
| `gancho.blend` | Vereda: la mano y el perro tieso | `detalle`, `tieso`, `retira` |
| `saludo.blend` | Living: el perro saluda a su persona | `cuerpo`, `lado`, `llega` |
| `bhumano.blend` | Recinto de la prueba, el perro de espaldas | `bperro`, `bari` |
| `cerebro.blend` | Maqueta de los dos hemisferios y el balancín | — |
| `pantalla.blend` | Perro frente a la pantalla con la silueta | `ansioso` (mismo perro, fondo azul) |
| `colas.blend` | Pedestales con distintas colas | — |

- Lo que se deforma (cuerpo, cola, pelo, boca) queda **quieto en la pose de la mitad de la toma**: esa parte se anima desde `herramientas/3d/tomas_cola.py`.
- El pelo va con densidad 0,08 para que pesen poco. En el video va con 0,7.

Sacar cualquiera de las otras tomas, o la misma con más pelo:
```bash
cd herramientas/3d
~/bl/bin/python rodaje.py tomas_cola /tmp/tomas lado --dens 0.08 --blend ../../producciones/2026-12-30-mueve-la-cola/blender/lado.blend
```
