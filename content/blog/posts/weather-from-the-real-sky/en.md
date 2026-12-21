---
title: Weather From the Real Sky, Real Conditions as a Battle Rule
description: How Iltonggi fetches the real weather of each region and uses it as a battle modifier, and what happens when it arrives.
slug: weather-from-the-real-sky
lang: en
copy_review: Iris 2026-12-19
date: 2026-12-20
published: 2026-12-20T17:07:00+09:00
---

Seasons move across the map in Iltonggi, but the in-game calendar is not the only thing that sets them. When the app is online it downloads the real weather for each region, and that value is added to combat modifiers. This post records where that weather comes from, where it is used, and what it becomes when it cannot be fetched. The values come from development and may change, and they are a direction, not a fixed rule.

## Where the weather comes from

When the app is online, it downloads a single public file from iltonggi.ipe.rest. That file gathers the weather for the 24 towns in the game, refreshed once an hour. The app does not contact a weather provider directly; we fetch the data ourselves and share it with everyone as the same file. Two people looking at the same town at the same time therefore see the same weather. The source of the weather data is MET Norway, and it is provided under an open licence.

## What the weather does

The weather is not background art; it is part of the rules. In a match where real weather affects combat, the day's weather at the town under attack is added to the combat modifiers. The winter seasonal modifier, for instance, works against an attack without cold-weather gear and in favour of the defence. That means a windy, wet day and a clear day can produce different results from the same troops. It is not a power that overturns a result, though; it is one value added to a calculation that is already set.

## When the weather cannot be fetched

The weather is optional. The core features of the game work offline, and the weather is used only when online, and only optionally. If the file cannot be fetched, the game shows clear weather and works as usual. The same is true when offline or when the file is out of date. The last weather received is stored on the device temporarily and is deleted when you delete the app. Not having the weather never stops you playing.

## Season and weather are different layers

Season and weather come from different places. The real date sets the season, and that season is added to the modifiers of the town under attack. The public file sets the weather. So a winter day can be clear, and a summer day can be rainy. The two values are calculated separately and combined into one combat modifier. Which weighs more is hard to state in advance, and it can differ from match to match.

## FAQ

### Does the game suffer if it cannot get the weather?

No. The core features work offline, and the weather is used only optionally when online. If it cannot be fetched, the game simply shows clear weather.

### Does the app send my location?

No. The app sends no location information, and it does not contact a weather provider directly. It only downloads a public file we have already gathered.

### Does everyone see the same weather?

Yes. The public file gathers the weather for the 24 towns once an hour and is the same for every user.

## Finally

We put the weather into the rules because the same map becomes a different match when the sky is different. We kept its weight small, though. The weather tilts a match a little; it does not decide it.

// Today's sky is not scenery. It is one line of the rules.
