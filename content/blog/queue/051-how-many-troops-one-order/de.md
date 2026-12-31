---
title: Warum bringt ein Rekrutierungsbefehl mal mehr, mal weniger?
description: Wie Iltonggi ausrechnet, wie viele Truppen ein Rekrutierungsbefehl einbringt — aus Bevölkerung und Stimmung — und warum das von Stadt zu Stadt anders ausfällt.
slug: how-many-troops-one-order
lang: de
date: 2027-01-03
copy_review: Iris 2026-12-31
translation_of: en
---

Du tippst in derselben Runde in zwei Städten auf Rekrutieren, und eine gibt dir mehr Truppen als die andere. Nichts ist falsch: Die Zahl, die ein einzelner Befehl einbringt, wird aus der Stadt selbst errechnet. Dieser Beitrag hält fest, wie diese Zahl gezählt wird. Die Werte sind noch in Entwicklung und können sich ändern.

## Der Befehl ist gleich, das Ergebnis nicht

Ein Rekrutierungsbefehl übergibt dir keine feste Truppenzahl. Er zieht aus der Bevölkerung der Stadt, und die Stimmung der Stadt entscheidet, wie viel dieser Bevölkerung antwortet. Eine große Stadt in guter Stimmung bringt aus einem Befehl also mehr ein als eine kleine Stadt in schlechter Stimmung, obwohl du in beiden dieselbe Aktion und denselben Befehl verwendet hast.

## Bevölkerung, Stimmung und der Satz

Die Grundmenge ist die Bevölkerung der Stadt, multipliziert mit einem Satz und dann mit einem Stimmungsfaktor, und jede Ausbaustufe fügt 10 Prozent hinzu. In den Entwicklungswerten beträgt der Satz 0,3, eine nicht ausgebaute Stadt mit 20 Bevölkerung gäbe also 6, bevor die Stimmung zählt. Der Stimmungsfaktor steigt mit der Stimmung: 1,2 bei 80 oder mehr, 1,0 von 40 bis 79, 0,5 von 20 bis 39 und 0,25 unter 20. Eine frohe Stadt mit 20 gibt daher 7, eine grollende nur 1 (Nachkommastellen werden abgeschnitten).

Darüber liegen zwei Grenzen. Das Ergebnis ist nie höher als die Bevölkerung der Stadt und nie niedriger als 1, sodass auch eine kleine oder mürrische Stadt etwas abwirft. Die Gesamtzahl, die eine Stadt halten kann, ist auf 99 Truppen begrenzt, eine Stadt nahe dieser Grenze hat also wenig Platz für das, was der Befehl hinzufügt.

## Einen Befehl lesen, bevor du ihn gibst

Da die Zahl aus der Stadt kommt, kannst du einen Befehl einschätzen, bevor du tippst. Sieh auf Bevölkerung und Stimmung der Stadt und nicht allein auf die Garnison. Baust du die Stadt aus oder hebt ein Fest ihre Stimmung in die nächste Stufe, kann ein Rekrutierungsbefehl in derselben Runde mehr einbringen. Der Befehl selbst senkt jedoch Bevölkerung und Stimmung der Stadt, sodass wiederholtes Tippen weniger einbringt. Auf einem Feld mit wenigen Aktionen ist das oft der Unterschied zwischen jetzt vorstoßen und eine Runde warten.

## FAQ

### Warum gaben zwei Städte mir unterschiedliche Zahlen?

Weil die Menge aus Bevölkerung und Stimmung jeder Stadt kommt. Derselbe Befehl bringt aus einer größeren oder besser gestimmten Stadt mehr ein.

### Wie hoch ist der Satz?

In den Entwicklungswerten ist die Grundlage die Bevölkerung mal 0,3, plus 10 Prozent je Ausbaustufe, dann mal ein Stimmungsfaktor zwischen 0,25 und 1,2. Das Ergebnis liegt nie über der Bevölkerung der Stadt und nie unter 1.

### Gibt es eine Obergrenze?

Eine Stadt kann höchstens 99 Truppen halten. Eine Stadt an oder nahe dieser Grenze hat kaum Platz für das, was der Befehl hinzufügt.

// Ein Befehl, gezogen aus der Stadt, die ihn gibt.
