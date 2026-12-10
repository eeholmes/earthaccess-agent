"""Small virtual Icechunk of PACE OCI L3M BGC v3.2 4 km chlor_a, 3 days.

Run with the venv at ~/venvs/pace-virtual:
    ~/venvs/pace-virtual/bin/python -I work/build_chla_icechunk.py
Writes a local repo to data/pace_chla_icechunk (not committed).
"""
import json
import os
import shutil
import time

import earthaccess
import icechunk
import numpy as np
import xarray as xr
from virtualizarr.parsers import HDFParser

KEEP = ["chlor_a", "lat", "lon"]
ALL = ["carbon_phyto", "chlor_a", "eightbitcolor", "lat", "lon", "pic", "poc", "rgb"]
DROP = [v for v in ALL if v not in KEEP]
REPO = "data/pace_chla_icechunk"
PREFIX = "https://obdaac-tea.earthdatacloud.nasa.gov/ob-cumulus-prod-public/"

t0 = time.time()
def log(*a):
    print(f"[{time.time() - t0:6.1f}s]", *a, flush=True)

earthaccess.login(strategy="netrc")
granules = earthaccess.search_data(
    short_name="PACE_OCI_L3M_BGC", version="3.2", granule_name="*.4km.nc",
    temporal=("2026-10-29", "2026-10-31"),
)
log("granules:", len(granules))

parts = []
for g in granules:
    # Daily product, one file per day. Time comes from CMR's granule time_start
    # (the in-file time_coverage_* spans more than one day, so it is not used).
    day = np.datetime64(g["umm"]["TemporalExtent"]["RangeDateTime"]["BeginningDateTime"][:10], "ns")
    v = earthaccess.virtualize(
        [g], access="https", parser=HDFParser(drop_variables=DROP),
    )
    parts.append(v.expand_dims(time=[day]))
    log("virtualized", g.data_links()[0].rsplit("/", 1)[1])

vds = xr.concat(parts, dim="time", coords="minimal", compat="override",
                combine_attrs="override")
log(vds)

if os.environ.get("ICECHUNK_DEST") == "source-coop":
    # Source Cooperative: temporary S3 creds from ~/.source-coop (never printed or saved).
    c = json.load(open(os.path.expanduser("~/.source-coop")))
    storage = icechunk.s3_storage(
        bucket="ocean-icechunks", prefix="test-repo/pace/icechunk",
        region=c["region_name"], endpoint_url=c["endpoint_url"],
        access_key_id=c["aws_access_key_id"], secret_access_key=c["aws_secret_access_key"],
        session_token=c["aws_session_token"], force_path_style=True,
    )
else:
    shutil.rmtree(REPO, ignore_errors=True)
    storage = icechunk.local_filesystem_storage(REPO)
config = icechunk.RepositoryConfig.default()
config.set_virtual_chunk_container(
    icechunk.VirtualChunkContainer(PREFIX, icechunk.http_store()))
repo = icechunk.Repository.create(storage, config)
repo.save_config()
session = repo.writable_session("main")
vds.vz.to_icechunk(session.store, mode="w")
snap = session.commit("PACE OCI L3M BGC v3.2 4km chlor_a, 2026-10-29..31")
log("committed", snap)
