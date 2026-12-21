---
title: A Game That Works Without the Internet, Why Offline Comes First
description: How Iltonggi is built to work offline with no account, and the few things that are added only when you are online.
slug: a-game-that-works-offline
lang: en
copy_review: Iris 2026-12-19
date: 2026-12-21
published: 2026-12-21T15:23:00+09:00
---

When you open a game on the subway or a plane and a sign-in screen blocks the way, that game was not built for a spare moment. Iltonggi is being made to work with no account and no sign-in, keeping its core features running with no internet at all. This post records what that choice means and what is added only when you are online. The game is still in development and the details may change.

## No account is the default

Iltonggi has no account and no sign-in. Your progress and settings are stored on the device by default, and are deleted when you delete the app. It is not a design that uploads your progress to a server and pulls it back anywhere; keeping it on the device is the starting point. So when you first open the game, it asks for no sign-up and no credentials. It is also the choice of an individual developer who decided not to run a server that holds your progress.

## The internet does one thing

The only moment the internet is needed is the weather. When online, the app downloads a public file of regional weather and uses it to nudge the combat modifiers a little. Every other core feature works without the internet, and even the weather is optional. If the file cannot be fetched, the game shows clear weather and works as usual. The internet is not a condition for starting the game; it is a side branch that makes a match a little different.

## Devices are joined through iCloud

Carrying progress between devices is done through Apple's iCloud, not through a server of ours. On iPhone and iPad, using the same Apple account carries your progress between your devices. We run no server that relays progress between devices, so your progress never reaches us. On other devices the progress stays only on that device. The rules for how two devices are brought into line are a separate matter we decided on.

## Built for a spare moment

These choices follow from how the game is played. It aims to finish one round in a few spare minutes, on a commute or before bed. In those places the network drops easily, and a drop should not stop the game. Making offline the default lets the same round carry on in the same place, online or not.

## FAQ

### Do I have to make an account?

No. There is no account and no sign-in. Your progress and settings are stored on the device and are deleted when you delete the app.

### Can I continue on another device?

On iPhone and iPad, the same Apple account carries your progress between devices through iCloud. On other devices the progress is stored only on that device.

### What can I not do without the internet?

Only that you cannot fetch the weather, so the game shows clear weather. The core features work the same offline.

## Finally

Putting offline first has a cost. Features such as competing with people in real time do not sit well with this design. We still chose the side where a short round can be finished without interruption, anywhere. That choice is what makes Iltonggi what it is today.

// No sign-in screen means the game never makes you wait.
