---
title: El tiempo del cielo real, la meteorología como regla de combate
description: Cómo Iltonggi descarga el tiempo real de cada región y lo usa como modificador de combate, y qué pasa cuando no llega.
slug: weather-from-the-real-sky
lang: es
translation_of: ko
copy_review: Iris 2026-12-19
date: 2026-12-20
published: 2026-12-20T17:07:00+09:00
---

Sobre el mapa de Iltonggi pasan las estaciones, pero el calendario del juego no es lo único que las fija. Cuando la app está en línea descarga el tiempo real de cada región, y ese valor se suma a los modificadores de combate. Este artículo recoge de dónde viene ese tiempo, dónde se usa y en qué se convierte cuando no se puede obtener. Los valores proceden del desarrollo y pueden cambiar; son una orientación, no una regla fija.

## De dónde viene el tiempo

Cuando la app está en línea, descarga un único archivo público alojado en iltonggi.ipe.rest. Ese archivo reúne el tiempo de los 24 pueblos del juego, actualizado una vez por hora. La app no contacta directamente con un proveedor meteorológico; somos nosotros quienes obtenemos los datos y los compartimos con todos como el mismo archivo. Así, dos personas que miran el mismo pueblo a la misma hora ven el mismo tiempo. La fuente de los datos es MET Norway, ofrecida bajo licencia abierta.

## Qué hace el tiempo

El tiempo no es decorado; es parte de las reglas. En una partida donde el tiempo real afecta al combate, el tiempo de ese día en el pueblo atacado se suma a los modificadores de combate. El modificador estacional de invierno, por ejemplo, perjudica a un ataque sin equipo para el frío y favorece a la defensa. Eso significa que un día de viento y lluvia y un día despejado pueden dar resultados distintos con las mismas tropas. No es un poder que da la vuelta a un resultado, sino un valor que se suma a un cálculo ya fijado.

## Cuando no se puede obtener el tiempo

El tiempo es opcional. Las funciones esenciales del juego funcionan sin conexión, y el tiempo solo se usa estando en línea, y de forma opcional. Si no se puede obtener el archivo, el juego muestra cielo despejado y funciona como siempre. Lo mismo ocurre sin conexión o si el archivo está anticuado. El último tiempo recibido se guarda en el dispositivo de forma temporal y se borra al eliminar la app. No tener el tiempo nunca te impide jugar.

## Estación y tiempo son capas distintas

La estación y el tiempo vienen de sitios distintos. La fecha real fija la estación, y esa estación se suma a los modificadores del pueblo atacado. El archivo público fija el tiempo. Por eso un día de invierno puede estar despejado, y un día de verano puede ser lluvioso. Los dos valores se calculan por separado y se combinan en un solo modificador de combate. Cuál pesa más es difícil de afirmar de antemano, y puede variar de una partida a otra.

## Preguntas frecuentes

### ¿El juego sufre si no consigue el tiempo?

No. Las funciones esenciales funcionan sin conexión, y el tiempo solo se usa de forma opcional estando en línea. Si no se puede obtener, el juego simplemente muestra cielo despejado.

### ¿La app envía mi ubicación?

No. La app no envía información de ubicación ni contacta directamente con un proveedor meteorológico. Solo descarga un archivo público que ya hemos reunido.

### ¿Todos ven el mismo tiempo?

Sí. El archivo público reúne el tiempo de los 24 pueblos una vez por hora y es igual para todos los usuarios.

## Para terminar

Pusimos el tiempo en las reglas porque el mismo mapa se convierte en otra partida cuando el cielo es distinto. Pero le dimos poco peso. El tiempo inclina un poco la partida; no la decide.

// El cielo de hoy no es decorado. Es una línea de las reglas.
