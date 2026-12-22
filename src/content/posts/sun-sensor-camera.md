---
title: 'My sunlight sensor is a very slow camera'
description: >-
  The weather station in my backyard has a sensor that reports one number: how
  much sunlight is falling on it. Sorted by where the sun was at the time, two
  years of those numbers form a picture of my neighbors' trees.
date: 2026-12-21
repos: []
draft: false
tags:
  - weather
  - sensors
  - photography
---

<figure class="chart">
<img src="/images/sun-sensor-camera/sky-map.png" alt="A grid of small boxes in the shape of an arch. The horizontal axis is the direction of the sun, from northeast through south to northwest. The vertical axis is the height of the sun above the horizon, from 10 to 75 degrees. Most boxes are dark blue. The boxes low in the east are pale, and a column of pale boxes in the west reaches up to about 45 degrees.">
</figure>

*Each box is a patch of sky, 5° wide and 2.5° tall. Its color shows the best
the sensor ever did with the sun in that patch, as a share of the sunlight a
clear sky would deliver.*

On top of the weather station in my backyard is a small sunlight sensor. Every
five minutes it reports one number, the strength of the sunlight falling on
it. It has no lens and no pixels. I wanted to use it to estimate cloud cover,
and for that I first had to learn when the sensor sits in shade, so that a
tree would not be mistaken for a cloud. The chart above was the answer. It
also turned out to be a photograph.

## How the picture is made

For every reading, the time and the station's location give the position of
the sun: its compass direction and its height above the horizon. A standard
clear-sky model gives the sunlight that should arrive from that position on a
cloudless day. Dividing the measured number by the expected one gives a share,
which is near 1 in full sun and much lower in shade or under cloud.

The record runs from August 2024 to December 2026 and holds about 100,000
daylight readings. Each one goes into a box according to where the sun was,
and each box keeps only its near-best share. (It keeps the 95th percentile
rather than the maximum, because the bright edge of a passing cloud can
briefly push a reading above clear-sky strength.) Clouds come and go, so over
two years every box has had its clear moments. What remains is whatever never
goes away. A dark blue box means the sensor gets the full sun from that patch
of sky. A pale box means something stands in the way on even the clearest day.

## What stands in the way

The pale boxes are my neighbors' trees. Below is a phone panorama taken from
beside the weather station, facing south, and drawn on the chart's axes. I
have cut it down to the part of the sky the sun crosses.

<figure class="chart">
<img src="/images/sun-sensor-camera/sky-photo-arc.png" alt="A coarse, blocky photograph drawn on the chart's axes and cut to the same arch. Pines fill the lower left, a tall evergreen fills the lower right, and broken cloud lies between them. The top of the arch is empty.">
</figure>

*The outline marks the part of the sky the sun crosses. The phone's frame
ends about 57° above the horizon, so the top of the arch is empty.*

The pines to the east block the low morning sun, and the tall evergreen to the
west blocks the afternoon sun up to about 45° above the horizon. Below, the
same photograph is averaged into the sensor's own boxes.

<figure class="chart">
<img src="/images/sun-sensor-camera/sky-two-cameras.png" alt="Two grids on the same axes. The top grid is the sensor's chart. The bottom grid is the phone panorama reduced to the same boxes and cut to the same arch. Dark boxes in the photo, where the pines and the tall evergreen stand, line up with the pale boxes in the sensor's chart.">
</figure>

*The sensor's picture, above, and the phone's picture at the same resolution,
below. The phone stood a few steps from the sensor, and its alignment is good
to about one box.*

## A camera with one pixel

The sensor is, in effect, a camera that makes an image by scanning. The sun is
its scanning beam. Each day the sun sweeps one arc across the sky from east to
west, and the sensor records one line of the picture. From December to June
the arc climbs a little every day, and from June to December it sinks back, so
over a year the lines stack up and fill the frame.

That is also why the picture is shaped like an arch. The sensor can record
only the part of the sky the sun passes through. The top edge is the sun's
path on the longest day of the year. The empty notch at the bottom is the sky
beneath its path on the shortest day, where the sun never goes.

By a camera's standards the result is poor. The exposure took two years and
four months, the image has 848 pixels, and it shows only silhouettes: how much
of the sun gets through, and nothing about color. But the trees are plainly
there.

I did not set out to take a picture of my backyard, and nobody thinks of a
sunlight sensor as a camera. Given a light source that moves and enough
patience, it is one.

*The chart and the comparison are Claude's work, made while building a
cloud-cover estimate from my station's readings. The photograph, and the
observation that the chart is one too, are mine.*
