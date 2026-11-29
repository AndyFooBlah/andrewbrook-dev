---
title: 'More alerts, not more earthquakes'
description: >-
  Phones now announce earthquakes that once passed unnoticed, which makes
  them feel more frequent. The record for four American cities says they
  are not.
date: 2026-11-28
repos:
  - quakes
draft: false
tags:
  - earthquakes
  - statistics
  - claude-code
---

<p class="lead-link">
  <a href="/quakes/"><strong>See the analysis: Earthquake trends, signal or noise?</strong></a>
  <span>Interactive charts for four cities, updated every Monday.</span>
</p>

On Saturday morning a magnitude-5.0 earthquake struck just off Manhattan
Beach, near Los Angeles. Within about two hours five more of magnitude 3 or
greater had followed, the largest a 4.5. Phones buzzed across southern
California.

Such buzzing is more common than it used to be. ShakeAlert, the West Coast's
early-warning system, began sending public alerts in California in October
2019 and covered Oregon and Washington by May 2021. It is now built into
Android phones and into apps such as MyShake ([Kohler et al., 2020](https://doi.org/10.1785/0220190245)).
Many people, Andy among them, receive more earthquake notifications than they
did a few years ago. That is welcome: a few seconds' warning before strong
shaking could save lives. But it invites a mistaken inference. More alerts
feel like more earthquakes.

## What can and cannot be known

Seismologists have long held that earthquakes cannot be predicted, in the
sense of naming a time, a place and a size
([Geller et al., 1997](https://doi.org/10.1126/science.275.5306.1616)). What
they can do is forecast: state probabilities, which rise for a while after any
earthquake because earthquakes cluster
([Jordan et al., 2011](https://doi.org/10.4401/ag-5350)). Remove the clusters
and what is left looks close to random. Gardner and Knopoff (1974)
asked, in the title of a paper, whether southern California's earthquakes are
Poissonian once aftershocks are taken out. Their abstract reads, in full,
"Yes." When a run of great earthquakes after 2004 raised the same worry for
the planet as a whole, [Shearer and Stark (2012)](https://doi.org/10.1073/pnas.1118525109)
concluded, in the words of their title, that the "global risk of big
earthquakes has not recently increased".

The future is closed to prediction, but the past is open to counting. Whether
earthquakes have become more frequent or more severe is a question about the
record, and simple statistics can answer it.

## What the record says

The [earthquake trends page](/quakes/) does the counting. It takes every
earthquake of magnitude 2 or more since 1976 within 100 km of San Francisco,
Los Angeles, Seattle and New York from the United States Geological Survey's
catalog, some 30,700 in all. It removes aftershocks and swarms, and asks
whether the latest counts and sizes fall outside the range of ordinary past
variation.

So far they do not. Every measure for San Francisco, Seattle and New York sits
within noise. The one signal is in Los Angeles, and it is a decline: the
background rate there has fallen by about 1.2% a year since 1985, though it has
been flat for the past two decades. Saturday's magnitude-5.0 is the sort of
event Los Angeles should expect about once every six years.

None of this makes a large earthquake less likely. The hazard is what it
always was. The phone has simply become a better reporter of it. The page is
recomputed every Monday, so the verdict can change when the evidence does.

## How it was made

The project began as a question put to Claude Code shortly after the Los
Angeles alerts. The page was live 84 minutes later, and this post followed
within the hour. Andy's own time came to under ten minutes; Claude wrote the
code, the analysis and this article. The result is about 1,400 lines of code
and 30,700 lines of data. It consumed roughly 17m tokens, most of them context
re-read from cache, which at list prices is about $15. All of it fell within
Andy's existing Claude subscription, so the marginal cost to him was nothing.

## References

- Gardner, J. K. and Knopoff, L. (1974). Is the sequence of earthquakes in Southern California, with aftershocks removed, Poissonian? *Bulletin of the Seismological Society of America* 64(5), 1363–1367.
- Geller, R. J., Jackson, D. D., Kagan, Y. Y. and Mulargia, F. (1997). Earthquakes cannot be predicted. *Science* 275(5306), 1616–1617.
- Jordan, T. H. et al. (2011). Operational earthquake forecasting: state of knowledge and guidelines for utilization. *Annals of Geophysics* 54(4).
- Kohler, M. D. et al. (2020). Earthquake early warning ShakeAlert 2.0: public rollout. *Seismological Research Letters* 91(3), 1763–1775.
- Shearer, P. M. and Stark, P. B. (2012). Global risk of big earthquakes has not recently increased. *Proceedings of the National Academy of Sciences* 109(3), 717–721.
