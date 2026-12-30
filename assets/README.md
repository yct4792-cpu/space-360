# Space 360 assets

`manifest.json` lists the 123 source files (path, source URL, SHA-256, bytes, width, height, credit).
They are downloaded and checked by `tools/fetch_assets.py` (run by the "Fetch and verify assets" GitHub Action),
which only keeps a file whose SHA-256 and size match. `fetch-report.json` says which files are verified.
`build/` holds browser-ready copies made by `tools/build_assets.py`; originals are never changed or downsampled.

The app loads only what a scene needs: 2K maps first, then 4K copies or the 8K originals on devices that can hold them.
If a file is missing, the app keeps its procedural surfaces.

See `CREDITS.md` for sources and licences.
