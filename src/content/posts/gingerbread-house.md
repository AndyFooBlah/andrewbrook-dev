---
title: 'We made a gingerbread house, then Claude built one you can walk into'
description: >-
  Our family's gingerbread house, already partly eaten, became a small 3D world
  you can explore in a browser or on an iPad. Claude Code built it from a few
  photos and about fifteen short requests, typed over one evening and the next
  afternoon.
date: 2026-12-27
repos:
  - gingerbread-house
draft: false
tags:
  - games
  - claude-code
  - 3d
---

**Play it first.** The game is at
[gingerbread-house-526b35.web.app](https://gingerbread-house-526b35.web.app).
It needs no sign-in or installation, and it runs in a browser on a computer
(mouse and keyboard) or on an iPad (an on-screen joystick). **This article
contains spoilers.** The house holds a few surprises, and the second half of
this post gives them away, so explore it before you read on.

![A gingerbread house with an icing-covered roof stands on a snowy plain at dusk, surrounded by pine trees and candy-cane lamp posts](/images/gingerbread-house/game-outside.jpg)

*The gingerbread house at dusk, as it appears in the game. Its code is on
[GitHub](https://github.com/AndyFooBlah/gingerbread-house).*

Over the holidays our family built a gingerbread house. It has a planked front
gable, an arched door with a wreath, brick sides and a roof covered in icing,
gumdrops, sour logs and sprinkles. By the time I took photos of it, parts of
the roof and both of the cookie trees had already been nibbled. I sent the
photos to Claude Code and asked for "a 3d model of a gingerbread house set in a
winter landscape that you can walk around and explore like a FPS."

## From photos to walls

![The front of the real gingerbread house, with a candy moose at the peak, a red and white striped icing awning over an arched door, a wreath, and a candy bear and reindeer on the iced board](/images/gingerbread-house/front.jpg)

*The front of the real house. The door is a separate slab of gingerbread under
an awning of piped red and white icing, and a sugar moose sits at the peak.*

The first version was built from simple shapes painted to resemble the photos.
It was charming, but it was not our house. I asked whether the photos
themselves could be stretched over the polygons. Claude straightened each wall
and roof slab in the photos with a perspective correction, so that every brick,
squiggle of icing and gumdrop sits where it does on the real house. It measured
the proportions from the same photos. If the house is one unit wide, the eaves
are 0.52 units high, the ridge is 1.18 and the house is 1.1 deep. As a check, it
corrected the back wall using only its four corners, and the peak landed within
3% of where the measurements predicted.

Figures standing in front of the walls, such as the bear and the fox, would
have been painted flat onto the bricks. Claude cut them out of the photos,
filled the gaps with matching patches of brick from elsewhere on the same wall,
and rebuilt the figures as 3D models.

![The left side of the real gingerbread house, with three scalloped garlands of icing and holly on the roof, a leaning cookie tree, a peppermint and a candy fox](/images/gingerbread-house/side.jpg)

*The left side, with its three scalloped garlands of icing and holly. The
leaning cookie tree, the fox and the peppermint all had to be cut out of the
wall and rebuilt in 3D.*

A photo looks right only when it is seen straight on, and from an angle the
icing looked painted on. Claude turned each photo into a height map, so that
white icing rises as a rounded bead and the sprinkles stand up from it. The
larger candies on the roof became solid models, placed from close-up photos.
The close-ups corrected several misreadings. What looked like a peach candy was
the end of a sour log standing upright, and the peppermint was a whole ball
rather than a disc.

## The nibbles stay in

![The right side of the real gingerbread house, with a large bite taken out of the front edge of the roof and broken pieces of gingerbread on the board](/images/gingerbread-house/nibbled.jpg)

*The right side, after the family got to it. The game keeps the roof whole but
leaves the bites in both cookie trees.*

I told Claude to "ignore the part of the roof that got eaten already," so the
roof in the game is whole. Both cookie trees in the game are nibbled, as they
are on our table. The bite in the roof turned out to be useful, because it
exposed the top of the wall beneath and confirmed the height of the eaves.

## Spoilers from here on

![Inside a warm gingerbread room, a pink pig and a green dragon sit on chairs at a round table holding mugs of cocoa, with a Christmas tree, a candle and a miniature copy of the gingerbread house on the table](/images/gingerbread-house/game-cocoa.jpg)

*Inside, a pig and a dragon sip cocoa at a table beside the Christmas tree. On
the table sits a miniature copy of the house.*

The front door swings open as you approach, onto a candlelit room with a
fireplace, a Christmas tree and an armchair. Outside, the bear, the reindeer,
the fox and the sugar moose wave when you come near and turn their heads to
watch you. At the table, a pig and a dragon sip cocoa while steam rises from
their mugs, and every so often the dragon puffs smoke.

On the table is a copy of the house about one-eighteenth its size. My last big
request was that walking up to it should shrink you, so that you can stroll
around the tabletop and go inside the little house, where the same thing
happens again, "indefinitely as a gingerbread inception." Walking off the edge
of the table grows you back into the larger world.

![Seen from the tabletop after shrinking, the pig and its red mug tower over a gingerbread house that now looks full-size, with a giant candle and Christmas tree behind it](/images/gingerbread-house/game-shrunk.jpg)

*After you shrink, the pig towers over you, and the house on the table is now
the size of a real house.*

A computer cannot draw an infinite stack of nested houses, and even a few
levels would exhaust the precision of the numbers a graphics card works with.
So the game never nests anything. When you shrink, it swaps the world between
two frames: the small house on the table becomes the full-size house, and a
copy of the room you just left, enlarged eighteen times, surrounds it as the
giant room. The picture is identical before and after the swap, so the game
only ever has to draw two levels. You can keep going down for as long as you
like. Two levels down, you are 319 times smaller than you were in the snow.

## What went wrong

Not everything worked the first time. Footprints in the snow vanished and
reappeared depending on where I looked. They were drawn as one batch whose
bounds had been computed from the first few prints, so the graphics library
skipped the whole batch whenever those first prints were out of view. A smear
on the wall behind the bear came from a blurred object in the foreground of the
front photo, which the height map had turned into bumps. And the sugar moose
hid the peak of the front gable, which skewed the first perspective correction
until Claude used the peak's predicted position as a fifth reference point.

## How it was made

The game is a single web page of about 1,000 lines that uses the three.js
library, plus 1.6 megabytes of photo textures, and it is hosted on Firebase. A
frame inside the house draws about 800,000 triangles, which an iPad handles
comfortably. I typed about fifteen short requests, most of them a sentence or
two long. Claude Code wrote all of the code, processed the photos, tested the
game in a browser and deployed it. My contribution was the photos, the
requests and, along with the rest of the family, the gingerbread house itself.
