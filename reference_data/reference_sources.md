# Geographic and protocol reference sources

Inspected on 2026-12-05. Full inventory: reference_inventory.csv. Normal notebook reruns use cached files and never download geography.

## Used geographic reference

[Natural Earth admin-0 countries](https://www.naturalearthdata.com/downloads/10m-cultural-vectors/10m-admin-0-countries/), v5.1.1.
[Direct ZIP](https://naciscdn.org/naturalearth/10m/cultural/ne_10m_admin_0_countries.zip).
[Terms](https://www.naturalearthdata.com/about/terms-of-use/): public domain; local caching and redistribution permitted.
Cached ZIP SHA256: ce1ac7036499a0edd641fbc093cd209a98f96a49d2eca8480aaacad35138a7f6. Embedded CRS: `GEOGCS["GCS_WGS_1984",DATUM["D_WGS_1984",SPHEROID["WGS_1984",6378137.0,298.257223563]],PRIMEM["Greenwich",0.0],UNIT["Degree",0.0174532925199433]]`.
The notebook imports pyshp as shapefile, uses shapely for strict containment, and treats longitude as x and latitude as y.
The visible vocabulary mapping, invalid geometries and antimeridian risks are in boundary_vocabulary_mapping.csv.
Boundary-only hits, overlaps, invalid geometry, flagged disputed names and unmapped labels cannot fill a value.
Geometries are not silently repaired or buffered. Multipart spans are inspected for antimeridian risk.
Modern de facto boundaries and generalized coastlines do not resolve historical jurisdiction or offshore country attribution.
The disputed-name screen is not an exhaustive geopolitical authority; all results stay review-only. No EEZ attribution is performed.

## Investigated alternatives, not used for filling

- [Natural Earth states/provinces](https://www.naturalearthdata.com/downloads/10m-cultural-vectors/10m-admin-1-states-provinces/), advertised 5.1.1: public domain, but publisher notes beta coverage and administrative changes. No historical/country-consistent state mapping was established, so no archive was downloaded or assignment made.
- [IHO Sea Areas v3](https://www.marineregions.org/download_file.php?name=World_Seas_IHO_v3.zip), 2018, DOI 10.14284/323: registration flow, CC BY-NC-SA 4.0, publisher redistribution conditions. Not obtained; CRS unverified. Mixed region/subregion vocabulary needs an explicit hierarchical mapping before any marine polygon use.
- [GeoNames export](https://www.geonames.org/export/): CC BY and as-is accuracy; daily changing data. No snapshot used. Named-beach identity cannot be inferred from a nearby gazetteer point without validated site/context evidence. No proximity matching is performed, so no distance_km fields are exported.

## Measurement/protocol documentation

- [NOAA tutorial](https://www.ncei.noaa.gov/products/microplastics/help): setting-dependent unit families and comparability limits.
- [Nurdle Patrol accession 0259486](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.nodc:0259486): describes a recommended 10-minute hand-picking survey starting after the first nurdle. This does not establish actual duration for invalid zero-minute entries, because recorded durations vary. No reported standardized amount is recalculated.

Documentation was consulted for interpretation; it is not a location or effort observation donor.

## Classification/source verification

See source_verification/verification_sources.md, pinned cache manifest, audit/source_verification_results.csv and classification_corrections.csv. Authoritative BODC zero observations and NOAA strict definitions support eight class/range corrections; ambiguous shared endpoints remain withheld.
