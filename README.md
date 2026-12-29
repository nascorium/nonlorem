# NonLorem

**PT** · [EN](#english)

Assistente de continuidade para histórias, como skill do Claude. Você entrega um livro, roteiro, transcrição, legenda de filme ou série, letra de música ou anotações; ele cataloga personagens, tramas, objetos e promessas, desenha um **mapa de fios** (visão narrativa e cronológica) e aponta **pontas soltas, contradições** e o que impede o final planejado. Depois de uma revisão, refaz o mapa só com os capítulos alterados.

![Rede de relações: personagens, tramas e lugares ligados por cenas em comum](docs/rede.png)

| Fios (linha do tempo) | Fios com alertas |
|---|---|
| ![Fios: cada personagem e trama da esquerda para a direita, com a ficha do personagem](docs/fios.png) | ![Fios com pontas soltas e promessas sem resposta](docs/fios-alertas.png) |

*Exemplo gerado a partir das legendas de um filme: rede de relações, fios por cena e o painel de pontas soltas e contradições. Fotos dos atores: Wikimedia Commons, com crédito na própria imagem.*

Formatos: txt, md, fountain, srt (filme, episódio ou música, identificados automaticamente), lrc (letras de música), docx, pdf, fdx. O script usa só a biblioteca padrão do Python.

## Instalação

**Claude Code (plugin):**
```
/plugin marketplace add nascorium/nonlorem
/plugin install nonlorem@nonlorem
```

**Claude.ai / app desktop:** baixe `nonlorem.skill` em [Releases](https://github.com/nascorium/nonlorem/releases/latest) e envie em *Configurações → Capacidades → Skills*.

**Manual:** copie `skills/nonlorem/` para `~/.claude/skills/`.

## Uso

Peça em linguagem natural: "mapeie a continuidade do meu livro", "ache pontas soltas", "atualize o mapa". Um exemplo de catálogo está em `skills/nonlorem/example/story.json`.

---

## English

NonLorem is a story-continuity assistant packaged as a Claude skill. Give it a book, screenplay, transcript, film or TV subtitles, song lyrics or notes; it catalogs characters, plotlines, objects and promises, draws a **thread map** (narrative and chronological views) and flags **loose ends, contradictions** and whatever blocks your planned ending. After a revision it only re-maps the changed chapters.

![Network view: characters, plotlines and places linked by shared scenes](docs/rede.png)

| Threads (timeline) | Threads with alerts |
|---|---|
| ![Threads: every character and plotline left to right, with a character card](docs/fios.png) | ![Threads with loose ends and unanswered promises](docs/fios-alertas.png) |

*Example generated from a film's subtitles (the interface is shown in Portuguese): network view, per-scene threads and the loose-ends and contradictions panel. Actor photos: Wikimedia Commons, credited in the image.*

Formats: txt, md, fountain, srt (film, episode or song, detected automatically), lrc (song lyrics), docx, pdf, fdx. The script uses only the Python standard library.

### Install

**Claude Code (plugin):**
```
/plugin marketplace add nascorium/nonlorem
/plugin install nonlorem@nonlorem
```

**Claude.ai / desktop app:** download `nonlorem.skill` from [Releases](https://github.com/nascorium/nonlorem/releases/latest) and upload it under *Settings → Capabilities → Skills*.

**Manual:** copy `skills/nonlorem/` into `~/.claude/skills/`.

### Use

Ask in plain language: "map the continuity of my book", "find plot holes", "update the story map". A sample catalog lives in `skills/nonlorem/example/story.json`.

## License

MIT
