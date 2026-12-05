---
title: 'Watershed: a college project I never finished, built from one prompt'
description: >-
  A browser sandbox where you dig channels, raise levees and irrigate crops
  while rain, snowmelt and erosion reshape the land. I tried to build one in
  college and got nowhere. This time it took one prompt, one follow-up, about
  fifty minutes and about $15.
date: 2026-12-04
repos:
  - watershed
draft: false
tags:
  - simulation
  - agents
---

![A mountain valley running down to the sea, with forest, meadows and snow on the peaks, under rain clouds](/images/watershed.jpg)

*Spring storms roll over the mountain valley in the first month of a temperate
year. You can play it at
[andyfooblah.github.io/watershed](https://andyfooblah.github.io/watershed/),
and the code is on [GitHub](https://github.com/AndyFooBlah/watershed).*

I like simulations that I can poke at. When I was in college I tried to write
one in which you reshaped a landscape and watched rainwater find its way across
it. I spent a week or two on it and didn't get very far.

Watershed is that idea, finished. You can raise and dig the ground, build stone
dams and sluice gates, plant crops and call down storms. Water runs downhill at
realistic speeds, fills hollows into lakes and reaches the sea. It carries soil
away from steep banks and drops it where the current slows. Snow piles up on
the peaks in winter and comes down the valley as a flood in spring. Plants grow
where the soil stays damp and die when it dries out for too long. There are
three landscapes and five climates, from monsoon to alpine, and a starter farm
whose closed sluice gate is the obvious first thing to open when the dry season
comes.

## How little I asked for

This time the whole thing came from more or less a single prompt to Claude
Code, plus one follow-up a day later. The first prompt refers to "the game
idea," which was a one-sentence note in my list of project ideas. All three
pieces of text appear below, unedited.

<details>
<summary>The idea note, written twelve days earlier</summary>

> A water flow simulator with rainfall, flow, erosion etc. where you need to
> reshape a 3d landscape for flood control, reservoirs for irrigation, ship
> navigation with locks, hydropower, etc.

</details>

<details>
<summary>The prompt</summary>

> Let's implement the game idea of being able to reshape the landscape combined
> with rainfall and running water. Carve river channels, set up levees and
> reservoirs, irrigate crops during the dry season, unleash floods, etc.
> Initially set up to be open-ended world simulator with some initial terrain,
> configurable weather patterns, simulated water flow, erosion, snowfall and
> snowmelt, plants that grow with sufficient water (and die when dry too long),
> etc.

</details>

<details>
<summary>The follow-up, the next evening</summary>

> I need a way to save a game

</details>

Everything else was Claude's choice: the water model, the terrain generator,
the climate tables, the tests, a headless harness for tuning the balance, the
interface and the deployment. The save system it built stores worlds exactly,
so a reopened world carries on as if it had never stopped.

## What it cost

The first prompt produced a playable, published game in 41 minutes. The save
feature took another eight. Across both sessions the model made 128 calls and
generated about 230,000 output tokens. It also read about 31 million tokens of
cached input, which is mostly the model rereading its own conversation as the
work goes on. At list prices for Claude Opus 5.5, that comes to about $15. I
pay through a subscription, so this is an estimate at list price rather than a
bill.

None of this is important, and the result is not especially impressive. Its
rivers are thin, and it has no goals yet. But it is something I wanted to build
for a long time, and it is now cheap enough that I can simply build it.
