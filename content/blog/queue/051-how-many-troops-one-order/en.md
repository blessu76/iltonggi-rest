---
title: Why does one recruit order give different numbers?
description: How Iltonggi works out how many troops a single recruit order brings in, from population and mood, and why the same order differs from town to town.
slug: how-many-troops-one-order
lang: en
date: 2027-01-03
copy_review: Iris 2026-12-31
---

You tap Recruit in two towns in the same turn, and one gives you more troops than the other. Nothing is wrong: the number a single order brings in is worked out from the town itself. This post records how that number is counted. The figures are still in development and may change.

## The order is the same, the result is not

A recruit order does not hand you a fixed number of troops. It draws from the town's population, and the town's mood decides how much of that population answers. So a large town in good spirits brings in more from one order than a small town in poor spirits, even though you spent the same action and the same order in both.

## Population, mood and the rate

The base amount is the town's population multiplied by a rate and then by a mood multiplier, and each development level adds 10 percent. In the development values the rate is 0.3, so an undeveloped town of 20 population would give 6 before mood is counted. The mood multiplier rises with the town's mood: 1.2 at 80 or above, 1.0 from 40 up to 79, 0.5 from 20 up to 39, and 0.25 below 20. A joyous town of 20 therefore gives 7, and a resentful one only 1 (fractions are dropped).

Two limits sit on top of that. The result is never more than the town's population and never less than 1, so even a small or sullen town yields something. The total a town can hold is capped at 99 troops, so a town already near that ceiling has less room for what the order brings.

## Reading one order before you give it

Since the number comes from the town, you can judge an order before you tap it. Look at the population and the mood of the town rather than its garrison alone. If you develop the town, or a feast lifts its mood into the next band, a recruit order the same turn can bring in more. The order itself, though, takes people out of the town's population and lowers its mood, so pressing it again and again brings in less. On a board where actions are few, that is often the difference between pushing now and waiting one turn.

## FAQ

### Why did two towns give me different numbers?

Because the amount is drawn from each town's population and mood. The same order brings in more from a larger or better-spirited town.

### What is the rate?

In the development values the base is population multiplied by 0.3, plus 10 percent for each development level, then by a mood multiplier that runs from 0.25 to 1.2. The result is never above the town's population and never below 1.

### Is there a ceiling?

A town can hold at most 99 troops. A town already at or near that limit has little room for the order to add anything.

// One order, drawn from the town that gives it.
