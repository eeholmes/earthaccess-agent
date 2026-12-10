import earthaccess

results = earthaccess.search_data(
    short_name="PACE_OCI_L3M_AOP",
    version="3.2",
    granule_name="*.4km.nc",
    temporal=("2026-10-29", "2026-10-31"),
)

urls = [url for g in results for url in g.data_links(access="external")]
print(len(urls))
print("\n".join(urls))
