# Development checkpoint — December 7, 2026

Base: c712512956f21102aaa2ed1b6c0b8ebce82597ed (RC54.129). Candidate removes Bloom activation bookkeeping from Atlas and Pathfinder; legacy save keys intentionally remain untouched. Known markers are navigation references, not proof of player unlocks. Existing approximate map positions are retained, not certified. The original aniimomap.org provider explicitly says its data is a July snapshot (https://aniimomap.org/); compare individual pins with https://aniimo.guide/en/map and https://aniimoguide.com/interactive-map before claiming current precision.

Season 2: official announcement https://www.aniimo.com/newslist/detail/100342 confirms December 10; https://www.aniimopocket.com/patch-notes/2026-12-10/ corroborates announced events. These are previews, not released data. No new collection cards until stage and form are verified; coordinate with existing release task.

Gate: candidate Chromium/WebKit screenshot and interaction tests, catalogue audit; no beta until migration, scanner and size checks pass. Next: independently verify markers; scanner appearance and manual correction tests; artwork separation; coherent collectible card design; acquisition and secondary menus. No save schema changes in this pass.

December 7 composition candidate: elemental face shading, inset frame detail, compact mobile headers, acquisition surface hierarchy and smaller unselected Atlas pins. No data or coordinate changes. Browser verification required before promotion; location accuracy and gesture improvements remain open.

December 8: candidate regression traced to initial region being discarded from search and terrain fallback background being cleared unconditionally. Restore initial region filtering and directory visibility; retain same-source terrain background with existing error fallback. Existing two-location and terrain pixel tests unchanged. Await browser gate.

December 8 release gate: live dev composition/Atlas deployed; add scanner appearance ambiguity and draft independence assertions to both browser engines. Beta remains gated on verification. Official announcement still dates Season 2 to December 10; no released catalogue data added.

December 8 Atlas gesture candidate: anchor pinch to moving midpoint, capture active drag pointers, retain pin tap behavior; add browser regression. No coordinate or save changes. Await Chromium/WebKit gate before main promotion.

## December 10: Separate dev and beta verification

Dev is the visual and interaction candidate. Keep the live beta unchanged while this pass is underway. The release workflow tests Chromium and WebKit on the dev checkout, then builds and tests the exact unpublished beta package from the pinned public beta reference. Verify that reference still matches beta before promotion. The builder enforces the 25,000,000-byte package cap and preserves the existing beta save namespace and account code.

The packaged fixture check exercises an existing local collection, guest fallback, import/reload, and read-only planning. It deliberately blocks external requests and service workers. It does not establish live Discord sign-in or save synchronization. Before beta promotion, separately verify OAuth, cloud load/save/reload from two isolated browser contexts using a disposable save, and upgrade from an already-cached beta tab. Do not use a live player's collection as a test fixture.
