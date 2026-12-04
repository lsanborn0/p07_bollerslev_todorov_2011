# Manually-Created Data

This folder is used to hold manually created data that cannot be easily replicated.
You may keep data here and keep it under version control if it is small enough.
Keeping this data under version control can provide some peace of mind
that the data is not inadvertently modified.
Also, keep in mind that Git LFS is a good option if the data is large.

## `figure_a1_tod_digitized.csv`

The time-of-day factor TOD_i read off Figure A.1 of Bollerslev and Todorov (2011,
*Journal of Finance* 66(6), p. 2206), which is Figure 6 in the course's
working-paper numbering. The paper does not publish these numbers, so the
replication test for Figure 6 (`src/test_figure6_replication.py`) compares our
estimates with this curve.

- Columns: `bar` (1-80, the 5-minute increment), `time_cst` / `time_et` (end of
  the increment; the paper's axis is CST), `tod_paper`.
- How: the figure's raster was extracted from the PDF and traced by a script
  (not committed, since it needs the copyrighted PDF). Axes were calibrated from
  the figure's own tick marks (TOD 0.4-2.0 linear; 8:35-15:15 CST, with the 80
  points at 8:40, 8:45, ..., 15:15). Each value is the centroid of the curve's
  pixels in that point's column, or the extreme pixel at a local peak or trough.
- Precision: about +-0.01 for most points and +-0.03 at the sharpest turns, from
  the ~2 pixel line width (1 pixel = 0.005 TOD).
- The digitized curve averages 0.998.
