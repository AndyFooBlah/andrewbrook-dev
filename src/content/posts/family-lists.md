---
title: 'A shopping list built for the three seconds before I forget'
description: >-
  I built Family Lists, a shared shopping and to-do list for my household, with
  Claude Code in under an hour of my own time. It is tuned for a few
  personal needs that no commercial app quite meets. The larger point is that
  software can now be made for one household, and nobody has to settle for the
  same app as everyone else.
date: 2026-12-18
updated: 2026-12-30
repos:
  - family-lists
draft: false
tags:
  - claude-code
  - agents
  - tools
---

Most of my to-dos are lost in the first few seconds. I think of one while
driving, or while my hands are full, or halfway through a conversation, and by
the time I have unlocked my phone, found the right app and picked the right
list, it is gone. Generic list apps are good at organizing tasks once they
are written down. They are much worse at the part I keep failing, which is
writing them down at all.

So I built my own. [Family Lists](https://github.com/AndyFooBlah/family-lists)
is a shared shopping list and to-do list for one household. It runs as a web
app saved to the phone's home screen. It deliberately does less than a
commercial app, and everything it does is aimed at five needs that are
specific to my family.

![Two phone screens of the app side by side. The shopping list shows milk, eggs, bread, apples, dish soap and coffee beans, with bananas checked off. The to-do list shows five tasks with due dates such as Tomorrow and Mon, and tags for who each task is for.](/images/family-lists.jpg)

*The shopping and to-do lists, filled with made-up items for this picture.*

Claude Code did nearly all of the work, over six days in December. My part
was 21 messages, about 800 words in all, most of them one line long: "Yes,
deploy it", "the login page was odd", "there's a pretty substantial delay when
clicking the icon". Add a few minutes installing it on our phones and trying
the microphone, and the whole project took me well under an hour, spread over
about a dozen short sittings. Most of that week, Claude was working and I was
not.

## 1. Get it down before I forget it

The measure I care about is the time from the moment a thought arrives to the
moment it is safely saved. Everything else is secondary.

On my iPhone, a single press of the Action Button starts a Shortcut. I say the
item, and a notification a second or two later confirms where it went. I never
open the app or choose a list. Inside the app, the microphone is ready as soon
as the icon is tapped: the page loads from the phone's own cache, draws the
lists from a local copy and accepts speech while sign-in finishes in the
background.

One snag remains. iOS asks for microphone permission each time a home-screen
web app launches, a long-standing WebKit limitation that no web page can work
around. The Shortcut avoids the problem because it uses Apple's own
dictation. A native app would fix it too, but that means an annual developer
fee and a second app to maintain, so for now the Shortcut is the fast path.

## 2. One list that the whole household shares

A shopping list is only useful if whoever is in the store sees the latest
version. Every phone sees each change at once, and the list keeps working in
a supermarket aisle with no signal. Each item records who added it and who
checked it off, so "who asked for this?" has an answer.

Joining takes one tap on an invite link. Nobody chooses a password, and nobody
is asked to sign in again on that phone. I set out with a simple requirement
for security: lists should be private, but logging in should be rare, because
ease of use is the whole point. Invite links that expire after 24 hours and work
only a few times were the compromise.

## 3. Say it the way I would say it to a person

The best interface for a half-formed thought is a sentence. My original brief
included this example: "milk, bread, apples and, uh uh, some new shoes which I
think are kids size 2 now but need to check first." That should become three
shopping items and a to-do to check the shoe size, without my telling the app
which is which.

That is what it does. A small, inexpensive AI model (Gemini Helium) reads the
words, or the recording, and sorts them into items. "Pick up the blazer
from the cleaners on Wednesday" becomes a to-do dated for the right
Wednesday, linked to the dry cleaner we usually use. The server, not the
model, works out which cleaner that is, and the model is given a calendar
rather than being trusted to count days. Each capture costs about half a
cent.

## 4. A deliberately plain interface

There is one box and one microphone button for both lists. Tapping an item
checks it off, and a recurring item such as milk can be added again with one
tap from a row of the usual suspects. The design target was operating the app
with one thumb while pushing a grocery cart. Features that did not serve that
target, including tags, projects, priorities and themes, were left out.

## 5. An API for my agents

I run several AI agents that work for the family, including one that writes
a daily briefing. I wanted them to be able to read the lists ("three things
are due today, and the pharmacy order is still on the shopping list") and,
in some cases, add to them.

Each agent gets its own key, limited to what it needs. Some can only read.
Some can add items or check them off but not edit or delete them. A key can
also be confined to one list. Anything an agent writes is labeled as an
agent's, and the API can return only the items that people wrote.

That labeling matters because a shared list is a quiet route for
[prompt injection](https://en.wikipedia.org/wiki/Prompt_injection). Anyone who
can add text to the list is writing words that an AI model will later read.
So the model that sorts spoken items has no tools at all: it can only propose
items, and the server checks them before anything is saved. Agents that read
the list can tell a person's words from another agent's.

## What it cost to build

Claude's side was larger. Building and testing the app, including two
security reviews, ran about 72 million tokens through Claude models, most of
it Claude Opus 5.5. Some 96% of those tokens were cheap re-reads of context
that had already been processed, and Claude wrote about 430,000 tokens of
output. At Anthropic's published API prices that comes to roughly $42. I did
not pay that: I use a flat-rate Claude subscription, so the real cost was a
small share of a monthly fee I was already paying. Either way, it is less
than a year of most paid list apps.

## What it costs to run, and how to run your own

Each household runs its own copy in its own Google Cloud project, on Firebase.
At ten captures a day it costs about $1.50 a month, and almost all of that is
the voice model. The repository includes a setup script, a
[self-hosting guide](https://github.com/AndyFooBlah/family-lists/blob/main/docs/self-hosting.md)
with a cost breakdown, and documentation for the
[agent API](https://github.com/AndyFooBlah/family-lists/blob/main/docs/api.md)
and the [iPhone Shortcut](https://github.com/AndyFooBlah/family-lists/blob/main/docs/shortcut.md).
Before I wrote this, it had three independent security reviews and an
automated scan for secrets and personal data.

## Why should any two people have the same notes app?

Family Lists is not a product, and I am not suggesting that anyone else
should use it. Anyone can copy it, but that is not the point either. The
point is that software like this can now be made for one household, in an
afternoon's worth of messages, by someone who describes what they want rather
than writing the code.

For decades the economics ran the other way. Software was expensive to write,
so it had to serve millions of people to pay for itself, and each of those
millions got the same compromises. A notes app or a to-do list has to suit a
student, a lawyer and a parent of three equally well, which means it suits
none of them exactly. We adapted our habits to the software, because the
software could not afford to adapt to us.

That constraint is disappearing. My list knows which dry cleaner we use,
files "pick up the blazer on Wednesday" without being told which list it
belongs on, and answers to the agents that run my household's other chores.
None of that would justify a feature in an app with a million users. All of
it was worth less than an hour of my time. Why should any two people have the same
notes app, when each of them could have the one that fits?
