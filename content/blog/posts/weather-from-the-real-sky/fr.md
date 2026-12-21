---
title: La météo du vrai ciel, la météorologie comme règle de combat
description: Comment Iltonggi récupère la météo réelle de chaque région et l'utilise comme modificateur de combat, et ce qui se passe quand elle manque.
slug: weather-from-the-real-sky
lang: fr
translation_of: ko
copy_review: Iris 2026-12-19
date: 2026-12-20
published: 2026-12-20T17:07:00+09:00
---

Sur la carte d'Iltonggi, les saisons passent, mais le calendrier du jeu n'est pas la seule chose qui les fixe. Quand l'application est en ligne, elle télécharge la météo réelle de chaque région, et cette valeur s'ajoute aux modificateurs de combat. Cet article note d'où vient cette météo, où elle sert, et ce qu'elle devient quand on ne peut pas l'obtenir. Les valeurs viennent du développement et peuvent changer ; c'est une orientation, pas une règle fixe.

## D'où vient la météo

Quand l'application est en ligne, elle télécharge un seul fichier public hébergé sur iltonggi.ipe.rest. Ce fichier rassemble la météo des 24 villes du jeu, actualisée une fois par heure. L'application ne contacte pas directement un fournisseur de météo ; c'est nous qui récupérons les données et les partageons avec tous sous forme du même fichier. Deux personnes qui regardent la même ville au même moment voient donc la même météo. La source des données est MET Norway, fournie sous licence ouverte.

## Ce que fait la météo

La météo n'est pas un décor ; elle fait partie des règles. Dans une partie où la météo réelle influe sur le combat, la météo du jour dans la ville attaquée s'ajoute aux modificateurs de combat. Le modificateur saisonnier d'hiver, par exemple, pénalise une attaque sans équipement contre le froid et favorise la défense. Cela signifie qu'un jour de vent et de pluie et un jour clair peuvent donner des résultats différents avec les mêmes troupes. Ce n'est pas un pouvoir qui renverse un résultat, mais une valeur ajoutée à un calcul déjà fixé.

## Quand la météo ne peut pas être obtenue

La météo est facultative. Les fonctions essentielles du jeu marchent hors ligne, et la météo n'est utilisée qu'en ligne, et seulement en option. Si le fichier ne peut pas être obtenu, le jeu affiche un ciel clair et fonctionne comme d'habitude. Il en va de même hors ligne ou si le fichier est périmé. La dernière météo reçue est stockée temporairement sur l'appareil et disparaît quand vous supprimez l'application. Ne pas avoir la météo ne vous empêche jamais de jouer.

## Saison et météo sont deux couches distinctes

La saison et la météo viennent d'endroits différents. La date réelle fixe la saison, et cette saison s'ajoute aux modificateurs de la ville attaquée. Le fichier public fixe la météo. Un jour d'hiver peut donc être clair, et un jour d'été pluvieux. Les deux valeurs sont calculées séparément et réunies en un seul modificateur de combat. Laquelle pèse le plus est difficile à dire à l'avance, et cela peut varier d'une partie à l'autre.

## Questions fréquentes

### Le jeu souffre-t-il s'il n'obtient pas la météo ?

Non. Les fonctions essentielles marchent hors ligne, et la météo n'est utilisée qu'en option lorsque vous êtes en ligne. Si elle ne peut pas être obtenue, le jeu affiche simplement un ciel clair.

### L'application envoie-t-elle ma position ?

Non. L'application n'envoie aucune information de position et ne contacte pas directement un fournisseur de météo. Elle télécharge seulement un fichier public que nous avons déjà rassemblé.

### Tout le monde voit-il la même météo ?

Oui. Le fichier public rassemble la météo des 24 villes une fois par heure et est le même pour tous les utilisateurs.

## Pour finir

Nous avons mis la météo dans les règles parce que la même carte devient une autre partie quand le ciel est différent. Nous lui avons toutefois donné peu de poids. La météo incline un peu la partie ; elle ne la décide pas.

// Le ciel du jour n'est pas un décor. C'est une ligne des règles.
