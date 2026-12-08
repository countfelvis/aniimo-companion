# Development checkpoint — December 7, 2026

Base: c712512956f21102aaa2ed1b6c0b8ebce82597ed (RC54.129). Candidate removes Bloom activation bookkeeping from Atlas and Pathfinder; legacy save keys intentionally remain untouched. Known markers are navigation references, not proof of player unlocks. Existing approximate map positions are retained, not certified. The original aniimomap.org provider explicitly says its data is a July snapshot (https://aniimomap.org/); compare individual pins with https://aniimo.guide/en/map and https://aniimoguide.com/interactive-map before claiming current precision.

Season 2: official announcement https://www.aniimo.com/newslist/detail/100342 confirms December 10; https://www.aniimopocket.com/patch-notes/2026-12-10/ corroborates announced events. These are previews, not released data. No new collection cards until stage and form are verified; coordinate with existing release task.

Gate: candidate Chromium/WebKit screenshot and interaction tests, catalogue audit; no beta until migration, scanner and size checks pass. Next: independently verify markers; scanner appearance and manual correction tests; artwork separation; coherent collectible card design; acquisition and secondary menus. No save schema changes in this pass.

December 7 follow-up: scanner punctuation recognition deployed at 4e319425; collectible rims and Atlas controls updated at a0248b1 (verification pending at inspection). Official November 27 launch announcement and December 3 preview rechecked; December 10 remains future, so no released forms inferred. Candidate adds explicit scanner ambiguity and draft-isolation assertions to both browser engines. Promote only after candidate verification; existing artwork extraction and season preview data remain intact.
