# International metro lines

Builds a GeoJSON of subway, light rail, tram and commuter rail routes from OpenStreetMap.

Commuter rail is a `route=train` with `passenger=suburban`, `service=commuter` or `service=urban`,
or any `network:metro`; which of these mappers use varies by country, and where none are used
(e.g. much of Japan) commuter lines are missing.

Each route is only produced in one direction to avoid duplication.
Each feature has a `color`, a `kind` (`metro` or `commuter`) and an `offset`, where `offset` is for interline spacing,
i.e., two interlined colors get -0.5 and +0.5 offsets; while 5 get -2, -1, 0, +1, +2 offsets.

```
pip install -r requirements.txt
conda install -c conda-forge tippecanoe
python fetch_global.py
```

This writes `data/transit.geojson`, and `data/transit.pmtiles`, the same lines as vector tiles
in the layer `transit`, which MapLibre can load a piece at a time with the `pmtiles` library.

Overpass responses are cached per tile in `cache/`, so you can run the script multiple times
and not re-download the same data. This also allows it to be resumable from interruption.

## Potential errors

This repository uses OSM so only has as much coverage as OSM does; in addition the downloading and
conversion script are semi-reviewed slop.

As such this probably should not be used for any application more serious than mapping.
I find it unlikely that any lines are entirely incorrect, but they may be outdated or
missing.
