# Perropedia

**Ciencia, conducta y curiosidades del mundo canino.**

Fábrica de videos verticales (1080×1920, 30 fps, 60–75 s): 3D en Blender, montaje en Remotion y voz de ElevenLabs. No publica ni programa nada: deja el MP4 en Releases para subirlo a mano.

## Pedir un video
En una sesión de Claude Code con este repositorio:

> Haceme el prompt de un episodio sobre **por qué los perros inclinan la cabeza**.

Sale el prompt completo con guion, escenas, sonido, marca y fuentes. Cuando lo apruebes, pedí que lo produzca.

## Qué hay en cada carpeta
| Carpeta | Contenido |
|---|---|
| `.claude/skills/producir-videos-perropedia/` | La skill: guion, estética, evidencia, plantilla y validador |
| `config/canal.json` | Nombre, usuarios, voz, duración y aviso |
| `src/` | Motor de Remotion y kit de rótulos, placas y montaje |
| `herramientas/3d/` | Tomas de Blender por código |
| `producciones/` | Un video por carpeta: guion, fuentes, voz, clips, `.blend` |
| `scripts/` | Narrar, sincronizar, revisar, renderizar y entregar |
| `guia-produccion/` | Nube, voz, control de calidad y entrega |

## Probar
```bash
npm ci
npx tsc --noEmit -p .
node scripts/prueba-render.mjs
```
Configuración de la nube: `guia-produccion/nube.md`.
