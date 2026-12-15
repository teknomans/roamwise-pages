# Offline travel data

Bundled 7 November 2026. These reference datasets are approximate and are not official border-adjudication data.

- `countries.geojson`: [datasets/geo-countries](https://github.com/datasets/geo-countries), derived from Natural Earth 1:10m Admin-0 countries. The data package and Natural Earth data are published as public domain / PDDL; see the repository's attribution and license. Boundaries reflect de facto geography, include known disputed / special-area limitations and must not be used as exact legal border lines. The app uses an uncertainty buffer of at least 3 km near a polygon boundary and does not identify uncoded areas automatically.
- `airports.json`: 8,799 IATA-coded open large, medium and small airports, derived from [datasets/airport-codes](https://github.com/datasets/airport-codes) / [OurAirports](https://ourairports.com/data/). Names, country and city were selected; timezone was derived locally using the installed `tz-lookup` package. Original coordinates are omitted from this reduced file. Source data is stated to be public domain, and the data-package formatting is PDDL. Airport-code intellectual-property and upstream source limitations are documented by the source project. No endorsement is claimed. Duplicate source code rows were checked; any conflicting country assignments must be flagged ambiguous, not silently resolved.
- `data-manifest.json`: sizes and SHA-256 hashes for the exact bundled files, created during this implementation.

The files are packaged with the native apps. Browser location processing downloads these files from this local app server, not a remote geocoding API. Update and independently review the data before a public release.

## Pinned reproduction check (18 November 2026)

The bundled country file is byte-for-byte identical to geo-countries revision `72f7d8069cbeef76757b3a49a1c38f8a7b5b5fd0`. All 8,799 reduced airport records can be reproduced from airport-codes revision `0ebaf2a8ab955eb542f84b7b5960ecf563f64edc`, with timezones derived using `tz-lookup@6.1.25`. The historical CSV stores latitude before longitude.

This reproduces the bundled snapshot; it does not establish an unrecorded original download event or resolve the source project's airport-code rights caveat. Run `python scripts/audit-dataset-provenance.py` for the hash and field comparison. The audit never replaces app data.

The primary OurAirports repository also publishes an [Unlicense dedication](https://github.com/davidmegginson/ourairports-data/blob/e0e797e5f8403e9b537d6ad508e0370d3c2e706c/LICENSE), explicitly permitting commercial use and distribution. A copy is bundled in `licenses/OurAirports-UNLICENSE.txt`. This confirms the publisher's stated permission; it does not erase the intermediary's caveat about independent source and code-list rights.

Upstream contributor credit: [GeoNames](https://www.geonames.org/) is named in OurAirports' credits. GeoNames publishes its geographic data under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and permits commercial use. This app uses the reduced OurAirports-derived airport table described above; no direct GeoNames service is called. Individual upstream-contributed rows are not identified in that table. Credit is retained without implying endorsement or claiming all airport data is exclusively GeoNames data.

## Timezone data license and public copy

Timezone-data attribution and database access

Contains information from timezone-boundary-builder, made available under
Open Database License 1.0 (ODbL). Geographic data: copyright OpenStreetMap
contributors. https://www.openstreetmap.org/copyright
https://github.com/evansiroky/timezone-boundary-builder
https://opendatacommons.org/licenses/odbl/1-0/

The tz-lookup 6.1.25 library code is CC0; its README identifies the boundary
data source above. Roamwise derives airport timezone assignments locally.
Assignments are approximate and may be outdated near changed boundaries.

The Eagle Group Advantage, LLC offers the reduced airport database under
ODbL 1.0 to the extent it holds applicable database rights. Underlying
contents retain their separate rights and source licenses. Airport data:
OurAirports public-domain dedication, via datasets/airport-codes (formatting
PDDL). Upstream GeoNames credit retained under CC BY 4.0:
https://www.geonames.org/ and https://creativecommons.org/licenses/by/4.0/
No endorsement by those providers, IATA or ICAO is claimed. This does not
grant third-party rights the publisher does not hold or license app code.

An unrestricted machine-readable copy, source information and license are
available free at https://roamwise.tegadv.com/data/airports.json and
https://roamwise.tegadv.com/data/README.md . No traveler data is included.
