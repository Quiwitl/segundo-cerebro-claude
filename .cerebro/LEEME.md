# .cerebro — las herramientas del vault

Scripts de Python para que Claude mantenga el vault gastando pocos tokens. Casi todos usan solo la biblioteca estándar; `conectoma.py`, `physarum.py` y `espacio.py` necesitan `networkx`, `numpy`, `matplotlib` y `scipy` (con `uv` instalado, `cerrar.py` las trae solo). Todo se corre desde la raíz del vault.

**Antes y después de cambiar cualquier script: `python .cerebro/pruebas.py`** (con `--red` también prueba la red). Trabaja sobre una copia temporal, nunca sobre tus notas.

## Para cada tarea

| Tarea | Comando |
|---|---|
| Buscar una nota | `python .cerebro/hipocampo.py buscar <palabras>` |
| Decir que una nota sirvió (y enseñar esas palabras) | `python .cerebro/hipocampo.py usar "Nota" --consulta "<palabras>"` |
| Contexto alrededor de una nota | `python .cerebro/ruta.py "Nota"` · entre dos: `ruta.py "A" "B"` · puntos de entrada: `ruta.py --hubs` |
| Escribir y respaldar en un comando | `python .cerebro/vault.py publicar plan.json -m "<operación>"` (compara, aplica, índice, verifica, commit y push; `--dry` simula, `--sin-git` no sube) |
| Escribir varias notas a la vez, sin subir | `python .cerebro/vault.py aplicar plan.json` (`--dry` para simular) |
| Revisar duplicados antes de escribir | `python .cerebro/hipocampo.py comparar --plan plan.json` |
| Revisar un plan de actualización (decisiones, respuestas, frontera) | `python .cerebro/vault.py revisar plan.json [--novedades .raw/novedades.md]` |
| Qué saltar y qué releer en la próxima actualización | `python .cerebro/vault.py estado --ids` · registrar lo omitido: `vault.py cobertura --importar .raw/novedades.md` |
| Comprobar que `.raw/` no cambió | `python .cerebro/vault.py huellas` (`--aceptar` da por buenos los cambios) |
| Mantenimiento | `python .cerebro/hipocampo.py pendientes` |
| Marcar una lección de Claude | `python .cerebro/lecciones.py marcar E01 +` (o `-`) · `listar --alertas` |
| Qué correcciones tienen control (script, hook o prueba) | `python .cerebro/lecciones.py controles [nota…]` · cuando una vuelve a pasar: `repetir C01` |
| Medir un cambio contra el ruido (cualquier proyecto) | `python .cerebro/medir.py ruido --cmd "<comando>"` · comparar: `medir.py ab …` (`--registro intentos.tsv`) |
| Que el `MAPA.md` de un proyecto siga diciendo la verdad | `python .cerebro/mapa.py <MAPA.md> <carpeta del código>` |
| Proponer una lección nueva (entra en sombra) | `python .cerebro/lecciones.py proponer "**Título**: qué hacer" --cuando "palabras" --evidencia "log AAAA-MM-DD"` · `sombra <palabras>` · `promover S01` · `descartar S01 --razon "…"` |
| Medir el buscador | `python .cerebro/hipocampo.py evaluar --solo-medir` (las preguntas con `"esperadas": []` no tienen respuesta: se cuenta cuántas reciben candidatas) |
| Cerrar una actualización | `python .cerebro/cerrar.py --corte <fecha> -m "actualizacion: …"` |
| Hablar con tu yo del pasado | `python .cerebro/pasado.py AAAA-MM-DD` |

## Los scripts

- **`vault.py`**: escribe con planes JSON (todo o nada; operaciones `nueva`, `anexar`, `insertar_tras`, `reemplazar`, `meta`, `log`), regenera `index.md` y los `_index.md`, verifica (acentos, enlaces, frontmatter, notas privadas enlazadas desde `hot.md`, pendientes sin señal, `status` y `type` fuera de la lista; cada error dice cómo arreglarlo), `publicar` hace todo eso más commit y push en un comando, y guarda el registro de actualizaciones (`estado`). Tres controles más: `revisar` (antes de aplicar un plan: cada decisión del usuario llega al Registro, cada `respuesta:` tiene nota, y nada de lo que dice una fuente se obedece como orden), `cobertura` (lo revisado sin integrar, con su razón, para no confundirlo con lo no leído) y `huellas` (SHA-256 de las fuentes de `.raw/`, que son inmutables).
- **`hipocampo.py`**: el índice. Una entrada por nota con id estable, `description`, alias, etiquetas y una huella del cuerpo hongo (FlyHash). Se verifica contra los archivos en cada consulta, así que nunca devuelve una ruta que no existe. Modos de búsqueda: léxico (con el vocabulario aprendido de `usar`), hongo (parecido sin palabras exactas) y mixto; `evaluar` decide cuál usar por omisión con tus preguntas. También avisa los **pendientes con señal** (`pendiente` + `cuando` en el frontmatter) con ⏰.
- **`conectoma.py`**: analiza el vault como red (hubs, puentes, regiones, mundo pequeño) y escribe `wiki/meta/Mapa del cerebro.md`.
- **`physarum.py`**: simula el moho *Physarum polycephalum* sobre los enlaces (Tero et al., 2010). Las búsquedas reales de `uso.jsonl` lo alimentan: los caminos usados engordan. No cambia enlaces; escribe un informe.
- **`ruta.py`**: rutas de lectura sobre el esqueleto del Physarum.
- **`espacio.py`**: coloca las notas en 3D minimizando el cableado (como un cerebro real); datos para vistas propias.
- **`lecciones.py`**: contadores de ayuda y estorbo en las lecciones de Claude (idea de ACE, ICLR 2026: cambios por línea, nunca reescribir la nota entera). Una lección nueva entra **en sombra**: necesita acción, señal (`--cuando`) y evidencia, no se lee al empezar y sube a «Lo esencial» con `promover` cuando suma 2 ayudas o más y más ayudas que estorbos.
- **`cerrar.py`**: el cierre en un solo comando: rota `hot.md`, indexa, índice, verifica (se detiene si hay errores), red, mapas, catálogo, puntería, estado, commit y push. Avisa si el push falló.
- **`pruebas.py`**: 31 pruebas sobre una copia temporal.
- **`medir.py`**: `ruido` corre lo mismo n veces y dice cuánto varía solo; `ab` corre A y B alternados y da «mejora», «empeora» o «dentro del ruido» (que no es un pase). Sirve para cualquier número que imprima un comando (segundos, cuadros, tokens, `evaluar`).
- **`mapa.py`**: revisa que los selectores (`#id`, `.clase`, `[data-x]`) y las rutas que nombra el `MAPA.md` de un proyecto sigan existiendo en el código.
- **`medir_tokens.py`**: cuánto lee Claude para encontrar cada nota, con y sin hipocampo.
- **`pasado.py`**: arma una cápsula con lo que sabías hasta una fecha (chats del export + notas en git) para conversar con tu yo de entonces.
- **`personalizar.py`**: llena `CLAUDE.md` con tu nombre, clave y carpetas (lo usa el instalador).
- **`hooks/pre-commit`**: gitleaks bloquea secretos antes de cada commit y el hipocampo se regenera.
- **`agentes/`**: tres subagentes de Claude Code para actualizaciones grandes (ver su `LEEME.md`).

## Generados (no se editan a mano)

`hipocampo.json`, `uso.jsonl`, `wiki/hipocampo/`, `salida/` y las notas `Mapa del cerebro` y `Physarum del vault`.

## Regla de corte

Una idea entra solo si mejora la medición (`evaluar` con tus preguntas, o los tokens por actualización) sin bajar el control (`preguntas-control.json`). Lo que no pasa se anota en «Descartado» del Registro de decisiones con su cifra. Así se probaron estas piezas en el vault original: el detector de novedad con el cuerpo hongo y el eje del tiempo se midieron y quedaron fuera.

Los cambios que el sistema hace sobre sí mismo (este `CLAUDE.md`, la skill, los agentes, los scripts) siguen el contrato de `AUTOMEJORA.md`.

## Ideas de ARTEX

La sombra de las lecciones, la cobertura con resultados negativos, la frontera para contenido ajeno, las huellas de `.raw/` y el contrato de automejora vienen de ideas del repo ARTEX (github.com/BaaRai/ARTEX, AGPL-3.0). Se tomaron las ideas y nada del código. Pruebas: `t_sombra`, `t_revisar`, `t_frontera`, `t_cobertura` y `t_huellas`.

## Ideas de pstack

Del paquete de skills pstack de Lauren Tan (github.com/cursor/plugins, MIT) se tomaron ideas, nada del código:

- **Control por corrección**: cada línea de las correcciones recurrentes lleva `· control: <script, hook o prueba>` o `· control: ninguno`. `lecciones.py controles` da la cuenta; `repetir` anota cuándo una corrección vuelve a pasar, y si no tiene control, `listar --alertas` pide convertirla en uno que falle solo.
- **Relevo con Trampas y Primera acción**: formato en `CLAUDE.md`. `vault.py verificar` avisa si falta un campo, si hay dos relevos del mismo proyecto, si `hot.md` pasa de 800 palabras o si el «## Estado» de una nota nombra una versión menor que su «## Versión N» más alta.
- **`medir.py`** (subir la colina sin perseguir ruido) y **`mapa.py`** (el mapa de funciones como memoria que se comprueba).
- **Commit solo de lo propio**: `publicar` toma una foto de lo que git ve cambiado antes de empezar y al final sube solo lo que cambió en medio (con `--only`, así que tampoco entra lo que otra sesión dejó en stage). `cerrar.py` deja fuera lo que una actualización nunca edita: `proyectos/` y el código de `.cerebro`. Con dos sesiones a la vez, un `git add -A` se llevaba el trabajo a medias de la otra.
