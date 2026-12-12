---
title: 'My seven-year-old designed a video game, misspellings and all'
description: >-
  My daughter typed the whole story of a dress-up game into Claude, with her
  own spelling and punctuation, and was playing it eleven minutes later. I sat
  beside her and added nothing creative. Programming used to demand a
  university education and perfect syntax. It no longer does.
date: 2026-12-11
repos:
  - spin-dress-up
draft: false
tags:
  - games
  - claude-code
  - agents
---

![Two cartoon girls in pink and blue ball gowns hold up a gold trophy under a chandelier, with confetti falling](/images/spin-dress-up.jpg)

*The last page of the game, when Ruby and Maya win the trophy at the royal
ball. You can play it at
[spin-dress-up-game.web.app](https://spin-dress-up-game.web.app), and its code
is on [GitHub](https://github.com/AndyFooBlah/spin-dress-up).*

One evening this week, my seven-year-old daughter sat down at my laptop and
designed a game in Claude Code. I typed one line to start: "lets ideate on a
game idea. Here are my initial thoughts:". Everything after that, until we got
to hosting and security, she typed herself. I sat next to her the whole time.
I didn't intervene, and I didn't suggest a single idea. Every creative decision
in the game is hers.

These are her initial thoughts, exactly as she typed them:

> Lets have there be 2 girls and a wheel with a arrow and there are 2 colors on
> the wheel and the colors are blue and pink on the wheel and in the beginning
> the 2 girls are at a restaurant and there waiter said you girls need better
> things to ware so the girls looked at many places until they saw a wheel with
> a arrow and rocked paper scissored and the girl with more raged clothes won
> and was brought into a fitting room. I will dekerate the girls
> hair/clothes/pants/and shouse with the color she lands on .When i am done, she
> will come out and show the other girl and the other girl gets gelos.She
> quickley went to the fitting room and I will do the same to her like i did
> with the last girl.When she comes out,they talked about how they liked each
> others cloths and saw the same waiter as they had saw yesterday.The waiter
> said i llllllloooooovvvvvvveeeeee your out fits .They said thank you.But
> then,they saw a poster of a royal ball that was that night and the winer with
> the best out fit would win a trouphy.So that night,they went to the ball and
> won the trouphy.

That is a complete game design. It has two characters, a problem, a fair way
to decide who goes first, a random mechanic and a moment of jealousy that gets
resolved. It ends with a payoff. It also has no capital letters where they
belong, several creative spellings and one waiter who loves the outfits with
seven Ls.

## What happened next

Claude restated the idea and suggested a few variations. Then it asked her
four multiple-choice questions. Who would play? "Just me." Should the wheel
get more colors as the story went on? "Only pink and blue." How should the
girls win the trophy? "They just win." What would she play it on? "Computer." When Claude offered to build it, she
typed "Yes, build it."

Eleven minutes after her first message, she was playing it. The game
is a picture book that you click through. The waiter tells the girls they need
better clothes. They walk past a row of shops until they find a glowing wheel.
They play rock, paper, scissors, and the girl in the more ragged clothes wins.
In the fitting room, you spin the arrow four times, and each spin turns one
piece of her outfit pink or blue. The other girl crosses her arms and says
"Hmph!" Then she gets her turn. The waiter returns with his "I llllllloooooovvvvvvveeeeee your
outfits," with every extra letter kept, and both girls win the trophy at the
ball.

Then she started changing it. Her next three messages were:

> Keep Ruby and Maya

> I would like to change the cloths to gowns but keep the rest of the game the same.

> I would like to change the shoes to hie heals but keep the rest the same.

Each change took about two minutes. The girls now spin for a gown top, a gown
skirt and a pair of high heels. "Keep the rest the same" turned out to be a
very good instruction. Claude kept the story and the other spins exactly as
they were.

My only requests came after she was done. Before sharing the game with
friends, I asked for a security review by a second model. The review found
nothing serious, and the small things it did find were fixed. Then I asked for
the game to be put on Firebase so that friends could play it without an
account.

## Spelling no longer matters

She found it amazing that she could make a game so quickly. What surprised her
more was that her spelling and punctuation didn't matter. She knows they
aren't perfect yet, and she expected that to get in the way. Instead, here was a machine that understood
"hie heals" and "gelos" and "dekerate" without a word of complaint, and built
exactly what she meant.

It surprised me for a different reason. When I learned to program, writing
software was something you studied at university, and the computer forgave
nothing. I lost many evenings to a misplaced parenthesis or a missing
semicolon. The program would not run, and the error message pointed
somewhere else.

There was one bug of exactly that kind in this game. A single shape in one
drawing was missing a coordinate, so when a girl got her new clothes, her body
was drawn as a triangle. When I was learning to program, that would have been
my evening.
This time Claude caught it by looking at a screenshot of its own game, fixed
it, and checked the picture again. My daughter never knew it happened.

The precision hasn't gone away. It has moved from the person with the idea to
the machine that does the building. What she still needs is the part that was
always hardest to teach: knowing what she wants, describing it so someone else
can picture it, and noticing what she wants to change once she sees it.

## Not on her own

She can't use this by herself yet, and I don't expect that to change soon. The
same tool that drew her ballroom can run commands on my computer, put things
on the public web and spend money in my cloud accounts. It is a general-purpose
tool built for adults, not a toy built for children. So I sit next to her,
read what she sends, and read what comes back.

Even with that limit, it gives her something new. For her generation,
programming may start with a seven-year-old describing a story in her own
words and watching it come to life in a few minutes. She has a new way to
create and explore, and I find that remarkably empowering for her.
