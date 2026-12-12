# 30 Dias Pra Mudar — bíblia da série (2D)

Canal: 30 Dias Pra Mudar (@30diaspramudaroficial). Motor 2D do Mata Adentro + `serie2d_patch.py`.
Um episódio por dia, 40 a 55 s. O público decide o dia seguinte nos comentários (A ou B).

## Premissa
O **Zé** (gordinho, quebrado, sem coragem, mora no 104) recebe mensagem de um número desconhecido, **"B."**.
Ninguém viu a Bia direito: ela aparece como **silhueta contra a luz** (`visual.bia.misterio`, 1 = sombra total).
Ele tem 30 dias pra virar outro cara e descobrir quem ela é. Dia 30 = o encontro e a revelação completa.

## As 5 mecânicas (e por que funcionam)
1. **Mistério da Bia (lacuna de informação).** Curiosidade nasce quando a pessoa percebe que falta uma
   informação específica (Loewenstein, Carnegie Mellon, 1994). Cada episódio revela UM detalhe novo
   (olhos, sorriso, cabelo, roupa, voz, nome) e `misterio` desce devagar: 1.0 → 0.9 → ... → 0 no Dia 30.
   Nunca revele tudo antes do Dia 30. Revelações em `visual.bia.revela`: "olhos", "sorriso" (as outras partes
   o roteiro conta e a silhueta mostra pela forma).
2. **Celular com mensagens da B. (gancho do 1º segundo).** Todo episódio abre com o celular vibrando
   (`celular` com `"quando": 0.15`) e fecha com uma mensagem nova (`"quando": "fim"`). Mensagem curta,
   minúscula, jeito de gente ("vc", "kkk"). Um detalhe novo sobre ela em toda mensagem.
3. **Voto A/B que muda a história.** A escolha do público vira o dia seguinte de verdade e mexe nas barras
   (BIA, FORMA, MORAL, GRANA). Pessoas valorizam mais o que ajudaram a construir (efeito IKEA,
   Norton, Mochon e Ariely, Harvard/Duke/Yale, 2012). Episódio seguinte começa com "Vocês escolheram...".
   De vez em quando o voto é sobre a BIA ("como vocês acham que ela é?") ou o visual do Zé
   (`visual.ze`: camisa, cabelo, óculos): a opção vencedora vira canônica.
4. **Final em aberto (cliffhanger).** Termina sempre com algo pendente (uma mensagem sem resposta, a porta
   do elevador abrindo). Não prometa o que o efeito não garante: a meta-análise de 2025 sobre o efeito
   Zeigarnik mostra que lembrar mais de tarefas interrompidas é inconsistente; o que se confirma é a
   vontade de RETOMAR o que ficou aberto (efeito Ovsiankina). Por isso o gancho é "o que acontece amanhã".
5. **Incerteza prolonga o prazer.** Quando a pessoa não sabe exatamente o que vai acontecer, o bom
   sentimento dura mais (Wilson, Centerbar, Kermer e Gilbert, 2005). Pistas ambíguas sobre a B. > respostas.

## Elenco (papéis do motor)
- `ze` (protagonista; `barriga` 0..1 diminui conforme FORMA sobe: 1.0 no começo, 0.6 no Dia 30)
- `bia` (a B.; `misterio`, `revela`), `tiao` (melhor amigo zoeiro), `cida` (Dona Cida, mãe/vizinha fofoqueira),
  `rafa` (rival bombado da academia), `vizinha`, `amiga`, `sorveteiro`, `personal`, `porteiro`.

## Cenários
`quarto` (do Zé), `predio` (hall + elevador), `rua` (ponto de ônibus), `praca` (sorvete, fonte), `academia`.
Horas: manha, dia, tarde, entardecer, noite. Variar cenário e abertura todo dia.

## Arco
- Dias 1–10: o Zé se vira (academia, grana, primeiras mensagens). Bia: olhos (dia 3–4), sorriso (dia 6–7).
- Dias 11–20: complicações (Rafa, mico público, Dona Cida se metendo, a B. some 1 dia). Cabelo, roupa.
- Dias 21–29: reta final, o Zé muda de verdade. Nome completo, voz.
- Dia 30: encontro. Bia `misterio: 0`, final conforme a barra BIA.

## Tom
Romance + comédia + superação, pra homens e mulheres. O Zé é engraçado e simpático, nunca humilhado pelo peso.
Sem palavrão pesado, sem sexo, sem menores. A Bia é gentil e misteriosa, nunca objeto: ela tem vontade própria.

## Formato do episódio (JSON)
Modelo: `conteudo/01-dia-01-numero-desconhecido.json`. Campos: `"motor": "2d"`, `"formato": "serie"`,
`"estilo": "aquarela"`, `"episodio": "DIA N DE 30"`, `serie` {dia, antes, depois}, `elenco` (prot ze, f, amb, visual),
`celular`, `cenas` (falas + fala, amb, hora, cams). 110 a 140 palavras. Validar com `python coerencia.py <id>`.
Atualizar `state/serie.json` (dia, atributos, bia, visual, historico com o voto).


## Opção C e agradecimento (desde 12/12/2026, pedido do Andre)
- Todo episódio fecha com **A, B ou a sua própria ideia C** nos comentários ("Ou escreve a sua opção C: a mais curtida vira o Dia N+1").
- Quem decide o dia seguinte é o comentário com MAIS CURTIDAS, contando votos A/B e ideias livres. Para contar: abra o vídeo
  em youtube.com/watch?v=<id>, role até os comentários e leia `ytd-comment-thread-renderer`: autor (`#author-text`), texto
  (`#content-text`) e curtidas (`#vote-count-middle`). Cada voto vale 1 + as curtidas dele. Uma ideia C ganha se tiver mais
  peso que A e que B somados separadamente; empate entre A e B fica com a opção mais divertida.
- Ideia C boa vira o episódio mesmo sem voto em A ou B (foi assim no Dia 12, com a ideia do jogo de VR). Ideia que quebra o tom
  da série (sexo, violência, humilhar o Zé, menores) não entra: pega a próxima mais curtida.
- **Agradecimento**: o episódio agradece, numa fala curta do narrador, a pessoa que mais engajou (quem deu a ideia vencedora, ou
  o comentário mais curtido, ou quem votou primeiro). Diga só o nome legível do perfil, sem @ e sem números ou letras soltas
  do final (@Menino_habilidouso vira "Menino Habilidouso"; @Maristelasilveirajoay vira "Maristela"). Nunca agradeça nome
  ofensivo, de propaganda ou que pareça de criança expondo nome completo. Coloque o mesmo agradecimento na descrição.
- No serie.json, registre no histórico: `"escolha"`, `"contagem"` e `"agradecido"` (o nome usado).
