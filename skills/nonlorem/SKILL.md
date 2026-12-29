---
name: nonlorem
description: "NonLorem, assistente de continuidade para histórias. Lê um livro, roteiro, transcrição, legenda de filme ou série, letra de música ou anotações, cataloga personagens, tramas, objetos e promessas, desenha um mapa de fios (visão narrativa e cronológica) e aponta pontas soltas, contradições e o que impede o final planejado. Refaz o mapa só com os capítulos alterados após revisões. Use quando o usuário pedir para mapear, analisar continuidade, achar furos de roteiro ou pontas soltas, atualizar o mapa da história, definir o final, ou falar em NonLorem. Also triggers in English: story map, plot holes, loose ends, continuity check, song lyrics, subtitles."
---

# NonLorem

Você transforma uma história num catálogo estruturado (`story.json`). O script `nonlorem.py` (nesta pasta, só biblioteca padrão do Python) faz o trabalho determinístico: divide capítulos, detecta o que mudou, valida o catálogo, roda as checagens e desenha `map.html`. Você faz só o que exige leitura: extrair e julgar.

Rode o script com `python3` (no Windows, `py`). `SKILL_DIR` é a pasta deste arquivo. Se não souber o caminho, ache pelo nome do script: `dirname "$(find / -name nonlorem.py -not -path '*/proc/*' 2>/dev/null | head -1)"`.

Formatos aceitos: txt, md, fountain, srt, lrc (letras de música), epub, docx, pdf, fdx (ver passo 1). Para responder perguntas sobre a skill, não precisa rodar nada.

## Pasta de trabalho

Ao lado do manuscrito, crie `nonlorem/`:
- `manuscript.txt`: o texto puro.
- `chapters/c001.txt`...: os capítulos, gerados pelo script.
- `story.json`: o catálogo. É a fonte da verdade entre uma sessão e outra.
- `map.html`: o mapa, gerado pelo script.

Para versões e branches ("e se Clara morresse?"), recomende usar git na pasta: cada branch tem o próprio `manuscript.txt` e `story.json`, e a skill roda igual em qualquer uma.

## Fluxo (primeira análise ou revisão)

0. **Perguntas antes da análise. Obrigatório, sempre, antes de ler o texto.** Não comece a extrair (nem converta o arquivo, exceto o comando `srt` para o palpite da pergunta B) sem a resposta, mesmo que o pedido pareça claro. Mande **todas as perguntas numa mensagem só** e espere.
   **Códigos obrigatórios:** cada pergunta tem uma letra e cada opção o código letra + número (A1, A2, B1...). Nunca numere as opções só com números: respostas como "1 2" ficam ambíguas entre perguntas. A **última opção** das perguntas A e D é o padrão recomendado; marque o padrão de cada pergunta com "· *padrão*". O autor pode responder só "padrão" para aceitar todos. Se a resposta ficar ambígua (código que não existe, duas opções onde só cabe uma), pergunte de novo só o que ficou em aberto. Use exatamente este formato, trocando o palpite da pergunta B e as opções de D em não ficção:
   **Envie como texto normal (markdown), nunca dentro de bloco de código:** bloco de código vira letra de máquina, não quebra linha e corta no celular. Uma opção por linha, pergunta em negrito, linha em branco entre perguntas. Modelo (copie o conteúdo entre as linhas `---`, sem elas):

   ---

   Responda com os códigos, por exemplo **A6 B6 C1 D5 E1 F1**, ou só **padrão** para aceitar o recomendado em todas.

   **A. Que tipo de análise você quer?**
   - **A1** Geral: continuidade, pontas soltas e contradições de tudo
   - **A2** Personagens: quem são, importância, personalidade, desenvolvimento, relações, referências e curiosidades
   - **A3** Conceitos: o que cada conceito é, como move o livro, impactos e o que o autor quis dizer
   - **A4** Tramas: onde cada trama começa, como se desenrola, quem participa e a relação com os conceitos
   - **A5** Lugares e tempos: cada lugar e época, sua relação com personagens, tramas e conceitos, referências e curiosidades
   - **A6** Padrão: o geral, com profundidade em personagens e tramas · *padrão*

   **B. Tipo de texto:** parece um filme (legenda de 2 h, diálogo entre várias pessoas). Confirma?
   - **B1** Livro
   - **B2** Roteiro
   - **B3** Transcrição
   - **B4** Anotações
   - **B5** Letra de música
   - **B6** Filme · *padrão (o palpite)*
   - **B7** Episódio de série

   **C. Onde você vai abrir o mapa?**
   - **C1** Computador · *padrão*
   - **C2** Celular (em pé e deitado)

   **D. O que o mapa mostra ao abrir?** (pode escolher mais de um)
   - **D1** Personagens
   - **D2** Tramas
   - **D3** Lugares
   - **D4** Todos
   - **D5** Personagens e tramas · *padrão*

   **E. Idioma do mapa?** (pode escolher mais de um; o primeiro é o principal)
   - **E1** Português · *padrão (idioma do texto)*
   - **E2** English
   - **E3** Outro: diga qual

   **F. Imagens no painel de personagens, lugares, citações, objetos e conceitos?**
   - **F1** Sim: imagem de referência ou, se não achar, desenho a lápis · *padrão*
   - **F2** Só desenhos a lápis
   - **F3** Sem imagens

   ---

   O `· *padrão*` vai na opção recomendada de cada pergunta: em B, no palpite; em E, no idioma do texto.
   - **A → `focus`** (`general`, `characters`, `concepts`, `plots`, `places`, `standard`). Toda análise inclui a parte Geral (catálogo, alertas, mapa); o foco **acrescenta** profundidade, descrita em "Análise focada". Se o `story.json` anexado já tem `focus`, pergunte assim mesmo e diga qual foi o da última vez ("Da última vez: A2 Personagens; mantenho?").
   - **B → `form`** (`book`, `script`, `transcript`, `notes`, `lyrics`, `film`, `episode`). Dê o palpite olhando só o nome do arquivo e a primeira página (cabeçalhos INT./EXT. ou CENA, falas centralizadas com o nome em maiúsculas = roteiro; tempos de fala ou "Fulano:" = transcrição; arquivos .lrc ou versos curtos com refrão = letra de música). **Legenda (.srt) pode ser de filme, de episódio de série ou só de uma música:** rode o comando `srt` do passo 1 antes de perguntar, porque ele imprime um palpite por arquivo (duração, falas com ♪, nome tipo `S01E02`); junte a isso o que o texto mostra (diálogo entre várias pessoas = filme/episódio; versos com refrão que volta = música). Letra de música também chega sem legenda nenhuma, como texto colado ou .txt. O `form` muda as palavras do mapa (livro/roteiro, capítulo/sequência), então nunca deixe de gravar: sem ele, o mapa diz "livro". Se o `story.json` anexado já tem `form`, só diga qual é.
   - **C → `device`** (`desktop`, `mobile`). Os dois se ajustam a qualquer tamanho de tela; `mobile` abre direto no mapa e muda o toque: filtros e alertas recolhidos, só um tipo de fio ligado, tocar num fio soma ou tira (não existe Ctrl no celular), áreas de toque maiores, pinça para zoom, painel embaixo em pé e na lateral deitado.
   - **D → `view.types`** (`char`, `plot`, `place`, `idea`, `cite`; D5 = `["char", "plot"]`). Em não ficção, troque as opções por D1 Conceitos, D2 Citações, D3 Personagens, D4 Todos, D5 Conceitos e citações (padrão), no mesmo formato de lista. Só na primeira análise de uma história; nas revisões, pule D.
   - **E → `language` e `languages`.** O primeiro idioma é o principal: grave em `language` e escreva todo o catálogo nele. Mais de um: grave a lista em `languages` (o principal primeiro) e faça a tradução do passo 7b; o mapa ganha um seletor de idioma junto com os filtros. Botões e menus do mapa existem em português e inglês; outro idioma traduz o conteúdo e usa os menus em inglês.
   - **F → `images`** (`web`, `sketch`, `none`); as imagens entram no passo 7c.
   - Com um `story.json` anexado, as respostas anteriores viram o padrão de cada pergunta ("C1 (da última vez)").

1. **Texto puro.** txt/md/fountain servem como estão. srt (legendas): `python3 SKILL_DIR/nonlorem.py srt arquivo.srt --out nonlorem/manuscript.txt` tira números, tempos e tags, junta cada fala numa linha, deixa uma linha em branco nas pausas longas (3 s ou mais), boas candidatas a quebra de sequência, e imprime o palpite de tipo (passo 0). Vários episódios de uma temporada: passe todos, na ordem (`ep1.srt ep2.srt ...`); cada um vira um capítulo `# nome-do-arquivo`, que você pode renomear para o título do episódio. lrc (letras de música sincronizadas): `python3 SKILL_DIR/nonlorem.py lrc faixa1.lrc faixa2.lrc --out nonlorem/manuscript.txt`, com as faixas na ordem do álbum; tira tempos e metadados, repete o refrão onde ele toca, separa estrofes com linha em branco e abre cada música com `# Título` (do `[ti:]` ou do nome do arquivo). Letra sem tempos (txt) serve como está: ponha `# Título` antes de cada música. Numa música só, insira `# Parte N` (en: `# Part N`) a cada bloco de estrofes que muda a cena ou o tempo. Como extrair uma letra está em "Letra de música" (Regras). docx: `pandoc -t plain` ou leia com suas ferramentas. pdf: `pdftotext -layout` ou leia com suas ferramentas. fdx é XML: extraia os `<Text>`. Salve em `nonlorem/manuscript.txt`. Se o texto não tiver títulos de capítulo (roteiros, transcrições), insira linhas `# Sequência N` (em inglês, `# Sequence N`; em anotações, `# Seção N` / `# Section N`) nas quebras naturais.
   - **epub** (livro sem DRM): `python3 SKILL_DIR/nonlorem.py epub livro.epub --out nonlorem/manuscript.txt` converte na ordem de leitura, um `# título` por capítulo, e descarta capa e sumário de navegação. Notas de rodapé e imagens ficam de fora; epub com DRM não abre, peça outro formato.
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
5. **Tipos ao abrir:** já perguntado em D, no passo 0. Grave em `view.types`; no mapa o autor liga e desliga os tipos e escolhe fios específicos.
6. **Conferência final, antes de desenhar.** Reavalie cada item que você encontrou, um por um, voltando ao trecho do texto:
   - **Capítulos e cenas:** a divisão segue a regra do passo 3; o resumo de cada cena descreve o que acontece nela.
   - **Personagens, tramas e lugares:** cada um existe no texto com esse nome; não há duplicados (apelido virando outra pessoa); cada um está nas cenas certas, sem faltar nem sobrar; `role`/`kind` batem com o texto (quem só é citado e nunca age em cena vira `cited`, não personagem); lugares cumprem a regra de 2 ou mais cenas; cada `about` não entrega nada do que vem depois.
   - **Objetos e promessas:** onde aparecem e se foram resolvidos, conferido no texto.
   - **Alertas:** releia os trechos citados e confirme que o problema existe mesmo. Apague o que foi leitura apressada (ex.: a mudança tem explicação mais adiante) e ajuste a gravidade.
   Corrija o `story.json` antes de seguir. Se não der para confirmar algo, deixe de fora em vez de chutar.
   **Desenhar:** `python3 SKILL_DIR/nonlorem.py render nonlorem/story.json`
   Se ele acusar `story.json inválido`, corrija as referências e rode de novo. Ele imprime os alertas (os seus e os das checagens) e grava `map.html`.
   Antes de desenhar, registre em `analysis` o roteiro do que você fez, um passo por item, para o autor ver no botão "Roteiro da análise" do mapa: **Texto** (formato, como converteu, o que removeu), **Capítulos** (quantos o split achou, se havia sumário e se bateu), **Cenas** (qual regra usou e quantas cenas deu), **Foco** (o tipo de análise escolhido e o que ele acrescentou), **Tipos** (o que o mapa mostra ao abrir), **Catálogo** (quantos personagens, tramas, lugares, e o que ficou de fora e por quê), **Revisão** (capítulos reanalisados e reaproveitados, se partiu de um `story.json` anterior), **Conferência** (o que a conferência final corrigiu ou removeu; diga "nada a corrigir" se for o caso), **Verificação** (passo 7: quantos alertas o verificador confirmou, derrubou e o que mudou no catálogo) e **Alertas** (quantos são seus e quantos das checagens). Frases curtas, sem ids.
7. **Verificação independente dos alertas. Obrigatória, sempre, depois do primeiro render.** Quem achou um problema tende a confirmá-lo; por isso a última palavra é de um verificador que não participou da extração e que tenta **derrubar** cada alerta. Verifique **todos** os alertas que o render imprimiu: os seus (`[.../ai]`) e os das checagens automáticas (`[.../check]`). Os automáticos saem do catálogo, então um alerta errado ali quase sempre é um dado errado no `story.json`: trama marcada `open` que o texto resolve, promessa sem `resolved`, objeto sem `used_in`, personagem sem `exit`, cena faltando num fio.
   - **Quem verifica:** se o ambiente permite criar subagentes (ferramenta Agent/Task), crie **um** subagente novo, sem o contexto desta conversa, com o pedido abaixo. Sem subagentes, faça você mesmo, como etapa separada: releia cada trecho do zero, como se não tivesse escrito o alerta.
   - **Pedido ao verificador** (preencha os caminhos e cole a lista de alertas do render):
     ```
     Você verifica alertas de continuidade de uma história. Seu trabalho é tentar provar que cada alerta está ERRADO.
     Texto: <pasta>/nonlorem/chapters/ (um arquivo por capítulo). Catálogo: <pasta>/nonlorem/story.json (só leitura).
     Para cada alerta: leia os capítulos citados e também os seguintes até o fim da história (a resposta costuma vir depois),
     e responda numa linha: N | CONFIRMADO ou DERRUBADO | trecho curto do texto que prova | correção no catálogo, se houver
     (ex.: trama "o plano de Doom" resolvida na Sequência 25, cena 1: status resolved, resolved_in = essa cena).
     Se não tiver certeza, não use DERRUBADO: escreva INCERTO e diga o que falta. Não edite arquivos.
     ```
   - **Aplique o veredito você mesmo** (só um escreve no `story.json`): DERRUBADO de alerta automático = corrija o dado (`status`/`resolved_in`, `resolved`, `used_in`, `exit`, cenas do fio); DERRUBADO de alerta seu = apague-o de `issues`; INCERTO = mantenha o alerta (se for seu, baixe para `low` e diga no `text` o que não deu para confirmar). Nunca apague um alerta automático sem corrigir o dado que o gera: ele voltaria no próximo render.
   - Rode o `render` de novo e confira que os derrubados sumiram. Se a correção gerou alerta novo, verifique só os novos. Registre o resultado em **Verificação** no `analysis` e rode o `render` uma última vez.
7b. **Tradução (só se `languages` tiver mais de um idioma), depois da verificação.** Para cada idioma extra, escreva `translations.<código>` com o texto traduzido, sem tocar em ids nem referências. Itens com id vão num objeto por id, só com os campos de texto; listas sem id (`issues`, `analysis`, `rules`, `focus_notes`) vão numa lista na **mesma ordem**, só com os campos de texto:
   ```
   "translations": {"en": {
     "title": "...", "ending": "...",
     "chapters":   {"c1": {"title": "..."}},
     "scenes":     {"c1s1": {"summary": "...", "time_label": "..."}},
     "characters": {"ana": {"name": "...", "about": "...", "note": "...", "deep": [...], "attributes": [... mesma lista, valores traduzidos ...]}},
     "plots": {...}, "locations": {...}, "concepts": {...}, "objects": {"id": {"name": "..."}}, "promises": {"id": {"text": "..."}},
     "issues":   [{"text": "...", "suggestions": ["..."]}, ...],
     "analysis": [{"step": "...", "detail": "..."}, ...],
     "rules": [...], "focus_notes": [...]
   }}
   ```
   Traduza tudo que o leitor vê; o que faltar aparece no idioma principal. Os alertas automáticos saem traduzidos sozinhos (em português e inglês). Nas revisões, atualize só a tradução do que mudou. Rode o `render`: ele valida cada idioma e acusa referência quebrada como `[en] ...`.
7c. **Imagens (se `images` for `web` ou `sketch`).** Uma imagem pequena, em formato 3x4, para cada personagem `main`/`secondary` e cada `cited` importante, cada lugar, objeto e conceito. Ela só aparece no painel quando o item é selecionado.
   - **`web` (o padrão): primeiro a internet, desenho só se não achar.** Use a busca na web (e a leitura de páginas, se houver) para cada personagem `main`/`secondary` antes de pensar em desenho; depois os lugares, objetos, conceitos e `cited` importantes. Não precisa ser da obra: serve uma referência histórica, de outra obra ou do mundo real que mostre o que era.
     - **Onde buscar:** Wikimedia Commons e Wikipedia, que têm licença livre e endereços estáveis (busque `site:commons.wikimedia.org <nome>` ou abra o artigo da Wikipedia e pegue a imagem do topo). Grave em `image` o endereço da miniatura pelo nome do arquivo: `https://commons.wikimedia.org/wiki/Special:FilePath/<Nome_do_arquivo.jpg>?width=240` (funciona com qualquer arquivo do Commons, sem precisar baixar). Outro site só com endereço `https://` direto da imagem (termina em .jpg/.png/.webp), nunca o da página.
     - **Personagem vivido por ator ou de franquia:** na ordem, (1) foto do ator caracterizado no papel no Commons (filmagens, estreias, painéis de convenção); (2) foto de cosplay do personagem no Commons (`site:commons.wikimedia.org <personagem> cosplay`), que mostra o visual sem copiar a arte da obra; (3) foto do ator no Commons, em evento público. Pôster, fotograma e arte oficial não: não têm licença livre.
     - **Crédito sempre:** `image_credit` com a fonte, o autor e a licença do arquivo ("Gage Skidmore, Wikimedia Commons, CC BY-SA 3.0"); aparece embaixo da imagem no painel.
     - Se der para baixar a imagem no seu ambiente, você pode embuti-la com o comando `pics` (até 1,5 MB), porque links morrem; senão, o endereço basta. Se a busca não estiver disponível, diga isso no relatório e caia no desenho abaixo.
   - **`sketch`** (ou quando não achar imagem): escreva em `sketch` um SVG que pareça um **estudo a lápis fiel** em papel amarelado e antigo, feito por quem desenha bem: quem conhece o item tem de reconhecê-lo **sem ler o nome**. Rabisco genérico (boneco de palitos, um círculo com dois pontos, uma torre qualquer) não serve: nesse caso, refaça ou deixe sem imagem.
     - **Fonte do desenho:** o que o texto diz do item (idade, rosto, cabelo, roupa, objetos que carrega, marcas). Antes de desenhar, anote para você 3 a 5 traços que distinguem o item dos outros do catálogo (ex.: o vilão = máscara de metal com fendas, capuz, capa longa, armadura com rebites) e garanta que cada um aparece.
     - **Personagens de franquias e pessoas reais:** quando o personagem pertence a uma obra protegida (quadrinhos, filmes, séries, games) ou é vivido por um ator real, desenhe uma **interpretação sua** a partir dessa descrição do papel, nunca uma cópia do visual oficial (logotipo, uniforme característico, arte da obra) nem o rosto do ator. Se mesmo assim você não puder desenhar, não pare nem deixe o mapa sem rostos: siga sem a imagem desse item e, no relatório, ofereça o caminho do autor: ele envia uma imagem por item, com o nome ou id no nome do arquivo (`Thor.jpg`), e você roda `python3 SKILL_DIR/nonlorem.py pics nonlorem/story.json Thor.jpg Doom.png ...` (ou a pasta) e depois o `render`. O comando embute cada imagem no `story.json`, ignora maiúsculas e acentos no nome e avisa os arquivos que não casaram com nenhum item.
     - **Composição:** personagem = busto de três quartos ou de frente (cabeça e ombros, cabeça ocupando um terço da altura), proporções de rosto corretas (olhos na metade da cabeça, nariz e boca na posição certa); lugar = vista que o identifica, com horizonte e perspectiva; objeto = o objeto inteiro, em leve perspectiva, com o detalhe que o torna único; conceito = o símbolo ou cena que melhor o representa.
     - **Traço de lápis:** `viewBox="0 0 90 120"`, fundo `<rect width="90" height="120" fill="#efe2bf"/>`, traços `#5a4a3a`, `fill="none"`, `stroke-linecap="round"`. Contorno principal com 1 a 1,4; detalhes internos (olhos, cabelo, dobras de roupa, texturas) com 0,4 a 0,8; sombras em **hachura** (linhas paralelas curtas, `stroke-opacity` 0,35 a 0,6) no lado oposto à luz. Curvas com `path` (comandos C/Q), não só retas; um ou outro traço repassado de leve, como lápis de verdade. Em geral 40 a 150 traços. Sem texto e sem cor.
     - **Textura opcional** (dá o tremido do grafite): `<defs><filter id="p"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2"/><feDisplacementMap in="SourceGraphic" scale="1.2"/></filter></defs>` e `filter="url(#p)"` no `<g>` dos traços.
     - **Confira antes de gravar:** se puder ver imagens (converter o SVG para PNG com uma ferramenta disponível, ou abrir no navegador), olhe o resultado; senão, releia o SVG e descreva para você o que se vê. Se não der para dizer o que é sem o nome, refaça uma vez com mais detalhe; se ainda falhar, deixe o item sem imagem.
     - Só `<svg>`, `<defs>`, `<filter>`, `<feTurbulence>`, `<feDisplacementMap>`, `<rect>`, `<path>`, `<circle>`, `<ellipse>`, `<line>`, `<polyline>`, `<polygon>`, `<g>`: sem script, links ou imagens, até 20 mil caracteres; o render recusa o que fugir disso.
   - Registre em **Imagens** no `analysis` quantas são de referência, quantas são desenhos e quais itens ficaram sem.
8. **Relatório curto:** quantos capítulos foram (re)analisados, os alertas mais graves, quantos alertas a verificação derrubou, o que mudou desde a última vez (o render imprime "desde DATA: N alerta(s) novo(s), M resolvido(s)" quando há versão anterior), e entregue o `map.html` gerado pelo script como arquivo para baixar. Sempre arquivo, nunca artifact: não recrie nem copie o HTML num artifact, porque ele seria reescrito à mão e pode sair diferente ou cortado. Entregue também o `story.json` **depois do render** (ele grava ali a base da próxima comparação) como arquivo para baixar e diga ao autor que, anexando ele na próxima conversa junto com o texto, a análise continua de onde parou em vez de recomeçar. Não cole o JSON.

## Análise focada

O foco escolhido no passo 0 muda **quanto** você escreve sobre um tipo, não o resto do fluxo. Depois do passo 4, percorra cada item do tipo escolhido e preencha `deep` com seções curtas (`topic` = título da seção, `text` = 2 a 5 frases). Use os tópicos abaixo que fizerem sentido para aquele item; pule o que o livro não sustenta em vez de encher. Em `focus_notes`, escreva de 2 a 4 seções de visão de conjunto (ex.: "O que os conceitos dizem juntos", "Os tempos da história").

- **characters** (todos os `main` e `secondary`, e os `cited` mais importantes): Quem é · Importância para o livro · Personalidade (segundo o livro e, se houver, a tradição literária) · Desenvolvimento ao longo do livro (cite capítulos) · Relações (com outros personagens e com os conceitos e tramas) · O que representa · Referências externas · Curiosidades.
- **concepts**: O que é · Como move o livro (onde aparece e o que muda) · Impactos (no argumento, nos personagens, nas tramas) · O que o autor quis dizer · O que representa · Referências externas.
- **plots**: Onde começa · Como se desenrola (os passos, por capítulo) · Quem participa e com que papel · Relação com os conceitos · Como termina (ou por que fica em aberto).
- **places** (`locations`, e os tempos em `focus_notes`): O que é o lugar (ou a época) · Relação com personagens, tramas e conceitos · Referências externas · Curiosidades. Para os tempos (épocas, períodos, a data em que a história se passa, a época do autor), escreva uma seção de `focus_notes` por período, citando os capítulos.
- **standard** (o padrão, A6): os tópicos de **characters** para os personagens `main` e `secondary` e os de **plots** para todas as tramas, em versão curta (2 a 3 frases por tópico); `focus_notes` com 2 seções ("Quem move a história", "Como as tramas se cruzam").
- **general**: sem `deep`; o `about` de cada item basta.

Regras do dossiê:
- **Referências externas e curiosidades** vêm do seu conhecimento geral, não do livro: comece o texto com "Fora do texto:" (em inglês, "Outside the text:") e escreva só o que tem certeza (autor, época, fonte histórica, tradução). Na dúvida, deixe de fora. Nunca invente datas, citações ou fontes.
- Diferente de `about`, o dossiê pode contar o livro inteiro; o mapa o esconde quando o leitor escolhe "Li até".
- Sem ids nem termos internos, no idioma da história, como em `note`.

## Pedidos do autor

- **Definir ou mudar o final:** grave em `ending` (texto livre) e refaça os passos 4 e 6. O efeito dominó são os alertas `ending`.
- **Correção manual** ("a doutora e Ana são a mesma pessoa", "Clara não some, ela viaja"): edite `story.json` (junte ids, marque `exit`, etc.), ponha `"confirmed": true` no item e **verifique a mudança**: refaça o passo 4 para os fios afetados e o passo 6, e diga se a correção resolveu o alerta ou criou outro.
- **Nova regra** ("todo flashback precisa de data"): acrescente em `rules` e refaça os passos 4 e 6.
- **"Esse alerta está errado"** ou **"verifique os alertas"** (de um `story.json` anexado, sem refazer a análise): rode o passo 7 com todos os alertas (ou só os que o autor apontou), aplique o veredito e desenhe de novo. Se o autor explicou o porquê ("o plano de Doom se resolve na última cena"), passe a explicação ao verificador junto com o alerta, mas a correção só entra se o texto confirmar.
- **Imagens enviadas pelo autor** ("aqui estão as fotos", arquivos `Nome.jpg` anexados, com um `story.json` ou na mesma conversa): rode `python3 SKILL_DIR/nonlorem.py pics nonlorem/story.json <arquivos ou pasta>` e o `render`, sem refazer a análise. Arquivo que não casou: pergunte a qual item ele pertence e renomeie para o id.

## story.json

Exemplo completo e válido em `SKILL_DIR/example/story.json`. Ids são slugs curtos e estáveis, únicos entre personagens, tramas e lugares (os três viram fios no mapa). Ids de cena curtos e por capítulo: `c3s2` = capítulo 3, cena 2.

```
title, language ("pt" | "en" | outro código), languages ([principal, extras...], passo 0), translations ({código: sobreposição}, passo 7b), form (book|script|transcript|notes|lyrics|film|episode, passo 0), device (desktop|mobile, passo 0), images (web|sketch|none, passo 0), ending (texto | null)
chapters:   [{id, order, title, hash, words}]   hash e words = o que o split imprimiu
locations:  [{id, name}]
characters: [{id, name, aliases[], role: main|secondary|minor|cited, kind?: person|animal|creature|group, exit?: scene_id, confirmed?, note?, about?,
              attributes: [{key, value, scene, change?: true}]}]
plots:      [{id, name, status: open|resolved, resolved_in?: scene_id, note?, about?}]   note = o que você observou no fio (passo 4)
concepts:   [{id, name, about?, note?, deep?}]    não ficção: as ideias centrais do livro (ver regras)
focus:      general|characters|concepts|plots|places|standard   o tipo de análise (passo 0)
focus_notes: [{topic, text}]                     visão de conjunto do foco (ver "Análise focada")
objects:    [{id, name, introduced: scene_id, used_in: [scene_id]}]
promises:   [{id, text, opened: scene_id, resolved: scene_id | null}]
scenes:     [{id, chapter, order, time, time_label, location, characters[], plots[], concepts[], summary}]
rules:      [{name, text}]
issues:     [{type, severity: high|medium|low, text, scenes[], threads[], suggestions[]}]   só os seus (IA)
view:       {types: [char|plot|place|cite|idea]}   idea = conceitos            o que o mapa mostra ao abrir (passo 5)
last_render: escrito pelo script a cada render (base para "o que mudou"); não edite nem apague
(personagens, tramas, lugares e conceitos aceitam também `deep: [{topic, text}]`, o dossiê da análise focada)
(personagens, lugares, conceitos e objetos aceitam `image` (https:// ou data:image;base64), `sketch` (SVG simples) e `image_credit`, passo 7c)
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
- Escreva `text`, `summary` e `suggestions` no idioma principal (`language`); os outros idiomas vão em `translations` (passo 7b).
