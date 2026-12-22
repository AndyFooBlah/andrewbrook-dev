# Figures for "My sunlight sensor is a very slow camera"

`make_figures.py` draws the two figures that set a phone panorama beside the
sensor's chart in the post at `/writing/sun-sensor-camera/`.

```bash
python make_figures.py --wide <wide panorama> --out ../../public/images/sun-sensor-camera
```

It needs numpy, pandas, matplotlib and Pillow.

## What is and is not published

The panorama is not kept in this repository, and the script never writes it
out. Both figures show it only as box averages, and only inside the part of
the sky the sensor has readings for, which is the part the sun crosses. The
ground, the house and the yard lie outside that part and do not appear.

- `sky-photo-arc.png` shows the photograph in boxes a quarter as wide and a
  quarter as tall as the sensor's (1.25° by 0.625°). `--fine` sets the divisor;
  2 gives a coarser picture.
- `sky-two-cameras.png` shows the sensor's chart above the photograph averaged
  into the sensor's own boxes.

## Inputs

- `site_map.csv`: one row per patch of sky (5° of direction by 2.5° of height).
  `T` is the 95th percentile of measured sunlight divided by clear-sky sunlight
  with the sun in that patch, over the record from August 2024 to December
  2026; `n` is the number of readings. Patches with fewer than 40 readings are
  left out, and so are readings with the sun less than 8° up. The file holds
  no location. It was exported once from the weather project that produced the
  original chart (`public/images/sun-sensor-camera/sky-map.png`, copied as it
  was made).
- The wide panorama, in a copy 1999 px wide.

## How the panorama is placed on the chart's axes

A phone panorama is a cylinder unrolled. Columns are evenly spaced in
direction, and a row's height above the horizon is
`atan((horizon_row - row) / f)`. The panorama needs three numbers: `f` (pixels
per radian), the direction of its left edge, and the row of the horizon. They
are in `CAL` at the top of the script and were set as follows.

- **Scale.** `f` was chosen so that the panorama keeps about 80% of the lens's
  vertical field of view, and was checked against a second, narrower panorama
  through landmarks the two share.
- **Direction and height.** The sun is in the frame. Its position at the time
  of the photo fixes the direction of the left edge and the row of the
  horizon. The copy used carries no capture time, so the time is an estimate
  (mid-morning on 21 December 2026). An error of 15 minutes moves the picture
  about 3.5° sideways and 1° vertically.

The phone also stood a few steps from the sensor, so nearby trees shift by a
few degrees between the two pictures. Taken together the alignment is good to
about one box. It was not fitted to the sensor's chart.
