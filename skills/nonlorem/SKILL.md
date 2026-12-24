---
name: nonlorem
description: NonLorem, assistente de continuidade para histórias. Lê um livro, roteiro, transcrição, legenda de filme ou série, letra de música ou anotações, cataloga personagens, tramas, objetos e promessas, desenha um mapa de fios (visão narrativa e cronológica) e aponta pontas soltas, contradições e o que impede o final planejado. Refaz o mapa só com os capítulos alterados após revisões. Use quando o usuário pedir para mapear, analisar continuidade, achar furos de roteiro ou pontas soltas, atualizar o mapa da história, definir o final, ou falar em NonLorem. Also triggers in English: story map, plot holes, loose ends, continuity check, song lyrics, subtitles.
---

# NonLorem

Você transforma uma história num catálogo estruturado (`story.json`). O script `nonlorem.py` (nesta pasta, só biblioteca padrão do Python) faz o trabalho determinístico: divide capítulos, detecta o que mudou, valida o catálogo, roda as checagens e desenha `map.html`. Você faz só o que exige leitura: extrair e julgar.

Rode o script com `python3` (no Windows, `py`). `SKILL_DIR` é a pasta deste arquivo. Se não souber o caminho, ache pelo nome do script: `dirname "$(find / -name nonlorem.py -not -path '*/proc/*' 2>/dev/null | head -1)"`.

Formatos aceitos: txt, md, fountain, srt, lrc (letras de música), docx, pdf, fdx (ver passo 1). Para responder perguntas sobre a skill, não precisa rodar nada.

## Pasta de trabalho

Ao lado do manuscrito, crie `nonlorem/`:
- `manuscript.txt`: o texto puro.
- `chapters/c001.txt`...: os capítulos, gerados pelo script.
- `story.json`: o catálogo. É a fonte da verdade entre uma sessão e outra.
- `map.html`: o mapa, gerado pelo script.

Para versões e branches ("e se Clara morresse?"), recomende usar git na pasta: cada branch tem o próprio `manuscript.txt` e `story.json`, e a skill roda igual em qualquer uma.

## Fluxo (primeira análise ou revisão)

0. **Pergunte o tipo de análise. Obrigatório, sempre, antes de ler o texto.** Não comece a extrair (nem converta o arquivo) sem a resposta, mesmo que o pedido pareça claro. Mande esta lista numerada e espere:
   ```
   Que tipo de análise você quer?
   1. Geral: continuidade, pontas soltas e contradições de tudo
   2. Personagens: quem são, importância, personalidade, desenvolvimento, relações, referências e curiosidades
   3. Conceitos: o que cada conceito é, como move o livro, impactos e o que o autor quis dizer
   4. Tramas: onde cada trama começa, como se desenrola, quem participa e a relação com os conceitos
   5. Lugares e tempos: cada lugar e época, sua relação com personagens, tramas e conceitos, referências e curiosidades
   ```
   Na mesma mensagem, confirme **o tipo de texto**. Olhe só o nome do arquivo e a primeira página (cabeçalhos INT./EXT. ou CENA, falas centralizadas com o nome em maiúsculas = roteiro; tempos de fala ou "Fulano:" = transcrição; arquivos .lrc ou versos curtos com refrão = letra de música). **Legenda (.srt) pode ser de filme, de episódio de série ou só de uma música:** rode o comando `srt` do passo 1 antes de perguntar, porque ele imprime um palpite por arquivo (duração, falas com ♪, nome tipo `S01E02`); junte a isso o que o texto mostra (diálogo entre várias pessoas = filme/episódio; versos com refrão que volta = música). Letra de música também chega sem legenda nenhuma, como texto colado ou .txt: reconheça pelos versos e pelo refrão. e diga seu palpite, mesmo que pareça óbvio:
   ```
   Tipo de texto: parece um roteiro (cabeçalhos INT./EXT.). Confirma?
   1. Livro  2. Roteiro  3. Transcrição  4. Anotações  5. Letra de música  6. Filme  7. Episódio de série
   ```
   Grave em `form` (`book`, `script`, `transcript`, `notes`, `lyrics`, `film`, `episode`). Isso muda as palavras do mapa (livro/roteiro, capítulo/sequência), então nunca deixe de gravar: sem `form`, o mapa diz "livro". Se o `story.json` anexado já tem `form`, só diga qual é ("Da última vez: Roteiro").
   Grave a resposta do tipo de análise em `focus` (`general`, `characters`, `concepts`, `plots`, `places`). Se o autor anexou um `story.json` com `focus`, pergunte assim mesmo e diga qual foi o da última vez ("Da última vez foi Personagens; mantenho?"). Toda análise inclui a parte Geral (catálogo, alertas, mapa); o foco **acrescenta** profundidade no tipo escolhido, descrita em "Análise focada" abaixo. Na mesma mensagem, faça também a pergunta do passo 5 se for a primeira análise da história, para o autor responder as duas de uma vez.
   Na mesma mensagem, pergunte também **onde o mapa vai ser lido**:
   ```
   Onde você vai abrir o mapa?
   1. Computador  2. Celular (em pé e deitado)
   ```
   Grave em `device` (`desktop`, `mobile`). Os dois se ajustam a qualquer tamanho de tela; `mobile` abre direto no mapa e muda o toque: filtros recolhidos, tocar num fio soma ou tira (não existe Ctrl no celular), áreas de toque maiores, pinça para zoom, painel embaixo em pé e na lateral deitado. Se o `story.json` anexado já tem `device`, só diga qual é ("Da última vez: Celular").

1. **Texto puro.** txt/md/fountain servem como estão. srt (legendas): `python3 SKILL_DIR/nonlorem.py srt arquivo.srt --out nonlorem/manuscript.txt` tira números, tempos e tags, junta cada fala numa linha, deixa uma linha em branco nas pausas longas (3 s ou mais), boas candidatas a quebra de sequência, e imprime o palpite de tipo (passo 0). Vários episódios de uma temporada: passe todos, na ordem (`ep1.srt ep2.srt ...`); cada um vira um capítulo `# nome-do-arquivo`, que você pode renomear para o título do episódio. lrc (letras de música sincronizadas): `python3 SKILL_DIR/nonlorem.py lrc faixa1.lrc faixa2.lrc --out nonlorem/manuscript.txt`, com as faixas na ordem do álbum; tira tempos e metadados, repete o refrão onde ele toca, separa estrofes com linha em branco e abre cada música com `# Título` (do `[ti:]` ou do nome do arquivo). Letra sem tempos (txt) serve como está: ponha `# Título` antes de cada música. Numa música só, insira `# Parte N` (en: `# Part N`) a cada bloco de estrofes que muda a cena ou o tempo. Como extrair uma letra está em "Letra de música" (Regras). docx: `pandoc -t plain` ou leia com suas ferramentas. pdf: `pdftotext -layout` ou leia com suas ferramentas. fdx é XML: extraia os `<Text>`. Salve em `nonlorem/manuscript.txt`. Se o texto não tiver títulos de capítulo (roteiros, transcrições), insira linhas `# Sequência N` (em inglês, `# Sequence N`; em anotações, `# Seção N` / `# Section N`) nas quebras naturais.
   - **Tire o que não é história:** folha de rosto, ficha catalográfica, dedicatória, sumário e índice remissivo. As linhas do sumário parecem títulos e virariam capítulos falsos. Notas, prefácios e introduções ficam.
   - **Sumário ou índice, se houver, servem de conferência** (não são obrigatórios): guarde a lista de capítulos deles antes de removê-los. Depois do passo 2, compare com os capítulos que o split achou; se ele juntou, separou ou perdeu algum, corrija os títulos no `manuscript.txt` (linha `# Título` no início do capítulo) e rode o split de novo. Sem sumário, siga com o que o split achar.
   - Se o autor anexou um `story.json` de uma análise anterior, copie para `nonlorem/story.json` antes do passo 2: você parte dele em vez de começar do zero.
2. **Dividir e ver o que mudou:**
   `python3 SKILL_DIR/nonlorem.py split nonlorem/manuscript.txt --out nonlorem/chapters --story nonlorem/story.json`
   Cada capítulo sai como `igual (id)` ou `novo/alterado`, e capítulos sumidos aparecem como `removido ou alterado`. Na primeira vez, tudo é novo.
3. **Extrair, capítulo por capítulo, só os novos ou alterados.** Leia cada `chapters/cNNN.txt` e atualize `story.json`:
   - Capítulo alterado: apague as cenas dele e tudo que apontava para elas (atributos, objetos, promessas), e extraia de novo.
   - Capítulo igual com outro número: só atualize `order`.
   - **Salve `story.json` depois de cada capítulo**, porque romances inteiros não cabem numa ida só.
   - Reaproveite ids que já existem (mesma pessoa = mesmo id). Nunca altere itens com `"confirmed": true`: o autor os corrigiu à mão.
   - **Cenas, regra fixa** (para duas análises do mesmo texto darem o mesmo mapa):
     - Ficção, roteiro, transcrição: cena nova **só** quando (a) muda o lugar, (b) o tempo salta (corte, elipse, flashback) ou (c) entra ou sai alguém que muda a conversa. Um separador visual (`***`, linha em branco dupla marcada, subtítulo) também abre cena. Diálogo contínuo no mesmo lugar é uma cena só, mesmo que longo.
     - Não ficção (ensaio, tratado, manual): uma cena por subtítulo ou seção numerada do capítulo; sem subtítulos, uma cena por bloco de argumento (uma ideia central), no máximo 4 por capítulo.
     - Capítulo curto sem divisão (nota, prefácio, epígrafe longa): 1 cena.
     - Na dúvida, **não** divida.
4. **Laço por fio (a parte da IA).** Para cada trama e cada personagem `main`/`secondary`, junte as cenas dele em ordem narrativa (releia os trechos se precisar) e procure o que o script não vê: repetições (a mesma cena, explicação ou ideia contada duas vezes sem acrescentar nada; em não ficção é o problema mais comum, então percorra também cada conceito), motivações que não fecham, fatos que se contradizem por sentido, viradas sem preparo, cada regra de `rules`, e, se houver `ending`, tudo que impede a história de chegar a esse final. Em cada fio que percorreu, grave em `note` uma ou duas frases para o autor: o que você verificou e o que concluiu, mesmo quando está tudo certo (ex.: "Arco completo do Capítulo 1 ao 12; a motivação se sustenta, só a virada do Capítulo 5 chega sem preparo."). Aparece na página "Roteiro da análise". Substitua **todas** as entradas antigas de `issues` pelas novas. Cada alerta pode ter até 3 `suggestions` curtas, a menos que o autor peça para não sugerir. Não reescreva o texto do autor, a não ser que ele peça.
5. **Na primeira análise de uma história, pergunte uma vez** (junto com a pergunta do passo 0) quais tipos o mapa deve mostrar ao abrir, numa lista numerada: `1. Personagens  2. Tramas  3. Lugares  4. Todos` (em não ficção, acrescente `Conceitos` e `Citações`). O autor responde com números (ex.: "1 2") ou "todos". Grave em `view.types` (`char`, `plot`, `place`, `idea`, `cite`). Não pergunte de novo nas revisões; no mapa ele liga e desliga os tipos e escolhe fios específicos.
6. **Conferência final, antes de desenhar.** Reavalie cada item que você encontrou, um por um, voltando ao trecho do texto:
   - **Capítulos e cenas:** a divisão segue a regra do passo 3; o resumo de cada cena descreve o que acontece nela.
   - **Personagens, tramas e lugares:** cada um existe no texto com esse nome; não há duplicados (apelido virando outra pessoa); cada um está nas cenas certas, sem faltar nem sobrar; `role`/`kind` batem com o texto (quem só é citado e nunca age em cena vira `cited`, não personagem); lugares cumprem a regra de 2 ou mais cenas; cada `about` não entrega nada do que vem depois.
   - **Objetos e promessas:** onde aparecem e se foram resolvidos, conferido no texto.
   - **Alertas:** releia os trechos citados e confirme que o problema existe mesmo. Apague o que foi leitura apressada (ex.: a mudança tem explicação mais adiante) e ajuste a gravidade.
   Corrija o `story.json` antes de seguir. Se não der para confirmar algo, deixe de fora em vez de chutar.
   **Desenhar:** `python3 SKILL_DIR/nonlorem.py render nonlorem/story.json`
   Se ele acusar `story.json inválido`, corrija as referências e rode de novo. Ele imprime os alertas (os seus e os das checagens) e grava `map.html`.
   Antes de desenhar, registre em `analysis` o roteiro do que você fez, um passo por item, para o autor ver no botão "Roteiro da análise" do mapa: **Texto** (formato, como converteu, o que removeu), **Capítulos** (quantos o split achou, se havia sumário e se bateu), **Cenas** (qual regra usou e quantas cenas deu), **Foco** (o tipo de análise escolhido e o que ele acrescentou), **Tipos** (o que o mapa mostra ao abrir), **Catálogo** (quantos personagens, tramas, lugares, e o que ficou de fora e por quê), **Revisão** (capítulos reanalisados e reaproveitados, se partiu de um `story.json` anterior), **Conferência** (o que a conferência final corrigiu ou removeu; diga "nada a corrigir" se for o caso) e **Alertas** (quantos são seus e quantos das checagens). Frases curtas, sem ids.
7. **Relatório curto:** quantos capítulos foram (re)analisados, os alertas mais graves, o que mudou desde a última vez (o render imprime "desde DATA: N alerta(s) novo(s), M resolvido(s)" quando há versão anterior), e entregue o `map.html` gerado pelo script como arquivo para baixar. Sempre arquivo, nunca artifact: não recrie nem copie o HTML num artifact, porque ele seria reescrito à mão e pode sair diferente ou cortado. Entregue também o `story.json` **depois do render** (ele grava ali a base da próxima comparação) como arquivo para baixar e diga ao autor que, anexando ele na próxima conversa junto com o texto, a análise continua de onde parou em vez de recomeçar. Não cole o JSON.

## Análise focada

O foco escolhido no passo 0 muda **quanto** você escreve sobre um tipo, não o resto do fluxo. Depois do passo 4, percorra cada item do tipo escolhido e preencha `deep` com seções curtas (`topic` = título da seção, `text` = 2 a 5 frases). Use os tópicos abaixo que fizerem sentido para aquele item; pule o que o livro não sustenta em vez de encher. Em `focus_notes`, escreva de 2 a 4 seções de visão de conjunto (ex.: "O que os conceitos dizem juntos", "Os tempos da história").

- **characters** (todos os `main` e `secondary`, e os `cited` mais importantes): Quem é · Importância para o livro · Personalidade (segundo o livro e, se houver, a tradição literária) · Desenvolvimento ao longo do livro (cite capítulos) · Relações (com outros personagens e com os conceitos e tramas) · O que representa · Referências externas · Curiosidades.
- **concepts**: O que é · Como move o livro (onde aparece e o que muda) · Impactos (no argumento, nos personagens, nas tramas) · O que o autor quis dizer · O que representa · Referências externas.
- **plots**: Onde começa · Como se desenrola (os passos, por capítulo) · Quem participa e com que papel · Relação com os conceitos · Como termina (ou por que fica em aberto).
- **places** (`locations`, e os tempos em `focus_notes`): O que é o lugar (ou a época) · Relação com personagens, tramas e conceitos · Referências externas · Curiosidades. Para os tempos (épocas, períodos, a data em que a história se passa, a época do autor), escreva uma seção de `focus_notes` por período, citando os capítulos.
- **general**: sem `deep`; o `about` de cada item basta.

Regras do dossiê:
- **Referências externas e curiosidades** vêm do seu conhecimento geral, não do livro: comece o texto com "Fora do texto:" (em inglês, "Outside the text:") e escreva só o que tem certeza (autor, época, fonte histórica, tradução). Na dúvida, deixe de fora. Nunca invente datas, citações ou fontes.
- Diferente de `about`, o dossiê pode contar o livro inteiro; o mapa o esconde quando o leitor escolhe "Li até".
- Sem ids nem termos internos, no idioma da história, como em `note`.

## Pedidos do autor

- **Definir ou mudar o final:** grave em `ending` (texto livre) e refaça os passos 4 e 6. O efeito dominó são os alertas `ending`.
- **Correção manual** ("a doutora e Ana são a mesma pessoa", "Clara não some, ela viaja"): edite `story.json` (junte ids, marque `exit`, etc.), ponha `"confirmed": true` no item e **verifique a mudança**: refaça o passo 4 para os fios afetados e o passo 6, e diga se a correção resolveu o alerta ou criou outro.
- **Nova regra** ("todo flashback precisa de data"): acrescente em `rules` e refaça os passos 4 e 6.

## story.json

Exemplo completo e válido em `SKILL_DIR/example/story.json`. Ids são slugs curtos e estáveis, únicos entre personagens, tramas e lugares (os três viram fios no mapa). Ids de cena curtos e por capítulo: `c3s2` = capítulo 3, cena 2.

```
title, language ("pt" | "en"), form (book|script|transcript|notes|lyrics|film|episode, passo 0), device (desktop|mobile, passo 0), ending (texto | null)
chapters:   [{id, order, title, hash, words}]   hash e words = o que o split imprimiu
locations:  [{id, name}]
characters: [{id, name, aliases[], role: main|secondary|minor|cited, kind?: person|animal|creature|group, exit?: scene_id, confirmed?, note?, about?,
              attributes: [{key, value, scene, change?: true}]}]
plots:      [{id, name, status: open|resolved, resolved_in?: scene_id, note?, about?}]   note = o que você observou no fio (passo 4)
concepts:   [{id, name, about?, note?, deep?}]    não ficção: as ideias centrais do livro (ver regras)
focus:      general|characters|concepts|plots|places   o tipo de análise (passo 0)
focus_notes: [{topic, text}]                     visão de conjunto do foco (ver "Análise focada")
objects:    [{id, name, introduced: scene_id, used_in: [scene_id]}]
promises:   [{id, text, opened: scene_id, resolved: scene_id | null}]
scenes:     [{id, chapter, order, time, time_label, location, characters[], plots[], concepts[], summary}]
rules:      [{name, text}]
issues:     [{type, severity: high|medium|low, text, scenes[], threads[], suggestions[]}]   só os seus (IA)
view:       {types: [char|plot|place|cite|idea]}   idea = conceitos            o que o mapa mostra ao abrir (passo 5)
last_render: escrito pelo script a cada render (base para "o que mudou"); não edite nem apague
(personagens, tramas, lugares e conceitos aceitam também `deep: [{topic, text}]`, o dossiê da análise focada)
analysis:   [{step, detail}]                      o roteiro da análise (fim do passo 6); com os `note` e as cenas, vira a página "Roteiro da análise" do mapa
```

Regras que alimentam as checagens automáticas:
- `scene.order` é a ordem dentro do capítulo. `scene.time` é um número na **cronologia interna** da história (flashback = número menor). Use o **mesmo** `time` só para cenas no mesmo instante: o script acusa personagem em dois lugares no mesmo `time`. Sem informação de tempo, omita `time`.
- `attributes` registra fatos físicos e fixos (olhos, idade, profissão, cicatriz) e a cena onde aparecem. Valores diferentes para a mesma chave viram contradição, a menos que a mudança seja proposital (`"change": true`).
- `exit` marca a saída de cena intencional (morte, partida). Sem ela, personagem `main`/`secondary` que some antes dos últimos 25% das cenas gera alerta. Use `minor` para figurantes.
- `cited` é para quem só é **mencionado ou citado** e não age na história: autores e autoridades invocados (Cícero, Aristóteles), figuras históricas lembradas, alguém de quem se fala mas que nunca entra em cena. Ponha o id nas cenas onde é citado. O mapa os mostra numa categoria própria, "Citações", e as checagens de personagem os ignoram. Na dúvida, pergunte-se: ele faz ou fala algo **dentro** da cena? Se não, é `cited`.
- **Letra de música (`form: lyrics`).** A música também tem trama, e o mapa a desenha:
  - **Cenas** = estrofes ou blocos que mudam de lugar, tempo ou situação (o refrão que volta igual entra na cena onde toca, sem cena própria). Em `summary`, conte o que acontece, não cite o verso.
  - **Atores** = `characters`: o eu lírico (quem canta; `name` como a letra o deixa ver, ex.: "Eu lírico (o amante abandonado)"), o "você" a quem ele fala e quem age na história cantada. Use `about` para dizer quem é cada um.
  - **Trama** = `plots`: o que acontece ou muda entre eles (o abandono, a volta, a vingança), com `status` e `resolved_in` como num livro. O refrão que reaparece costuma ser uma `promise` ou o centro de uma trama.
  - **Referências** = `cited`: tudo que a letra evoca sem pôr em cena, não só pessoas: outras músicas e artistas, livros, filmes, mitos e figuras bíblicas, fatos históricos, lugares lembrados uma vez, marcas e gírias de época. Use `kind` (`person`, `work`, `place`, `event`, `myth`) e em `about` explique a referência e por que ela importa ali ("Ícaro, do mito grego: quem voou perto demais do sol; aqui, o amor que arriscou demais"). Na letra, o mapa chama essa categoria de "Referências".
  - Imagens e símbolos que voltam (a chuva, o trem) vão em `concepts`; `locations` seguem a regra de 2 cenas ou mais. Num álbum, cada faixa é um capítulo, e os fios atravessam as faixas (álbum conceitual).
  - Em filme e episódio (`film`, `episode`), a legenda só traz falas: deduza lugares e quem está em cena pelo diálogo e, na dúvida, deixe sem `location`.
- `about` (personagens, tramas, lugares, conceitos): uma frase **sem spoiler** dizendo quem é ou o que é, como na primeira vez que o leitor encontra. Para `cited`, diga quem é a figura e por que é citada ali ("Orador romano, citado sobre a guerra justa"). Alimenta a ficha e o Glossário do mapa. `note` é outra coisa: o que a sua análise concluiu, e pode revelar o resto do livro.
- `concepts`, em não ficção (ensaio, tratado, manual): as ideias que o livro define e retoma (no *A Arte da Guerra*: engano, terreno, espiões). Marque em `scene.concepts` as cenas onde a ideia é **desenvolvida**, não só nomeada de passagem. Conceito não substitui trama: em não ficção, **trama** é uma linha de argumento ou um caso que atravessa capítulos e chega (ou não) a uma conclusão, como "por que a guerra deve ser breve" ou "a disputa entre o general e o soberano"; **conceito** é uma ideia que o livro define e reutiliza. Um tratado costuma ter as duas: registre as linhas de argumento em `plots` (com `status` e `resolved_in`) e as ideias em `concepts`. Ids únicos junto com personagens, tramas e lugares.
- `objects` só para objetos com peso narrativo (arma de Tchekhov), não para todo objeto citado.
- `locations` só para lugares com nome ou papel claro que aparecem em **2 cenas ou mais**. Lugar citado uma vez fica no `summary` e a cena vai sem `location`. Em não ficção, quase sempre não há lugares.
- `promises` são perguntas e promessas que a história cria para o leitor.
- Em cada issue, `scenes` são os **pontos de conflito** (as cenas que se contradizem, ex.: onde o fato é dito e onde é negado) e `threads` são os ids dos personagens/tramas/lugares envolvidos. O mapa marca o alerta nesses fios, nessas cenas, e liga os pontos. Sem os dois, o alerta não aparece no mapa.
- `type` de issue: `contradiction`, `motivation`, `structure`, `repetition`, `rule`, `ending` (o mapa traduz esses nomes).
- `text` de issue: escreva para quem nunca viu o catálogo. Diga o que o texto afirma num ponto, o que afirma no outro e por que não fecha, citando capítulos pelo título. Ex.: "No Capítulo 2, Ana tem olhos azuis; no Capítulo 9, castanhos. Nada explica a mudança." Nunca cite ids nem termos internos: `c3` pode ser o "Capítulo 2" quando o livro tem introdução. Vale para `chapters.title` (use o título como está no livro), `scenes.summary`, `text` e `suggestions`; o `render` recusa o arquivo se achar um id de capítulo ou cena nesses textos.
- Se a história não tem cronologia interna (ensaio, tratado, poesia), omita `time`: o botão Cronologia fica desativado.
- Escreva `text`, `summary` e `suggestions` no idioma da história.
