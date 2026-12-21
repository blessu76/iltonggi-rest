---
title: O tempo vindo do céu real, a meteorologia como regra de combate
description: Como o Iltonggi obtém o tempo real de cada região e o usa como modificador de combate, e o que acontece quando não chega.
slug: weather-from-the-real-sky
lang: pt
translation_of: ko
copy_review: Iris 2026-12-19
date: 2026-12-20
published: 2026-12-20T17:07:00+09:00
---

Sobre o mapa do Iltonggi passam as estações, mas o calendário do jogo não é a única coisa que as define. Quando a aplicação está online, descarrega o tempo real de cada região, e esse valor é somado aos modificadores de combate. Este artigo regista de onde vem esse tempo, onde é usado e no que se torna quando não pode ser obtido. Os valores vêm do desenvolvimento e podem mudar; são uma orientação, não uma regra fixa.

## De onde vem o tempo

Quando a aplicação está online, descarrega um único ficheiro público alojado em iltonggi.ipe.rest. Esse ficheiro reúne o tempo das 24 povoações do jogo, atualizado uma vez por hora. A aplicação não contacta diretamente um fornecedor de meteorologia; somos nós que obtemos os dados e os partilhamos com todos como o mesmo ficheiro. Assim, duas pessoas a olhar para a mesma povoação à mesma hora veem o mesmo tempo. A fonte dos dados é a MET Norway, disponibilizada sob licença aberta.

## O que o tempo faz

O tempo não é decoração; é parte das regras. Numa partida em que o tempo real afeta o combate, o tempo desse dia na povoação atacada é somado aos modificadores de combate. O modificador sazonal de inverno, por exemplo, prejudica um ataque sem equipamento para o frio e favorece a defesa. Isso significa que um dia de vento e chuva e um dia limpo podem dar resultados diferentes com as mesmas tropas. Não é um poder que inverte um resultado, mas um valor somado a um cálculo já fixado.

## Quando o tempo não pode ser obtido

O tempo é opcional. As funções centrais do jogo funcionam offline, e o tempo só é usado estando online, e de forma opcional. Se o ficheiro não puder ser obtido, o jogo mostra céu limpo e funciona como sempre. O mesmo acontece offline ou se o ficheiro estiver desatualizado. O último tempo recebido é guardado no dispositivo de forma temporária e é apagado quando eliminas a aplicação. Não ter o tempo nunca te impede de jogar.

## Estação e tempo são camadas diferentes

A estação e o tempo vêm de sítios diferentes. A data real define a estação, e essa estação é somada aos modificadores da povoação atacada. O ficheiro público define o tempo. Por isso um dia de inverno pode estar limpo, e um dia de verão pode ser chuvoso. Os dois valores são calculados em separado e combinados num único modificador de combate. Qual pesa mais é difícil de afirmar à partida, e pode variar de partida para partida.

## Perguntas frequentes

### O jogo sofre se não conseguir o tempo?

Não. As funções centrais funcionam offline, e o tempo só é usado de forma opcional estando online. Se não puder ser obtido, o jogo mostra apenas céu limpo.

### A aplicação envia a minha localização?

Não. A aplicação não envia informação de localização nem contacta diretamente um fornecedor de meteorologia. Apenas descarrega um ficheiro público que já reunimos.

### Todos veem o mesmo tempo?

Sim. O ficheiro público reúne o tempo das 24 povoações uma vez por hora e é igual para todos os utilizadores.

## Para terminar

Pusemos o tempo nas regras porque o mesmo mapa se torna outra partida quando o céu é diferente. Mas demos-lhe pouco peso. O tempo inclina um pouco a partida; não a decide.

// O céu de hoje não é cenário. É uma linha das regras.
