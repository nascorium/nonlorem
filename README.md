# NonLorem

**EN** · [PT](#português)

NonLorem is a story-continuity assistant packaged as a Claude skill. Give it a book, screenplay, transcript, film or TV subtitles, song lyrics or notes; it catalogs characters, plotlines, objects and promises, draws a **thread map** (narrative and chronological views) and flags **loose ends, contradictions** and whatever blocks your planned ending. After a revision it only re-maps the changed chapters.

![Network view: characters, plots and places linked by shared scenes, with character cards](docs/network-view.png)

| Threads and alerts | Character focus |
|---|---|
| ![Threads: every character and plot left to right, with unanswered promises and open plots listed below](docs/threads.png) | ![Threads filtered to characters, with a character card](docs/threads-character.png) |

*Example generated from a film's subtitles: network view, per-scene threads and the loose-ends and contradictions panel. Actor photos: Wikimedia Commons, credited in the image.*

Formats: txt, md, fountain, srt (film, episode or song, detected automatically), lrc (song lyrics), epub (DRM-free), docx, pdf, fdx. The script uses only the Python standard library.

## Install

**Claude Code (plugin):**
```
/plugin marketplace add nascorium/nonlorem
/plugin install nonlorem@nonlorem
```

**Claude.ai / desktop app:** download `nonlorem.skill` from [Releases](https://github.com/nascorium/nonlorem/releases/latest) and upload it under *Settings → Capabilities → Skills*.

**Manual:** copy `skills/nonlorem/` into `~/.claude/skills/`.

## Use

Ask in plain language: "map the continuity of my book", "find plot holes", "update the story map". A sample catalog lives in `skills/nonlorem/example/story.json`.

## License

MIT

---

## Português

Assistente de continuidade para histórias, como skill do Claude. Você entrega um livro, roteiro, transcrição, legenda de filme ou série, letra de música ou anotações; ele cataloga personagens, tramas, objetos e promessas, desenha um **mapa de fios** (visão narrativa e cronológica) e aponta **pontas soltas, contradições** e o que impede o final planejado. Depois de uma revisão, refaz o mapa só com os capítulos alterados.

Formatos: txt, md, fountain, srt (filme, episódio ou música, identificados automaticamente), lrc (letras de música), epub (sem DRM), docx, pdf, fdx. O script usa só a biblioteca padrão do Python.

### Instalação

**Claude Code (plugin):**
```
/plugin marketplace add nascorium/nonlorem
/plugin install nonlorem@nonlorem
```

**Claude.ai / app desktop:** baixe `nonlorem.skill` em [Releases](https://github.com/nascorium/nonlorem/releases/latest) e envie em *Configurações → Capacidades → Skills*.

**Manual:** copie `skills/nonlorem/` para `~/.claude/skills/`.

### Uso

Peça em linguagem natural: "mapeie a continuidade do meu livro", "ache pontas soltas", "atualize o mapa". Um exemplo de catálogo está em `skills/nonlorem/example/story.json`. As imagens acima mostram a interface em inglês; ela também funciona em português.
