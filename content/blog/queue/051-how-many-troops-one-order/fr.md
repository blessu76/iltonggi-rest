---
title: Pourquoi un ordre de recrutement varie-t-il ?
description: Comment Iltonggi calcule les soldats qu'apporte un ordre de recrutement, à partir de la population et du moral, et pourquoi il varie d'une ville à l'autre.
slug: how-many-troops-one-order
lang: fr
date: 2027-01-03
copy_review: Iris 2026-12-31
translation_of: en
---

Vous appuyez sur Recruter dans deux villes au même tour, et l'une vous donne plus de soldats que l'autre. Rien ne va mal : le nombre qu'apporte un seul ordre se calcule à partir de la ville elle-même. Cet article note comment ce nombre est compté. Les chiffres sont encore en cours de développement et peuvent changer.

## L'ordre est le même, le résultat non

Un ordre de recrutement ne vous remet pas un nombre fixe de soldats. Il puise dans la population de la ville, et le moral de la ville décide quelle part de cette population répond. Une grande ville de bon moral apporte donc plus avec un ordre qu'une petite ville de mauvais moral, même si vous avez dépensé la même action et le même ordre dans les deux.

## Population, moral et le taux

La quantité de base est la population de la ville multipliée par un taux, puis par un coefficient de moral, et chaque niveau de développement ajoute 10 pour cent. Dans les valeurs de développement, le taux est de 0,3, donc une ville non développée de 20 de population donnerait 6 avant de compter le moral. Le coefficient de moral monte avec le moral de la ville : 1,2 à 80 ou plus, 1,0 de 40 à 79, 0,5 de 20 à 39 et 0,25 en dessous de 20. Une ville joyeuse de 20 donne donc 7, et une ville rancunière seulement 1 (les décimales sont supprimées).

Deux limites s'ajoutent à cela. Le résultat n'est jamais supérieur à la population de la ville ni inférieur à 1, si bien qu'une ville petite ou maussade apporte tout de même quelque chose. Le total qu'une ville peut garder est plafonné à 99 soldats, donc une ville déjà proche de ce plafond a peu de place pour ce que l'ordre ajoute.

## Lire un ordre avant de le donner

Comme le nombre vient de la ville, vous pouvez juger un ordre avant d'appuyer. Regardez la population et le moral de la ville, pas seulement sa garnison. Si vous développez la ville, ou qu'un festin pousse son moral au palier suivant, un ordre de recrutement le même tour peut apporter plus. L'ordre lui-même abaisse toutefois la population et le moral de la ville, si bien qu'appuyer encore et encore apporte moins. Sur un plateau où les actions sont rares, c'est souvent la différence entre pousser maintenant et attendre un tour.

## Questions fréquentes

### Pourquoi deux villes m'ont-elles donné des chiffres différents ?

Parce que la quantité vient de la population et du moral de chaque ville. Le même ordre apporte plus depuis une ville plus grande ou de meilleur moral.

### Quel est le taux ?

Dans les valeurs de développement, la base est la population fois 0,3, plus 10 pour cent par niveau de développement, puis un coefficient de moral qui va de 0,25 à 1,2. Le résultat ne dépasse jamais la population de la ville et ne descend jamais sous 1.

### Y a-t-il un plafond ?

Une ville peut garder au plus 99 soldats. Une ville déjà à ce plafond ou près de lui a peu de place pour que l'ordre ajoute quoi que ce soit.

// Un ordre, puisé dans la ville qui le donne.
