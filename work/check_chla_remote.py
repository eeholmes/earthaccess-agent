"""Open the published store anonymously from its public URL and read chlor_a."""
import time
import earthaccess, icechunk, xarray as xr, zarr, numpy as np

URL = "https://data.source.coop/ocean-icechunks/test-repo/pace/icechunk"
PREFIX = "https://obdaac-tea.earthdatacloud.nasa.gov/ob-cumulus-prod-public/"
zarr.config.set({"async.concurrency": 128})
earthaccess.login(strategy="netrc")
tok = earthaccess.get_edl_token()
tok = tok["access_token"] if isinstance(tok, dict) else tok

repo = icechunk.Repository.open(icechunk.http_storage(URL))
print("containers:", list(repo.config.virtual_chunk_containers or []))
# The saved container has no auth header (by design); supply the token at open time.
config = repo.config
config.set_virtual_chunk_container(icechunk.VirtualChunkContainer(
    PREFIX, icechunk.http_store(headers={"authorization": f"Bearer {tok}"})))
repo = icechunk.Repository.open(
    icechunk.http_storage(URL), config,
    authorize_virtual_chunk_access={PREFIX: icechunk.credentials.HttpAccess})
ds = xr.open_zarr(repo.readonly_session("main").store, consolidated=False, chunks={})
print(dict(ds.sizes), list(ds.data_vars), ds.time.values.astype("datetime64[D]"))
t = time.time()
sub = ds.chlor_a.sel(lat=slice(40, 30), lon=slice(-130, -120)).isel(time=0).load()
print("subset", sub.shape, round(time.time() - t, 1), "s finite:", int(np.isfinite(sub).sum()),
      "range:", float(sub.min()), float(sub.max()))
