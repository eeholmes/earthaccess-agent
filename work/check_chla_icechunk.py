"""Reopen the local store read-only and read real chlor_a values."""
import time
import earthaccess, icechunk, xarray as xr, zarr
import numpy as np

earthaccess.login(strategy="netrc")
# The source needs an Earthdata bearer token. Pass it at open time only; never
# call save_config() with it, or it would be written into the store.
token = earthaccess.get_edl_token()
token = token["access_token"] if isinstance(token, dict) else token
zarr.config.set({"async.concurrency": 128})
PREFIX = "https://obdaac-tea.earthdatacloud.nasa.gov/ob-cumulus-prod-public/"
config = icechunk.RepositoryConfig.default()
config.set_virtual_chunk_container(icechunk.VirtualChunkContainer(
    PREFIX, icechunk.http_store(headers={"authorization": f"Bearer {token}"})))
repo = icechunk.Repository.open(
    icechunk.local_filesystem_storage("data/pace_chla_icechunk"), config,
    authorize_virtual_chunk_access={PREFIX: icechunk.credentials.HttpAccess},
)
ds = xr.open_zarr(repo.readonly_session("main").store, consolidated=False, chunks={})
print(ds)
print("time:", ds.time.values)
t = time.time()
sub = ds.chlor_a.sel(lat=slice(40, 30), lon=slice(-130, -120)).isel(time=0).load()
print("subset", sub.shape, "s:", round(time.time() - t, 1))
print("finite:", int(np.isfinite(sub).sum()), "min/max:", float(sub.min()), float(sub.max()))
