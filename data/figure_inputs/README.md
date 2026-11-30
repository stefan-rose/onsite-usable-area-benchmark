# Figure inputs

`fig_bins_2026-07-31.csv` holds national usable-area totals by parcel size bin. It has
one row per technology, scenario and bin, in acres. It contains aggregates only and no
parcel-level or licensed data.

- **Origin.** The solar and NLCD rows were aggregated on 31 July 2026 from the
  per-parcel outputs of scripts `02`–`04`, `07`, `08` and `10`. Parcels are de-duplicated
  across state files before summing. The reV Parcel Joined rows were updated on
  10 November 2026 to the FY26 parcel-joined raster (script `03`).
- **Use.** Script `13` carries the solar and NLCD rows through unchanged into
  `figures/data/fig_bins.csv` (Figure 3) and `figures/data/fig_headline_totals.csv`
  (Figure 2). It replaces the reV wind rows with the 90 m grid runs from script `12`.
  Script `12` check C2 compares its default-turbine wind bins with this file.
- **Check.** Script `14` check K5 recomputes every figure row from the per-parcel
  outputs. The same totals are in `summary_by_size_bin_v1.0.csv` of the Zenodo release
  (doi:10.5281/zenodo.24354306). On 30 November 2026 all 40 solar and NLCD rows here
  matched that summary within 0.4 ac (rounding).
