import json
import os
import subprocess

from fetch_routes import COMMUTER, METRO, OverpassTimeout, fetch_routes
from routes_to_geojson import routes_to_geojson

TILE_DEGREES = 10
# kind -> (filters, cache directory)
KINDS = {"metro": (METRO, "cache/tiles"), "commuter": (COMMUTER, "cache/commuter_tiles")}
OUTPUT = "data/transit.geojson"
PMTILES = "data/transit.pmtiles"
# south of Christchurch and north of Trondheim there are no metros, trams or commuter trains
SOUTH, NORTH = -50, 70


def fetch_tile(kind, south, west, size):
    """Elements in the tile, splitting it into quarters if Overpass can't do it in one go."""
    filters, cache = KINDS[kind]
    path = f"{cache}/{south}_{west}_{size}.json"
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    try:
        elements = fetch_routes(filters, south, west, south + size, west + size)
    except OverpassTimeout:
        print(f"Splitting {south},{west} ({size} degrees)")
        half = size / 2
        elements = [
            e for s in (south, south + half) for w in (west, west + half) for e in fetch_tile(kind, s, w, half)
        ]
    os.makedirs(cache, exist_ok=True)
    with open(path, "w") as f:
        json.dump(elements, f)
    return elements


def main():
    elements = {}
    for kind in KINDS:
        for south in range(SOUTH, NORTH, TILE_DEGREES):
            for west in range(-180, 180, TILE_DEGREES):
                tile = fetch_tile(kind, south, west, TILE_DEGREES)
                print(f"{kind} {south},{west}: {len(tile)} elements")
                for e in tile:
                    elements[e["type"], e["id"]] = e
    geojson = routes_to_geojson(list(elements.values()))
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    with open(OUTPUT, "w") as f:
        json.dump(geojson, f)
    print(f"Wrote {len(geojson['features'])} features to {OUTPUT}")
    # from z5, where tiles cover a country, to z14, beyond which MapLibre overzooms
    subprocess.run(
        ["tippecanoe", "--force", "--quiet", "-o", PMTILES, "-l", "transit", "-Z5", "-z14", OUTPUT],
        check=True,
    )
    print(f"Wrote {PMTILES}")


if __name__ == "__main__":
    main()
