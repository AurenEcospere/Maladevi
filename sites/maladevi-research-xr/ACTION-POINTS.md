# Maladevi Research XR • 13 December 2026

## Release and landscape
- [x] Published the static v20d overview at https://maladevi-temple.demo.architure.aurenecosphere.com/?v=v20d&view=target4&t=1. Verified 96 release entries and inspected the live desktop view. The first load was slow. See output/web-hostinger-release/v20d/manifest.json and publication.jsonl.
- [x] Used original DJI imagery in Real/model photo/Video for terrain. See output/timeline-evolution/drone-v18/terrain-20.json. The 3,043,322 observations include repeats and trees. The ground beneath foliage, stair alignment and retaining wall are estimates. The far valley retains regional terrain.
- [x] Local v20e interpolates gaps behind the northeast steps. Automated verify_site.mjs checks 230 rock groups and 38 tread centres on two grids.
- [ ] Confirm control points with a surveyed baseline. Check rear cliff, trees, exposed ledges and enclosure against additional views. Exact scale, individual carvings and complete collision coverage remain open. Free orbit is an inspection camera.
- [ ] Resolve the pre-existing Blender checksum mismatch in npm run verify before accepting the master. The web work leaves Blender untouched.

## Action_Points.docx
| Items | Implemented or available | Pending |
|---|---|---|
| 1,8,16–18,31 | WebXR controls, mobile terrain, proximity detail, walking checks, VR explanation controls and AR entry | Physical headsets, marker alignment, MR, controller and comfort trials |
| 2,19–21 | English and Hindi speech, tours and free exploration | Full translation review. Third language excluded by user |
| 3,9,10,23 | Photo references, film, knowledge graph, search and layered interpretation | Archive coverage, reviewed external links, recorded spatial interviews |
| 4–7 | Drone surface, estimated restoration, weather and baked ray occlusion | TLS, submillimetre object scans, dense ground recovery, watertight surfaces, real-time ray tracing and 4K device profiling |
| 11–13,35–37 | Timeline, comparison, visitor and scholar views, X-ray and interpretive scenarios | Physical weathering validation and piecewise reconstruction. 5.jpeg applies only to the interpreted hall |
| 14,15,24 | Local Node rooms and profile storage, static hosted bundles with browser storage | Hosted multiplayer, server analytics and load testing |
| 22,25–30,32–34 | Consent, opt-out, view direction, dwell and depth signals, feature-based ranking, SHAP, LIME, narrative and feedback | Trained model, evaluation, eye tracking and longitudinal validation |
## Local v22a • rear tower, landscape and navigation

- [x] Present-day rear view at http://127.0.0.1:8788/?v=v22a&view=target5&t=1. DJI_0010 and 0021 guided the exposed red courses and ribbed crown. The 26 backing courses and 68 infill blocks use the existing derivative. Rib count follows the component record. Fluting, color, damage depths, stone joints and inferred beds remain estimates.
- [x] Reprojected multi-view colors to the rocks. Within a 1.05 m search radius 38,196 of 53,820 western vertices had nearby support. This is a texture confidence heuristic. Occlusions, foliage and differing reference frames preclude a surveyed 1:1 claim.
- [x] Expanded the paved southeast return. Run node scripts/verify_clearance.mjs for the signed walking movements and drop checks in both eras. The 10 cm sample in scripts/map_se.mjs estimates 64.09 to 71.97 square metres in the current scene and 66.92 to 76.44 in the restored scene. These figures concern virtual floor access with the packaged navigation grid, with no dynamic trees or headset lean.
- [x] Defer hidden Quest batches until caliper activation, skip hidden instance packs, delay the film, avoid partial scene draws, and use lighter geometry and foliage in motion. The 80-frame 1250×901 local test discarded 8 warmup intervals. Median 34.7 ms, p90 41.6 ms, moving pixel ratio 0.55, 783,057 submitted triangles, 2.275 s to hide loader. First baseline 708 ms and 4,287,028 triangles. Cache and competing GPU loads varied. No controlled speedup or production guarantee. Harness archived under output/timeline-evolution/drone-v18/bench21.*.
- [ ] Review the remaining simplified ledges, tree species, tower damage and distant valley. Profile physical devices and cold network loads. No v22a deployment yet. Include rear.js, west-courses.js, orbit_lod.js and both new binary files in any future scoped release. Preserve the three hosted bundles.

### v22d south terrace and rear
- [x] Widen court up to 2.65 scene metres, reopen west section, test 13 m sweep and edge stop in both eras.
- [x] Replace isolated southwest profile with fractured ledge, recheck sampled ray coverage on both terrain grids and inspect local desktop.
- [ ] Survey calibration, remaining paving seam and hillside fidelity, physical XR timings.
- N/A for this pass — master edits and deployment.

- v22f local http://127.0.0.1:8788/?v=v22f&view=target3&t=1. Revised the rejected grooved rear face using joints and vertex colours from DJI_0004 at 35.6s, checked against 45.4s. Regenerate with scripts/west_face.py. Clamp the vertical row coordinate at the lip before advancing in depth or the cap becomes a ramp. verify_site checks maximum height. Estimated depths, remaining vegetation and temple junction need visual review.

### v23b front approach
- [x] Taller visible gate, lower exterior risers, preserved closed gate and restored passage. Twelve mesh samples within 1 cm of walking heights.
- [x] Replaced the thin northeast fin with split outcrops. Checked local desktop porch and front views.
- [ ] Register rock depths against drone images, refine remaining cliff bands and verify on headset.
- N/A for this revision — hosting and Blender master changes.

### v23d graphics and east court
- [x] Four vegetation levels, persisted Sparse across reload. Tested Low and Medium switching and disabled High and Ultra locally.
- [x] Extended east paving and boundary. Checked the 14 to 20 m walk axis and parapet stop in both eras.
- [ ] Future Unreal models and physical headset validation.
- N/A for this revision — production publishing.

### v24e south terrace and southeast wall
- [x] Local http://127.0.0.1:8788/?v=v24e&view=target4&t=1. User requested 30-40% more room with earlier west termination. DJI_0004 at 4, 13.8 and 24.7 seconds informed coping, pier, apron and wall courses. The old enlarged base and facing diverged across the bend. Retest the corner rays and inverse walk masks whenever changing sites/maladevi-research-xr/public/js/terrace.js or site.js.
- [x] scripts/court_area.mjs samples a 10 cm grid across z >= 5.6, x -10 to 22 with active static masks. v23d baseline 89.63 present and 95.82 restored square scene metres. No dynamic tree obstacles in this test.
- [ ] Survey registration, actual-device performance and finer vegetation and masonry fidelity.
- N/A for this pass — publication and master edits.

## 2026-12-13 · v26a timeline, arrival and sanctum

- [x] Interactive 1× duration 90 s, independent of 150 s film. Per-frame coalescing with final change flush, elapsed playback clock and motion rendering. Worker canvas with fallback and reduced motion. Local headless Chrome confirmed drawing, playback, lower moving resolution and full paused resolution. Slow rendering can still skip frames.
- [x] East tower recess replaces flat dark box. scripts/bake_falls.mjs and scripts/verify_falls.mjs cover 211 simulated blocks, deterministic reverse scrub, clearance and fallback. Proxy collisions, release dates and removal are interpretive.
- [x] DJI_0004-informed booth, interpretive identification plaque, northeast stair continuation and grade in public/js/arrival.js. scripts/verify_site.mjs checks 230 existing stair samples and five new path centre samples on desktop and mobile grids. Upper path is visual, outside existing walk limits.
- [x] Original seated Jina and dais from scripts/sculpt_jina.py, no downloaded sculpture. Original mixed temple component retained separately. No claim to the exact historic likeness or to new rights over existing assets.
- [x] Scoped Hostinger publication at https://maladevi-temple.demo.architure.aurenecosphere.com/?v=v26a with 35 public file comparisons. Retain v20d land bundles. Release records in output/web-hostinger-release/v26a/ from workspace root.
- [ ] Physical Quest and phone frame pacing, full terrain registration, historical inscription transcription and exact collapse sequence remain unverified.
- N/A for this release — Blender master modification, server replacement, additional languages.

## 2026-12-13 · v27a northeast climb and playback
- [x] Compare DJI_0004 13.8 s and camera contact sheet 01 (IMG_1767–1770) to target4. Adjust the grassy shelf, exposed beds, paving and upper stone weathering. Redistribute the 9.588 m climb between existing endpoints and align both rails. Dimensions and colours are interpretations.
- [x] scripts/verify_site.mjs now tests all 38 tread elevations, terrain support, finite rail matrices and no stale low-detail rail geometry. Desktop and mobile grid tests pass. Clearance, falls, timeline continuity, actions and WebXR software checks pass.
- [x] During timeline motion reduce procedural noise octaves and shadow refreshes, skip unchanged plant matrices and poll GPU completion without blocking. Restore detailed surfaces when idle. Callback intervals do not measure displayed FPS.
- [x] Scoped release under output/web-hostinger-release/v27a, retaining v20d land files and v26a evidence register.
- [ ] Physical headset and handset timing, precise stair survey, rear cliff registration, individual carvings, complete vegetation match and uninterrupted playback are still open.
- N/A for this pass — editable Blender master, consent changes, historical film replacement.

- 2026-12-13 v27b at https://maladevi-temple.demo.architure.aurenecosphere.com/?v=v27b&view=target4&t=1 and http://127.0.0.1:8788/?v=v27b&view=target4&t=1. All 30 scoped files verified. Three rendered an extra shadow pass for the unlit hall spotlight. Cache its map when inactive and rebuild scripts/build_orbit.mjs indices after any sanctum replacement. Public Chrome AMD Radeon 840x570 target4 from t=.605 for 22s recorded 190 frames with GL draw calls on v27a, 315 on v27b. Submission counts are not screen FPS. See output/timeline-evolution/physics/draw27b.cjs and output/web-hostinger-release/v27b/. Playback is still below a sustained 30 FPS on this test host.
