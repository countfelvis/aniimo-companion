# Wild encounters in the World Atlas

The World Atlas keeps the existing [TH.GL terrain embed](https://www.th.gl/developers) and its attribution. The Companion lists exact-form habitat records in its own in-app browser. It uses the provider's documented `types`, `center`, and `zoom` parameters only when the provider has points for the exact form in the selected area. The provider's public English embed and Aniimo database also supply 133 verified exact type IDs. The Companion filters to those types even when no specific pin or center has been independently verified. Every documented habitat, including those without an exact provider type, is searchable across both worlds. An encounter with no confirmed type is labeled as a search area; travel markers are not reported as wild spawns. Published coordinates in a source's game coordinate system can be copied separately and are not transformed into invented map clicks.

Initial verified mapped areas (not a claim that an Aniimo is currently spawned):
- [Coraldune Tempelody](https://aniimo.th.gl/db/aniimo/aniimo_tempelody): Sunset Shoals, four map points. The Area Rewind trigger still applies.
- [Springwater Sugarslime](https://aniimo.th.gl/db/aniimo/aniimo_sugarslime): Frostbound Reaches, three map points. Exact conditions are not documented in the catalog.
- [Basic and Tempest Wavwal](https://aniimo.th.gl/db/aniimo/aniimo_wavwal): Icewind Coast.
- [Basic, Nighttime and Coraldune Stashix](https://aniimo.th.gl/db/aniimo/aniimo_stashix): selected exact-form provider records in Sunset Shoals and Tidehaze Isle.
- [Basic Gachapus](https://aniimo.th.gl/db/aniimo/aniimo_gachapus): Crescent Bay.
- [Waterfall Dewple](https://aniimo.th.gl/db/aniimo/aniimo_dewple): Cloudreach Falls. Follow the rock/geyser trigger.

Sources and alternative evolution routes remain available on the Acquisition sheet. They are collapsed instead of competing with the route and its primary action.

Card acquisition links open an exact-form encounter sheet with the region and known conditions above the map. The same map URLs retain their exact-form layers and provider attribution. “Open full Atlas” preserves the location and opens the browsing controls in-app. The normal World Atlas entry is unchanged.

The focused hunt uses the unique regional `bloom_nurture` marker (not the generic travel “Bloom” category) and a centered terrain-only preview with its own zoom controls. No other provider marker layer is shown at any zoom. The full Atlas remains interactive and retains its normal filters. Focused wild routes use a real exact-form point inside the provider's named-region polygon; known region-only habitats retain an honest search-area label.

Snapshot: [TH.GL English embed](https://aniimo.th.gl/embed/maps/Idyll), [Idyll CBOR markers](https://cdn.th.gl/aniimo/nodes/idyll.6e0baa496c4d5b879d6da3f21bd1f744.raw), [English labels](https://cdn.th.gl/aniimo/dicts/en.json?v=81652fac42297fd108b100db79806a32). `build-atlas-focused-points.py` picks one confirmed center and a count per type/region, rather than bundling provider tiles or the raw map database. Marker-world coordinate order is the provider embed's x,y order.
