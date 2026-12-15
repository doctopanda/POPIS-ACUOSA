# Data provenance and operational rules
- Geometry: https://github.com/MacWilliXD/INEGI-geojson/blob/main/geojson_descargas/AGEM_26.geojson (blob 526e180444cecda76b773562d09858d7b329e4bd); public mirror of INEGI 2025, simplified per ring with 0.002-degree tolerance. Not a legal boundary, not topology-preserving.
- Municipal population: https://github.com/lapanquecita/poblacion-estimada/blob/main/poblacion_municipal/total.csv (blob 729afbf21a5e93f6e1e621b8afce57fe87acabc6), filtered to 72 Sonora municipalities. Official reference: https://www.gob.mx/conapo/documentos/reconstruccion-y-proyecciones-de-la-poblacion-de-los-municipios-de-mexico-1990-2040. Secondary copy; verify against official original.
- Atlas uses local JSON import: {"rows":[{"code":"26001","period":"2025-03","cases":null,"population":null,"actions":null,"source":"source and cut"}]}. Null is missing; zero is confirmed zero. One row per code and period. No internal data published.
- GitHub Actions public-source discovery runs Thursdays 14:30 UTC if Actions is enabled. Output is an audit artifact, not automatic publication or data validation. 
- Enable Pages in Settings > Pages > Deploy from a branch > main > /(root) if not already enabled.
- Map tiles: OpenStreetMap attribution retained; no bulk downloading. Local input never uploaded by atlas.
