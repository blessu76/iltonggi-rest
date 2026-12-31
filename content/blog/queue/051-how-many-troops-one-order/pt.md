---
title: Por que uma ordem de recrutamento dá números diferentes?
description: Como Iltonggi calcula quantas tropas uma única ordem de recrutamento traz, a partir da população e do ânimo, e por que a mesma ordem muda de cidade para cidade.
slug: how-many-troops-one-order
lang: pt
date: 2027-01-03
copy_review: Iris 2026-12-31
translation_of: en
---

Você toca Recrutar em duas cidades no mesmo turno, e uma lhe dá mais tropas que a outra. Nada está errado: o número que uma única ordem traz é calculado a partir da própria cidade. Este texto registra como esse número é contado. Os valores ainda estão em desenvolvimento e podem mudar.

## A ordem é a mesma, o resultado não

Uma ordem de recrutamento não lhe entrega um número fixo de tropas. Ela tira da população da cidade, e o ânimo da cidade decide quanto dessa população responde. Assim, uma cidade grande de bom ânimo traz mais com uma ordem do que uma pequena de ânimo ruim, ainda que você tenha gasto a mesma ação e a mesma ordem nas duas.

## População, ânimo e a taxa

A quantidade base é a população da cidade multiplicada por uma taxa e depois por um multiplicador de ânimo, e cada nível de desenvolvimento acrescenta 10 por cento. Nos valores de desenvolvimento a taxa é 0,3, então uma cidade sem desenvolvimento de 20 de população daria 6 antes de contar o ânimo. O multiplicador de ânimo sobe com o ânimo da cidade: 1,2 em 80 ou mais, 1,0 de 40 a 79, 0,5 de 20 a 39 e 0,25 abaixo de 20. Uma cidade alegre de 20 dá, portanto, 7, e uma ressentida apenas 1 (as casas decimais são descartadas).

Sobre isso repousam dois limites. O resultado nunca é maior que a população da cidade nem menor que 1, de modo que até uma cidade pequena ou mal-humorada rende algo. O total que uma cidade pode guardar é limitado a 99 tropas, então uma cidade já perto desse teto tem pouco espaço para o que a ordem acrescenta.

## Ler uma ordem antes de dá-la

Como o número vem da cidade, você pode avaliar uma ordem antes de tocá-la. Olhe a população e o ânimo da cidade, não só a guarnição. Se você desenvolver a cidade, ou um banquete elevar seu ânimo à próxima faixa, uma ordem de recrutamento no mesmo turno pode trazer mais. A própria ordem, porém, baixa a população e o ânimo da cidade, então tocar repetidamente traz menos. Num tabuleiro com poucas ações, essa é muitas vezes a diferença entre empurrar agora e esperar um turno.

## Perguntas frequentes

### Por que duas cidades me deram números diferentes?

Porque a quantidade vem da população e do ânimo de cada cidade. A mesma ordem traz mais de uma cidade maior ou de melhor ânimo.

### Qual é a taxa?

Nos valores de desenvolvimento a base é a população vezes 0,3, mais 10 por cento por nível de desenvolvimento, e depois um multiplicador de ânimo que vai de 0,25 a 1,2. O resultado nunca fica acima da população da cidade nem abaixo de 1.

### Existe um teto?

Uma cidade pode guardar no máximo 99 tropas. Uma cidade já nesse teto ou perto dele tem pouco espaço para a ordem acrescentar algo.

// Uma ordem, tirada da cidade que a dá.
