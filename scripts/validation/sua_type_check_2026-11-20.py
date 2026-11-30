"""SUA type check (2026-11-20). Which FAA Special Use Airspace (SUA) types drive
flag_dod_sua, and how much 5-layer NLCD wind area would return if only restricted (R)
and prohibited (P) areas counted. Upper-bound style: the other four gates are held fixed.
Underlies the R/P-only sensitivity in Methods (Special Use Airspace layer): 1.309 to
about 1.56 million acres.
Inputs: the Zenodo release data CSV (script 14), the parcel-to-facility crosswalk and
parcel geometries (licensed), and the FAA SUA shapefile. Console output only.
Run: PROJ_NETWORK=OFF pixi run -q python scripts/validation/sua_type_check_2026-11-20.py
Result 2026-11-20: 13,122 flagged; 735 touch R/P; 12,385 only MOA/W/A/D;
4,252 parcels / 249,157 ac re-enter; 5-layer 1.3093 -> 1.5585 M ac."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd, geopandas as gpd
from _config import FACILITY_CSV, PARCELS_WORKING_GPKG, BASE, OUTPUTS
r = pd.read_csv(OUTPUTS / "zenodo_release/v1.0/onsite_usable_area_parcels_v1.0.csv",
    usecols=["primary_obs_id","flag_lt_1ac","flag_urban","flag_dod_sua",
             "flag_usfws_critical_habitat","flag_airport_3km","wind_nlcd_pct_only_ac","wind_nlcd_5layer_ac"])
for c in r.columns:
    if c.startswith("flag"): r[c] = r[c].astype(str).str.lower().isin(["true","1"])
sl = pd.read_csv(FACILITY_CSV, dtype=str, usecols=["PARCEL_LID","obs_id"])
ex = sl.assign(o=sl.obs_id.str.split(",")).explode("o"); ex["o"] = ex.o.str.strip()
m = dict(zip(ex.o, ex.PARCEL_LID)); r["lid"] = r.primary_obs_id.map(m)
lids = r.loc[r.flag_dod_sua, "lid"].tolist()
p = gpd.read_file(PARCELS_WORKING_GPKG, where="PARCEL_LID IN (%s)" % ",".join(f"'{x}'" for x in lids), columns=["PARCEL_LID"])
s = gpd.read_file(BASE/"Data/wind_exclusions/FAA_SUA/Special_Use_Airspace.shp").to_crs(p.crs); s["geometry"] = s.make_valid()
types = gpd.sjoin(p, s[["TYPE_CODE","geometry"]], predicate="intersects").groupby("PARCEL_LID").TYPE_CODE.apply(set)
hasRP = types.apply(lambda t: bool(t & {"R","P"}))
print("flagged", len(lids), "joined", types.size, "R/P", hasRP.sum(), "other-only", (~hasRP).sum())
print(types.apply(lambda t: "+".join(sorted(t))).value_counts().to_dict())
g = r[r.lid.isin(set(types[~hasRP].index)) & ~r.flag_lt_1ac & ~r.flag_urban & ~r.flag_usfws_critical_habitat & ~r.flag_airport_3km]
print("re-enter parcels", len(g), "acres %.0f" % g.wind_nlcd_pct_only_ac.sum(),
      "5-layer %.4f -> %.4f M ac" % (r.wind_nlcd_5layer_ac.sum()/1e6, (r.wind_nlcd_5layer_ac.sum()+g.wind_nlcd_pct_only_ac.sum())/1e6))
