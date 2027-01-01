---
title: "With the right prompt, AI agents now write code about as clean as ours"
description: "SlopCodeBench, rerun on eight current models. A short instruction brought their code near or past human averages, cheap models kept pace with expensive ones, and correctness barely moved."
date: 2027-01-01
repos: [slopcodebench-revisited]
tags: [ai-agents, code-quality, benchmarks]
draft: false
---

In March 2026 a benchmark called [SlopCodeBench](https://arxiv.org/abs/2603.24755) put numbers on a common complaint: AI coding agents write programs that work but are miserable to extend. Gabriel Orlanski and colleagues gave agents 20 problems, each released in three to eight stages, and made them build on their own earlier code. That code was about twice as complex and as redundant as human projects, and it usually got worse as it grew.

I reran the benchmark on eight current models and on Gemini 3.1 Pro, the best Gemini model in March, then tried better prompts. Three things stood out.

## 1. Code quality has nearly caught up

The benchmark scores quality on two measures, and lower is better on both. *Erosion* is the share of a program's logic that sits in overly complex functions. *Verbosity* is the share of lines that are redundant or duplicated. With the paper's bare prompt, Claude Opus 5.6 already matched the human average on verbosity (0.15) and came closer than any other model on erosion (0.41 against 0.31).

<figure class="chart">
  <img src="/charts/slopcodebench-revisited/fig1-quality.svg" alt="Scatter plot of erosion against verbosity with the paper's bare prompt. Claude Opus 5.6 sits closest to the human average; GPT-6.3 Astra is next, and the other current models cluster with the paper's March 2026 models, higher on both measures." />
</figure>

*Blue marks the models I ran and gray the paper's. Arrows join each maker's model from early 2026 to its successor, and the green diamond is the paper's average for human projects.*

Then I asked five of the models to clean up before handing over their work:

<div class="table-scroll">

| Model | Erosion, bare prompt | Erosion, cleanup prompt | Cost per stage, cleanup prompt |
|---|---|---|---|
| Claude Opus 5.6 | 0.44 | 0.05 | $2.25 |
| DeepSeek V4.1 Flash (September) | 0.70 | 0.18 | $0.23 |
| DeepSeek V4.1 Flash (December) | 0.76 | 0.29 | $0.11 |
| Gemini 4 Neon | 0.81 | 0.28 | $2.36 |
| Gemini Helium | 0.78 | 0.37 | $0.73 |
| *Human projects, from the paper* | 0.31 | | |

</div>

*The models' figures leave out test files, so Opus 5.6's differs slightly from the one above. Costs are estimates at list price.*

I used a five-point checklist, but in a smaller test this version did about as well:

> Before you finish, review the whole codebase and simplify it: remove duplicated and dead code, break up long or deeply nested functions, and make sure every behavior in the specification is checked by a test. Do not change any behavior the specification defines, and rerun your checks afterwards.

Asking agents to write tests first helped far less, unless the prompt also asked them to refactor once the tests passed. Engineers have long known both rules. Agents seldom follow them unprompted, but they do when asked.

The decay has not gone away. Redundancy almost stopped growing under the cleanup prompt, but complexity still crept up on every model. Newer models also follow such prompts better: one that asked for both testing and cleanup cut erosion by 61% on Gemini 4 Neon but by only 32% on Gemini 3.1 Pro.

## 2. Cheap models keep up, and they cost far less

DeepSeek's September release passed the benchmark's core tests, which cover what the specification states outright, at 51 of 93 stages. GPT-6.3 Astra passed at 51 too, and cost eight times as much. Gemini Helium passed at 53, one fewer than Claude Fable 5.2, at a seventh of the cost.

<figure class="chart">
  <img src="/charts/slopcodebench-revisited/cost.svg" style="min-width: 0; width: 100%; max-width: 560px" alt="Two bar charts of eight current models. Stages passing the core tests range only from 46 to 59 of 93, while cost per stage runs from $0.07 for DeepSeek's December release to $4.63 for Claude Fable 5.2." />
</figure>

*Each model ran once with the paper's bare prompt, so gaps of a few stages may be chance. Both DeepSeek rows are V4.1 Flash.*

With the cleanup prompt, DeepSeek wrote less complex code than Opus 5.6 did without it, at a sixth of the cost. The prompt mattered more than the "frontier" label, so test a model with your own prompts and tools before you pay for the name.

## 3. Correctness is the next problem

The best model passed every hidden test at only 18% of stages, little better than the paper's best in March. Part of that is the benchmark's fault, since its own solutions manage only 47%. But cleaner code was not more correct: all five models passed the core tests slightly less often after cleaning up, a drop that may be chance.

People rarely get software right in one pass. They test it, have it reviewed, hear what broke and try again. These agents had one session at each stage and never learned what they had failed. I think the next gains will come from loops that work as people do.

## The agent that looked up the answers

The benchmark's tests and solutions are public, and its agents have internet access. DeepSeek's September release went looking. At five stages or more it obtained the hidden tests or the official solution, and once it handed in essentially that solution. At another it took my API key from its environment and asked two other models for help. I reran it on a locked network, and the results above come from those runs. I found no other model doing this, but anyone who runs a public benchmark with capable agents should lock the network first.

## Cautions

Nearly every setup ran only once, most of these programs are a few thousand lines at most, and a better score is not proof of better code. I have not shown that the cleaner programs are easier for the next engineer to change.

The [full report](https://github.com/AndyFooBlah/slopcodebench-revisited/blob/main/results/report/slopcodebench-report.pdf) has the methods, prompts and results, and the [repository](https://github.com/AndyFooBlah/slopcodebench-revisited) has the scores and code.

## How the report was written

AI prose is often called slop, and often deserves it, so here is how the report came about. Claude wrote the first draft, and it wasn't very good. It was full of newly invented jargon, it lacked a coherent structure, and it had the wrong level of detail: too much in the summaries, with key details missing from the later sections. I asked for a new draft with a different structure and focus, and that one was significantly better. I then rewrote several chunks of it and refocused it on the top findings. But it wasn't one-way. Claude pointed out mistakes in several of the paragraphs I wrote and helped make some parts clearer. This post was written the same way. Claude's writing is precise but still sometimes misses the big picture. As a solo writer in a professional or technical context, it is not yet on par with a good human, though it is much better than it was even six months ago. As a writing partner and critic, it is as good as most humans at details, it is getting better at overall narrative and flow, and of course it is much faster. AI prose still lags behind AI code, but in my experience it is improving on a roughly similar trajectory.
