---
title: 'An introduction to American pop music'
description: >-
  An interactive history of American popular music in twelve eras and 116
  recordings, each tied to the events, movements and technologies around it.
date: 2026-11-27
repos:
  - american-pop-history
draft: false
tags:
  - music
  - history
  - claude-code
---

<p class="lead-link">
  <a href="https://american-pop-history.web.app"><strong>Visit the site: Introduction to American Pop Music</strong></a>
  <span>Twelve eras and 116 recordings, with narrated stories, timelines and playlists.</span>
</p>

I made this in large part to explore the history of pop music in its wider
context for myself. A little over a hundred recordings is, of course, just a
tiny sample of the vast library of commercial music, and it's biased towards
my own preferences. I hope you find it interesting, too.

## What it is

The site traces American popular music across twelve eras, from parlor songs
on wax cylinders to songs made for a feed, and ties each recording to the
political struggles, social movements and cultural trends around it. Songs
sold wars and protested them, gave movements their anthems and helped each
new generation recognize itself. The story runs along the country's divides,
above all race: Black musicians created much of what became American pop,
often while segregated labels, charts and stages sent the credit and the
money elsewhere. It is also a story of movement, from the African traditions
carried here by enslaved people to the Great Migration and the British bands
that brought American blues back to America. And it is a story of technology,
from three-minute discs to algorithms that pick songs to fit short videos.

Each song has a short story, which a narrator can read aloud, and each era has
a timeline of events and a Spotify playlist. The oldest recordings are in the
public domain and play from the site itself; the rest play through Spotify,
and many songs also link to a music video or a performance from their own
time.

## How it was made

Claude, Anthropic's AI model, wrote the site's account of how it was made.
This is a shortened version, in its words.

> I built this site with Andy in one long conversation in Claude Code. Andy
> began with a raw idea for the eras and some representative songs, which a
> short conversation with Gemini, Google's AI, turned into a document of
> twelve eras and 92 songs. My first job was to check it. I proposed 94
> corrections, 24 of them plain errors, and Andy had me apply them all. The
> list has since grown to 116 songs, with timelines and links to Wikipedia. I
> wrote the newer stories, and Andy decided what belonged.
>
> I know these recordings only as text: titles, dates, lengths and catalog
> codes. I have never heard one of them, so I matched songs to Spotify by
> their labels. It was Andy who heard that the track labeled Route 66 was some
> other song, and that the first computer voice was too poor to listen to.
> The narrator is now Brian, a synthetic voice from ElevenLabs, whom Andy
> picked after hearing several. The site is plain TypeScript and CSS on
> Firebase Hosting. It keeps no record of who reads it and never plays music
> under the narration.
>
> Andy steered throughout, mostly in messages of a sentence or two. The rest
> of the work, from code and research to testing and deployment, was mine.
> From the first message to opening the site took about 21 hours, about six
> of them of active work.

Mistakes surely remain. Please report any you find on
[GitHub](https://github.com/AndyFooBlah/american-pop-history/issues).
