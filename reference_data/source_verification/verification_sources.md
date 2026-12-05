# Authoritative source verification

Retrieved 2026-12-05. Cached files and SHA256 values are pinned in verified_cache_manifest.json. Normal notebook reruns use the local cache.

## Original study observations

- Study: Botterell et al. (2025), *A global assessment of microplastic abundance and characteristics on marine turtle nesting beaches*, DOI https://doi.org/10.1016/j.marpolbul.2025.117768.
- Original data: Botterell and Godley, BODC Published Data Library, DOI https://doi.org/10.5285/2d63df35-b445-7964-e063-55d1a68be8a3, version 1.
- Metadata API: https://www.bodc.ac.uk/data/published_data_library/api/doi/2d63df35-b445-7964-e063-55d1a68be8a3 .
- Public download flow: POST `/data/published_data_library/api/download/prepare/{uuid}`, then POST `/download/check/{uuid}`. The published client directs the ready filename to `https://www.bodc.ac.uk/data/published_data_library/catalogue/10.5285/123/{filename}`. Downloaded filename: RN-20261129044536_2D63DF35B4457964E06355D1A68BE8A3.zip. Local cache: bodc_original_dataset.zip.
- Licence confirmed by BODC metadata and DataCite: UK Open Government Licence v3, https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/ . Credit the original data creators and DOI when using the cached observations.

Exact decimal coordinates, calendar date, country and shoreline identity match the two questioned records. Jekyll Island (2018-10-31) and Joao Barrosa (2018-11-18) each have ten subsamples with positive sand volume and zero plastic counts. The independently supplied beach totals and average items/m3 are also zero. Zero is a verified measured result, not an assumed missing token. audit/source_verification_matches.csv preserves the 20 supporting observations and sample codes.

NCEI accession metadata for 0308031 was successfully retrieved and cached as ncei_accession.html. Its archive download endpoint returned a navigation page; direct archive paths failed or timed out during the cloud migration. This limitation was overcome using the original study's BODC dataset, not by inferring values from the NOAA export.

## Authoritative database classifications

Source: https://www.ncei.noaa.gov/products/microplastics/help . Cached HTML: probe_4.txt, retrieval 2026-12-05. Definitions are a current published snapshot; their full historical version history is not established.

The published setting-specific top bounds are strict for Beach, sediment and Nurdle Patrol. Equality at 40000 or 200 is excluded from Very High and belongs to the corresponding published High range. Beach zero belongs to Very Low. No operator is changed to manufacture agreement.

Other interior bounds are shared by adjacent published ranges. Those ambiguities remain unresolved: preserve the reported labels, set a review flag, and withhold class_for_analysis/class_range_for_analysis. The original source fields and all supported corrections remain traceable. Do not present masking as resolution.

Current policy, units and endpoint closures are exported to documentation/classification_policy.csv. Evidence-backed original/corrected cells are in audit/classification_corrections.csv; per-record eligibility and unresolved statuses are in audit/classification_decisions.csv.


Current cleaning review (2026-12-05): cleaning_review_sources.json caches compact NCEI accession descriptions/structured time periods and publisher-deposited Crossref author metadata, with source URLs and retrieval dates. Metadata was obtained for 95 of 96 accessions; accession 0299220 timed out. The source extraction date is not documented. These metadata excerpts support review flags, not invented timestamps or concentration conversions. Crossref works 10.1038/s41598-021-85939-3 and 10.1007/s11270-021-05323-9 establish the three damaged author hyphens; only those verified names are repaired. Current NOAA help still prints overlapping Beach/sediment intervals; the archived NOAA definitions remain the evidence for this export's original four-setting vocabulary. No new endpoint inclusivity is inferred from a changed portal interface.
