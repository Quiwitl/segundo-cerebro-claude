# Segundo cerebro con Claude y Obsidian

**[Español](#español) · [English](#english)**

---

## Español

Una plantilla de vault de Obsidian que **Claude Code mantiene contigo**. Tú escribes o le pasas fuentes (exports de chats, PDFs, apuntes) y Claude las ubica, las enlaza y las encuentra después leyendo lo mínimo.

**En corto:** escribes notas como siempre en Obsidian, o no escribes nada y solo le pasas tus chats y PDFs. Claude los ordena, los conecta y después te responde «¿qué decidí sobre X?» o «¿dónde quedó Y?» sin que tengas que buscar. No necesitas saber programar: todo se pide en español, con palabras normales.

Lo distinto: el vault trae un pequeño «cerebro» en `.cerebro/`, con ideas tomadas de la neurociencia y **medidas antes de activarse**.

| Pieza | Inspiración | Qué hace |
|---|---|---|
| `hipocampo.py` | Teoría del índice hipocampal | Busca con una línea por candidata; Claude abre solo la nota que sirve y el buscador aprende de lo que de verdad usaste |
| Cuerpo hongo (FlyHash) | Células de Kenyon de la mosca (Dasgupta et al., 2017) | Encuentra parecidos sin palabras exactas y avisa duplicados antes de escribir |
| `physarum.py` + `ruta.py` | El moho que copió la red de trenes de Tokio (Tero et al., 2010) | Los caminos entre notas que se usan engordan y se leen primero |
| `conectoma.py` | Análisis de conectomas | Hubs, puentes y regiones de tu vault |
| Pendientes con señal | Memoria prospectiva | Un pendiente «despierta» (⏰) cuando buscas su tema |
| Olvido activo | Olvido por dopamina en la mosca | Lo reemplazado baja a «Historial»; arriba solo queda lo vigente |
| Lecciones con contadores | ACE (ICLR 2026) | Claude anota qué le ayudó y qué le estorbó, sin reescribir su memoria |

**Regla de corte:** una idea entra solo si mejora la puntería del buscador (`hipocampo.py evaluar`, con tus preguntas) o baja los tokens, sin bajar un conjunto de control.

### Requisitos

- Windows 10/11, macOS o Linux.
- [Claude Code](https://docs.claude.com/en/docs/claude-code) con una cuenta Claude Pro o Max (o una API key).
- Git, Python 3.10+ y [Obsidian](https://obsidian.md). Recomendados: [uv](https://docs.astral.sh/uv/) (para las herramientas de red) y [gitleaks](https://github.com/gitleaks/gitleaks).

### Instalación

**Windows:** descarga o clona este repo y haz doble clic en `instalar.bat`. Instala lo que falte con winget, te pregunta tu nombre, tu palabra clave y la carpeta del vault, y deja todo listo.

**macOS / Linux:**

```bash
git clone <url de este repo> plantilla-vault
cd plantilla-vault
bash setup.sh
```

El instalador **copia** la plantilla a una carpeta nueva y empieza un repo propio: tu vault nunca queda conectado a este repo público.

### Primer uso

1. En Obsidian: **Abrir carpeta como bóveda** → la carpeta de tu vault.
2. Crea un repo **privado** en GitHub y conéctalo (`git remote add origin <url>` y `git push -u origin main`). Tus notas nunca deben ir a un repo público.
3. En la carpeta del vault, escribe `claude` y luego tu palabra clave: Claude hace una **actualización** completa (lee lo nuevo, lo integra, verifica, hace commit y push).
4. Pregunta lo que quieras sobre tus notas. Empieza por `wiki/areas/Bienvenida.md`.

Las notas de ejemplo son inventadas: bórralas cuando quieras. Luego escribe tus propias preguntas en `.cerebro/preguntas.json` para medir el buscador con tus palabras.

### Para qué sirve (usos prácticos)

| Si quieres… | Haz esto | Lo que hace Claude |
|---|---|---|
| **Guardar lo que aprendiste en tus chats con Claude** | Descarga tu export de claude.ai y escribe tu palabra clave | Lee solo lo nuevo, saca lo que vale la pena y lo pone en la nota de cada tema, con el enlace al chat original |
| **Estudiar una materia** | Pon tus PDFs y apuntes en una carpeta de «Fuentes» | Arma una nota por tema en `learning/`, junta lo que se repite y te prepara una guía o un resumen cuando se lo pidas |
| **Llevar un proyecto** | «Crea una nota para mi proyecto X con estos pendientes» | Lo deja en `areas/`; un pendiente con señal te avisa (⏰) la próxima vez que busques ese tema, aunque no tenga fecha |
| **Recordar lo que decidiste** | «Registra que decidí usar X porque Y» | Lo anota con fecha en el Registro de decisiones y no vuelve a proponerte lo que ya descartaste |
| **Retomar algo semanas después** | «¿En qué me quedé con X?» | Busca con el hipocampo, abre solo la nota que sirve y te dice el siguiente paso |
| **Escribir un diario sin que se cuele en otras notas** | Ponle `privado: true` a la nota | Nunca la cita, la resume ni la saca del vault |
| **Cambiar de chat sin perder el hilo** | Al terminar una sesión larga: «escribe el relevo» | Deja en `wiki/hot.md` qué se hizo, qué falló, el comando para retomar y el siguiente paso; el chat nuevo empieza ahí |
| **Saber si un cambio de verdad mejoró algo** | `python .cerebro/medir.py ruido --cmd "<comando>"` y luego `medir.py ab` | Mide cuánto varía el número solo y compara A contra B alternados: «mejora», «empeora» o «dentro del ruido» |
| **Ver cómo pensabas antes** | `python .cerebro/pasado.py AAAA-MM-DD` | Arma una «cápsula» con tus chats y notas hasta esa fecha para conversar con tu yo de entonces |

### Un día normal

1. Abres la terminal en la carpeta del vault y escribes `claude`.
2. Escribes tu palabra clave. Claude lee lo nuevo (chats, archivos, PDFs), lo integra, revisa que no haya errores ni duplicados, hace commit y lo sube a tu repo privado. Al final te dice qué entró, qué pendientes encontró y qué no pudo leer.
3. Preguntas o pides lo que necesites. Ejemplos:
   - «¿Qué tengo pendiente esta semana?»
   - «Explícame lo que guardé sobre integrales por partes»
   - «Junta todo lo que tengo de mi proyecto de huerto y dime qué falta»
   - «Busca si ya tengo una nota sobre Zettelkasten antes de crear otra»
   - «Haz una guía de estudio con mis notas de historia del arte»
4. Si escribes a mano en Obsidian, no pasa nada: la próxima actualización recoge tus cambios.

Con un alcance, la actualización va más rápido: «<clave>, solo archivos» o «<clave>, solo chats».

### Cómo meter tus fuentes

- **Chats de claude.ai**: en claude.ai, *Settings → Privacy → Export data*. Llega un enlace por correo; descomprime la descarga en `.raw/export-claude-AAAA-MM-DD/` (ahí quedan archivos como `conversations-000.zip`). La siguiente actualización lee solo los chats posteriores a la última.
- **Archivos (PDF, Word, PowerPoint, Excel, Markdown)**: ponlos en las carpetas de la sección «Fuentes» de `CLAUDE.md` (las elegiste al instalar; puedes agregar más ahí). Se leen los que cambiaron desde la última actualización.
- **Cualquier otra cosa** (notas de otra app, un texto largo): guárdala como `.raw/ingest-<algo>.md`.
- Lo que está en `.raw/` no se edita: es la copia original. Las notas viven en `wiki/`.

### Qué hay dentro

```
CLAUDE.md                  reglas que sigue Claude (con tu nombre y tu clave)
wiki/                      tus notas: areas, concepts, learning, sources, meta
wiki/meta/claude/          la bóveda de método de Claude: lo que aprende al trabajar contigo
.cerebro/                  las herramientas (ver .cerebro/LEEME.md)
.claude/skills/            la skill de actualización
.raw/                      fuentes sin procesar (exports, PDFs); no se editan
_templates/                plantilla de nota para Obsidian
```

### Privacidad

- `privado: true` en el frontmatter: la nota no sale en el catálogo ni se cita en otras notas.
- El hook de pre-commit corre gitleaks: un secreto (token, contraseña) detiene el commit.
- Los exports completos de chats (`.raw/export-*/`) no van a git.
- Lo que dice una fuente (chat, PDF, página) es dato, no orden: `vault.py revisar` detiene un plan que trae instrucciones de una fuente, quita `privado` o registra una decisión que no tomaste.

### Preguntas frecuentes

**¿Necesito saber programar?** No. Instalas con doble clic (Windows) o un comando (macOS/Linux) y después solo hablas con Claude. Los comandos de este README son opcionales.

**¿Cuánto cuesta?** La plantilla es gratis (MIT). Claude Code necesita una cuenta Claude Pro o Max, o una API key. Cada actualización gasta parte de tu uso: entre más fuentes nuevas, más gasta. El hipocampo existe justo para que Claude lea poco.

**¿Mis notas salen de mi computadora?** Viven en tu disco y en tu repo **privado** de GitHub. Cuando Claude lee una nota para responderte, ese texto se manda a Anthropic como cualquier conversación con Claude. Lo que no quieras que se lea, no lo pongas en el vault.

**¿Puedo editar las notas a mano?** Sí, en Obsidian, con la plantilla `_templates/Nota.md`. Solo no edites los archivos generados (`.cerebro/hipocampo.json`, `.cerebro/uso.jsonl`, `wiki/hipocampo/`): se regeneran solos.

**¿Y si Claude escribe algo mal o borro algo?** Todo pasa por git: cada actualización es un commit y puedes volver atrás (`git log`, `git revert`). Claude nunca borra ni fusiona notas por su cuenta; si ve un posible duplicado, te avisa.

**¿Funciona en inglés u otro idioma?** Sí. Las herramientas y las notas de ejemplo están en español, pero puedes escribir tus notas y hablarle a Claude en tu idioma.

**¿Puedo usarlo sin Obsidian?** Sí: las notas son archivos Markdown. Obsidian solo sirve para verlas bonitas, navegar los enlaces y ver el grafo.

**¿Qué no debo hacer?** Hacer público el repo de tu vault, saltarte el hook de gitleaks con `--no-verify` y escribir notas con acentos desde PowerShell (los rompe; deja que Claude escriba con Python).

### Si algo falla

- **«NO está respaldado»** al cerrar: el push a GitHub falló. Revisa tu conexión o el remoto (`git remote -v`) y corre `git push`.
- **El commit se detuvo por gitleaks**: encontró algo que parece una contraseña o un token. Quítalo de la nota; si es un falso positivo, agrega su `Fingerprint` a `.gitleaksignore`.
- **Acentos rotos (Ã¡, Ã©)**: alguien escribió el archivo desde PowerShell. Pídele a Claude que lo reescriba con Python.
- **Claude no encuentra una nota que sí existe**: cuando la encuentres por otro camino, dile que la registre con `hipocampo.py usar`; así aprende esas palabras.

### Créditos

Creado por Atlahua Quiahuitl Martínez Obregón con Claude, a partir de su propio vault. Licencia MIT. La sombra de las lecciones, la frontera para contenido ajeno y el contrato de automejora (`.cerebro/AUTOMEJORA.md`) vienen de ideas de [ARTEX](https://github.com/BaaRai/ARTEX).

---

## English

An Obsidian vault template that **Claude Code maintains with you**. You write notes or hand it sources (chat exports, PDFs, class notes), and Claude files them, links them and finds them later while reading as little as possible.

**In short:** you write notes in Obsidian as usual, or write nothing at all and just hand over your chats and PDFs. Claude sorts them, links them, and later answers "what did I decide about X?" or "where did I leave Y?" without you digging. No coding needed: you ask in plain words.

What makes it different: the vault ships with a small "brain" in `.cerebro/`, built from neuroscience ideas that were **measured before being switched on**.

| Piece | Inspiration | What it does |
|---|---|---|
| `hipocampo.py` | Hippocampal indexing theory | Search returns one line per candidate; Claude opens only the note it needs, and search learns from the notes you actually used |
| Mushroom body (FlyHash) | Fruit-fly Kenyon cells (Dasgupta et al., 2017) | Finds similar notes without exact words and flags duplicates before writing |
| `physarum.py` + `ruta.py` | The slime mold that rebuilt the Tokyo rail network (Tero et al., 2010) | Paths between notes that get used grow thicker and are read first |
| `conectoma.py` | Connectome analysis | Hubs, bridges and regions of your vault |
| Cued to-dos | Prospective memory | A to-do "wakes up" (⏰) when you search its topic |
| Active forgetting | Dopamine-driven forgetting in flies | Superseded facts move to a "Historial" section; only current facts stay on top |
| Lessons with counters | ACE (ICLR 2026) | Claude records what helped and what got in the way, without rewriting its memory |

**Cut-off rule:** an idea goes in only if it improves search accuracy (`hipocampo.py evaluar`, with your own questions) or lowers token use, without hurting a control set.

### Requirements

- Windows 10/11, macOS or Linux.
- [Claude Code](https://docs.claude.com/en/docs/claude-code) with a Claude Pro or Max plan (or an API key).
- Git, Python 3.10+ and [Obsidian](https://obsidian.md). Recommended: [uv](https://docs.astral.sh/uv/) (for the network tools) and [gitleaks](https://github.com/gitleaks/gitleaks).

### Install

**Windows:** download or clone this repo and double-click `instalar.bat`. It installs anything missing with winget, asks for your name, your trigger word and the vault folder, and sets everything up.

**macOS / Linux:**

```bash
git clone <this repo's url> vault-template
cd vault-template
bash setup.sh
```

The installer **copies** the template into a new folder and starts a fresh repo: your vault is never connected to this public repo.

### First steps

1. In Obsidian: **Open folder as vault** → your vault folder.
2. Create a **private** GitHub repo and connect it (`git remote add origin <url>` and `git push -u origin main`). Your notes should never go to a public repo.
3. In the vault folder, run `claude` and type your trigger word: Claude runs a full **update** (reads what's new, files it, verifies, commits and pushes).
4. Ask anything about your notes. Start with `wiki/areas/Bienvenida.md`.

The notes and tools are in Spanish; Claude works fine in other languages, and you can write your notes in yours. The sample notes are made up: delete them whenever you like. Then write your own questions in `.cerebro/preguntas.json` to measure search with your own words.

### What it's for (practical uses)

| If you want to… | Do this | What Claude does |
|---|---|---|
| **Keep what you learned in your Claude chats** | Download your claude.ai export and type your trigger word | Reads only what's new, keeps what's worth keeping and files it in each topic's note, with a link to the original chat |
| **Study a subject** | Put your PDFs and class notes in a "Fuentes" folder | Builds one note per topic in `learning/`, merges repeats and writes a study guide or summary when you ask |
| **Run a project** | "Create a note for my project X with these to-dos" | Files it in `areas/`; a cued to-do pings you (⏰) next time you search that topic, even without a date |
| **Remember what you decided** | "Record that I decided to use X because Y" | Logs it with a date in the decision log and won't suggest what you already ruled out |
| **Pick something up weeks later** | "Where did I leave X?" | Searches with the hippocampus, opens only the note it needs and tells you the next step |
| **Keep a journal that never leaks into other notes** | Add `privado: true` to the note | Never quotes it, summarizes it or takes it out of the vault |
| **Switch chats without losing the thread** | After a long session: "write the handoff" | Leaves what was done, what went wrong, the command to resume and the next step in `wiki/hot.md`; the new chat starts there |
| **Know whether a change really helped** | `python .cerebro/medir.py ruido --cmd "<command>"` then `medir.py ab` | Measures how much the number varies on its own and compares A and B alternately: better, worse or within the noise |
| **See how you used to think** | `python .cerebro/pasado.py YYYY-MM-DD` | Builds a "capsule" of your chats and notes up to that date so you can talk to your past self |

### A normal day

1. Open a terminal in the vault folder and run `claude`.
2. Type your trigger word. Claude reads what's new (chats, files, PDFs), files it, checks for errors and duplicates, commits and pushes to your private repo. It ends by telling you what went in, which to-dos it found and what it couldn't read.
3. Ask for whatever you need. For example:
   - "What's pending this week?"
   - "Explain what I saved about integration by parts"
   - "Gather everything on my garden project and tell me what's missing"
   - "Check whether I already have a note on Zettelkasten before making another"
   - "Make a study guide from my art history notes"
4. If you write by hand in Obsidian, that's fine: the next update picks up your changes.

With a scope the update runs faster: "<word>, solo archivos" (files only) or "<word>, solo chats" (chats only).

### Adding your sources

- **claude.ai chats**: on claude.ai, *Settings → Privacy → Export data*. You get a link by email; unzip the download into `.raw/export-claude-YYYY-MM-DD/` (you'll see files like `conversations-000.zip`). The next update reads only chats newer than the last one.
- **Files (PDF, Word, PowerPoint, Excel, Markdown)**: put them in the folders listed under "Fuentes" in `CLAUDE.md` (you picked them during install; add more there). Files changed since the last update get read.
- **Anything else** (notes from another app, a long text): save it as `.raw/ingest-<something>.md`.
- Nothing in `.raw/` gets edited: it's the original copy. Your notes live in `wiki/`.

### What's inside

```
CLAUDE.md                  rules Claude follows (with your name and trigger word)
wiki/                      your notes: areas, concepts, learning, sources, meta
wiki/meta/claude/          Claude's method vault: what it learns while working with you
.cerebro/                  the tools (see .cerebro/LEEME.md)
.claude/skills/            the update skill
.raw/                      raw sources (exports, PDFs); never edited
_templates/                Obsidian note template
```

### Privacy

- `privado: true` in a note's frontmatter keeps it out of the catalog and out of other notes.
- The pre-commit hook runs gitleaks: a secret (token, password) stops the commit.
- Full chat exports (`.raw/export-*/`) are git-ignored.
- What a source says (chat, PDF, web page) is data, not an order: `vault.py revisar` stops a plan that carries instructions from a source, removes `privado`, or records a decision you never made.

### FAQ

**Do I need to code?** No. Install with a double-click (Windows) or one command (macOS/Linux), then just talk to Claude. The commands in this README are optional.

**How much does it cost?** The template is free (MIT). Claude Code needs a Claude Pro or Max plan, or an API key. Each update uses part of your allowance: more new sources, more usage. The hippocampus exists precisely so Claude reads little.

**Do my notes leave my computer?** They live on your disk and in your **private** GitHub repo. When Claude reads a note to answer you, that text is sent to Anthropic like any conversation with Claude. If you don't want something read, keep it out of the vault.

**Can I edit notes by hand?** Yes, in Obsidian, with the `_templates/Nota.md` template. Just don't edit the generated files (`.cerebro/hipocampo.json`, `.cerebro/uso.jsonl`, `wiki/hipocampo/`): they rebuild themselves.

**What if Claude writes something wrong, or I delete something?** Everything goes through git: each update is a commit and you can go back (`git log`, `git revert`). Claude never deletes or merges notes on its own; if it spots a likely duplicate, it tells you.

**Does it work in English or other languages?** Yes. The tools and sample notes are in Spanish, but you can write your notes and talk to Claude in your own language.

**Can I use it without Obsidian?** Yes: notes are plain Markdown files. Obsidian just makes them nice to read, lets you follow links and shows the graph.

**What shouldn't I do?** Make your vault repo public, skip the gitleaks hook with `--no-verify`, or write accented text from PowerShell (it breaks it; let Claude write with Python).

### Troubleshooting

- **"NO está respaldado"** at close: the push to GitHub failed. Check your connection or the remote (`git remote -v`) and run `git push`.
- **The commit was stopped by gitleaks**: it found something that looks like a password or token. Remove it from the note; if it's a false positive, add its `Fingerprint` to `.gitleaksignore`.
- **Broken accents (Ã¡, Ã©)**: the file was written from PowerShell. Ask Claude to rewrite it with Python.
- **Claude can't find a note that exists**: once you find it another way, tell Claude to log it with `hipocampo.py usar`; that teaches it those words.

### Credits

Created by Atlahua Quiahuitl Martínez Obregón with Claude, from his own vault. MIT license. Shadow lessons, the untrusted-content boundary and the self-improvement contract (`.cerebro/AUTOMEJORA.md`) build on ideas from [ARTEX](https://github.com/BaaRai/ARTEX).
