# To do

## Handover (2027-01-02, end of the units improvement round)

Read this first. The sections below it are the detailed lists; section 6 is the record of this round.

**Order of work, set by the owner on 2026-12-31:** map objects, missing animations, then improvement rounds: units
(done), **buildings (next, section 2)**, map objects (section 3). A new request for models comes first.

**State (`main`, all pushed):** 79 units, 71 buildings, 21 map objects, built and painted, all clips of
`kit/CLIPS.md`. Every unit passes `python3 kit/glbcheck.py <slug>/<slug>.glb` (sweep of 2027-01-02, no FAIL).

**Units round, what was decided once:**
- Checker: `kit/symmetry.json` `{slug: {bone: n}}` accepts an n-fold symmetric turning part ending a partial turn;
  n = 0 skips a bone (tread cleats). Non-symmetric parts got clips with whole turns.
- All 20 burrowers carry the kit heap (`mound`/`clods` with `rough=1.0`, `sink_pose`; brief `kit/BRIEF_HEAP.md`).
- All hatchers but `soul_ferry_shroud` (fine as it is) have painted insides (`inside_texels`; `kit/BRIEF_HATCH.md`).
- The game keeps only atlas colour times (light + one emission strength per material): glow structure, insides and
  fills are written into the atlas per texel after `bake` (`repaint`, `inside_texels`, `refill` in the units).
- Remaining unit leftovers are small and listed per batch in section 6; none is queued.

**Next: the buildings improvement round** (section 2, last paragraph before "Every structure..."). Sources:
1. Weak models: `graveyard_pit`, `gargoyle_rookery`, `shadow_tunnel`, `caustic_nursery_dome`,
   `subterranean_network_dome`; a turn for `abomination_vault`, `cathedral_of_night`, `warp_gate_dome`.
2. Sylvan buildings painted from dark views: repaint from lifted views (`lift_dark`, Flow, one builder at a time).
3. Kit-level fixes first, in one builder before the batches: pale chitin, opaque amber, flat orange hole interiors
   (Swarm); mid-grey stone, thin gargoyles, soft paint on tall towers (Coven); `trim_paintings()` into the kit.
4. Run the checker over all buildings first and fix what fails; look at the contact sheets before writing briefs.
Then map objects (section 3; fix the three `mapkit` faults listed there first).

**How the work is orchestrated:**
- One delegated builder per batch (`delegate_task`, role implementation, async), three or four models per batch,
  at most four builders at once, one of them at most with Flow. Do not poll; each reports back.
- Briefs in `kit/`: `BRIEF.md`, `BRIEF_BUILDING.md`, `BRIEF_MAPOBJECT.md`, `BRIEF_CLIPS.md`, `BRIEF_CLIPFIX.md`,
  `BRIEF_HEAP.md`, `BRIEF_HATCH.md`. The task text names the brief, the models and what to fix. Builders do not
  commit. Tell them: full renders one model per background command (two-hour limit; about 20 minutes per clip),
  re-render every clip after an atlas change (`Idle` too), checker against a copy of the old `.glb`.
- On each report: run the checker, look at the game-view strips yourself, append leftovers to this file, commit
  unsigned (`git commit --no-gpg-sign`, only that batch's directories), push, report to the owner with a picture.
- At the end of each round, with no builder running: rewrite this handover (around 40 lines), commit, push, and
  restart the thread (`t3_thread_send`, `freshContext: true`) pointing here.
- Nothing in `/home/cl/projects/space-scuffle` is changed; never read, print or commit its `.env` files or root `tmp`.

**Owner decisions of 2027-01-01 and 02:**
- Flow may be used for anything useful, video too: only through `kit/flow.sh` (`sheets`, `paint`, `video`; video
  jobs in `<slug>/flow/jobs_video.json` = `{name: {"start": png, "prompt": str}}`, 9 credits for 3 s), one job at a
  time, three attempts per picture, never enter or ask for credentials, stop and tell the owner when signed out or
  out of credits. Trial U15: a video is a reference to look at for a clip nobody can picture; copy poses and phase
  proportions, not numbers (`~/scratch/tmp/flowvideo_trial/compare.png`). `kit/flow_video.py` was moved into the
  kit after the trial and not run from there yet.
- Paid model (`omni_api.py`) only for a feature the Flow page lacks altogether. **Budget 50 $ in all; spent so
  far: 0 $** (keep this figure current; tell the owner each use and its cost). Builders use it only if the task says so.
- A unit or building that needs unreasonable effort may be replaced by a different kind. No third rework pass
  (my threshold): list the candidate with a proposed replacement for the owner, since a swap needs artwork and a
  catalog change in the game repository. Candidates: `twin_soul_avatar` (light body, two faces), `crypt_stalker`
  (pauldrons are boxy trays, hood is a cap; not reworked again this round).

**Open decisions (the owner has not answered; do not wait for them):**
- Mantis glow colour; an upright rebuild of `ghoul_thrall`; `watchtower` turned 45°; whether `fx_plume` is wanted.
- Orientation of `cathedral_of_night`, `abomination_vault`, `warp_gate_dome` (default: turn them in this round).
- `Cast` clips for Blink, Shadow Stride, Lunge, Explode; worker load pictures (`-minerals`, `-gas`).
- Before the repository can be public: remove the Flow project URL and the rejected pictures.
- The game's `tools/unit_models/reduce.py` reads only `Walk` and `Attack`; it must change before the game can use
  the new clips. That is work in the game repository, not started.

## 1. Units: improvement round (done 2027-01-02; see section 6)

All 79 units are built and painted. The round goes over them again, always fixing the unit that is furthest from
its artwork, judged from the game camera in `<slug>/overview.jpg`.

- Reworked so far: `grave_burrower`, `sky_leviathan`, `dread_gargoyle`, `psi_grey` (two passes), `mothership_carrier`,
  `cloak_gunship`, `sky_bastion`, `star_dreadnought`, `astral_vagrant` (two passes), `cerebral_elder` (two passes),
  `thorn_viper`, `phase_prism_saucer`, `vampire_bat_fiend`, `ghoul_thrall`, `stag_behemoth`, `burial_shroud`,
  `napalm_wheeler`, `colossus_mech`, `pulse_bot`, `jet_jumper`, `specter_android`, `spectral_lasher`, `blighted_bloater`, `prismatic_saucer`,
  `mortar_stag`, `sonic_bat`, `vector_interceptor`, `dread_nosferatu`,
  `crypt_stalker` (two passes), `railgun_crawler`, `shadow_visitor`,
  `twin_soul_avatar` (two passes), `repair_shuttle`.
- In work: none.
- Next candidates: none clearly bad. The contact sheets of 2026-12-28 show every unit close to its artwork; what
  remains is in the leftovers below. Checked and fine without a rework: `flying_saucer`, `abomination_behemoth`,
  `necro_mortar`, `blood_spitter`, `rhino_beetle`, the two shrouds named above.
  The two shrouds `dread_nosferatu_shroud` and `blighted_bloater_shroud` were checked on 2026-12-28 and are fine
  apart from their `Hatch`. Look at the artwork itself before writing a brief: the small side-by-side sheets
  misled twice (`pulse_bot`, `burial_shroud`).
- Known leftovers:
  - `ghoul_thrall`: flat pale patches on thighs and shins in `Walk` (faces no paint view sees).
  - `colossus_mech`, `pulse_bot`: backs unpainted.
  - `prismatic_saucer`: the underside is unpainted. After any new `bake`, run the unit's `gemtex` step, which writes
    the centre gem's facet colours into its atlas slot.
  - `crypt_stalker` (two passes done): the pauldrons read as shallow boxy trays, and the hood is a cap behind a bare
    skull, not a cowl.
  - `twin_soul_avatar` (two passes done): the energy body now has veins and a chest core but reads as soft pale
    putty, not as light; the faces are mannequin-like. Real translucency or a fresnel glow would need a kit
    material, not another modelling pass.
  - Most `Hatch` clips reveal plain inner parts.

## 2. Buildings (all 71 built, 2026-12-31; brief: `kit/BRIEF_BUILDING.md`)

Done: `capacitor_dome`, `assembly_bay_dome`, `mechanics_lab_dome`, `foundry_core_dome`, `plasma_siphon_dome` (leftover: flat pink tubes, blocky tube hoods), `fortress_bunker_dome` (garrison bunker without own weapon: four slit barrels with `fx_muzzle`, `fx_muzzle_1..3` are the builder's addition), `radar_beacon_dome`, `flak_array_dome`, `machining_plant_dome`, `covert_ops_nexus_dome` (leftover: too flat against the artwork), `aerospace_hangar_dome`, `weapons_arsenal_dome`, `fusion_reactor_dome`, `tech_module_pod` (leftover: too tall and barrel-like; the artwork is a lower box), `orbital_relay_dome`, `planetary_bulwark_dome`, `duplicator_module_pod` (leftover: too tall and octagonal; the artwork is a lower square box with small chamfers), `psi_pylon_dome` (scaled 0.56 to fit 2x2; 3.26 m tall), `citadel_nexus_dome` (leftover: stone too white and low in contrast, dark violet bands missing, flank arches flat triangles; only 3,906 vertices; Idle videos predate a Construct-only fix), `warp_gate_dome` (leftover: portal faces +X and is strongly foreshortened from the game camera; stills and sheet predate a last portal tone edit), `rift_siphon_dome` (leftover: arcs and spire much slimmer than the artwork, near arc hides the rift from the game camera, rift lacks a bright core; top overlap 0.82), `tesla_sentinel_dome` (leftover: base ribs and buttresses simpler than the artwork, six slim claws instead of four heavy ones, crystal a little small), `crystalline_forge_dome` (leftover: crystals pinker and more uniform than the artwork, porch smaller and plainer, side paint mirrored so the +Y flank's painted cracks miss its clusters), `phase_gate_dome` (turned 18 degrees about the vertical so the portal shows from the game camera; leftover: front paint view missing so the hoop's front face is soft, hoop small against the stand, legs slimmer than the artwork), `harmonic_recharge_dome` (leftover: pool lacks the white-hot centre, buttress ribs simpler than the artwork, faint paint ghosts on the bare drum early in Construct; wall views overlap 0.86), `cybernetics_conduit_dome` (turned so the artwork's viewing side faces the game camera; leftover: paler and pinker than the artwork with too little dark violet, lower body more regular, crystal plain, lowest point at z -0.01), `templar_conclave_dome` (leftover: ribs rounder and more even than the artwork's broad irregular blades and fin buttresses, near spire covers the door from the game camera, inlays a brighter lilac; top overlap 0.837), `stellar_portal_dome` (turned 35 degrees; leftover: horns stockier with plain squared tips, gate house a plain white block behind the crystal, emitter claws thin, ring plates lack panel lines), `robotic_foundry_dome` (leftover: squeezed into the square footprint so the front is narrower than the artwork's, robot arms slim and upright, a little pale; back overlap 0.839; lowest point z -0.01), `void_sanctuary_dome` (leftover: steel lighter and more lilac than the artwork's dark grey, low arches moved to the rear bays so the front is open, dome rounder; overlaps 0.79 to 0.90 from the open lattice, fit pictures checked), `robotic_assembly_bay_dome` (turned 20 degrees; leftover: paler and more lilac than the artwork's mid-grey silver with few dark recesses, back fin a smooth hook, arm reach shorter, lowest point z -0.01), `psionic_archives_dome` (5.3 m tall; leftover: top reads as claws not the artwork's split spike, cap dome-like, buttresses round in section, plinth plain unpainted silver, paint soft because the tall building fills little of the paint frame), `celestial_beacon_dome` (turned 25 degrees; leftover: fins more alike than the artwork's layered irregular ones, disc a fuller violet with a small star, cradle simplified without the front spike, silver a little light). The Cosmic Enclave is complete. Sylvan Swarm done: `spore_vent_dome` (leftover: chitin plates paler and bluer and rounded like cushions instead of sharp shields, roots thinner without the heavy curled ends, big sacs flat bright balls, plate bodies show as black lenses for a few Construct frames), `ancient_tree_dome` (turned 40 degrees; has `loft` and `dome` helpers worth reusing; leftover: plate row runs straight at the camera instead of diagonally, roots short and blunt, rim amber reads as opaque orange blobs, sacs too saturated and smooth, body shows as a bare green tube early in Construct), `metamorphic_chamber_dome` (leftover: cage reads as a grid of meridians and belts instead of pentagonal arches, chitin shield a plain blue kite and too blue, slime thin, faint strut ghosts on the bare body in Construct), `spawning_hollow_dome` (turned 30 degrees; leftover: chitin plates came out pale grey-silver instead of dark maroon-green, front lip plates too long and upright with a green backing strip instead of thin seams, roots smooth like sausages, too many tooth-like claws, pool swirl coarse and orange, an invented shield decal on the back-left wall). Chitin turning pale in the paint is a recurring Sylvan fault: a candidate for a kit-level fix. Also done: `thorn_lasher_dome` (has `fx_muzzle` at the spine tip and a `ptube` helper for tubes on curved surfaces; leftover: scales paler and bluer and jumbled, tentacle arch lower and flatter than the artwork's tall open loop, spine thick and less hooked, face small and half hidden, bare dark hollow on the mound top). Also done: `canopy_grove_dome` (5.29 m tall; reuses the Ancient Tree's frame, helpers and cave mouth; leftover: amber ring reads as opaque orange blobs instead of translucent honeycomb, with a brown ledge on top and peg-like drips under it; canopy rounder and narrower than the artwork's flat wide crown and hides the upper trunk; cave mouth a round hood instead of a gnarled root arch; grey flat cap on the trunk top during Construct). Also done: `primal_world_tree_dome` (4.99 m tall; same frame and turn as the Ancient Tree; painted from four views, the `left` view failed three Flow attempts so a strip of the far flank keeps vertex colours; leftover: canopy narrower than the artwork's because it stays inside the footprint, amber combs read as opaque orange lumps, leaves are broad pads, plates paler than the artwork, honeycomb-holed root and vines missing, slime puddle detached in front of the mouth, bare trunk cone early in Construct). Opaque orange amber is a recurring Sylvan fault like the pale chitin. Also done: `spore_spire_dome` (turned 30 degrees; `fx_muzzle` at the crown pointing up; chitin kept its colour here; leftover: cap egg-shaped and narrower than the artwork's broad rimmed cap, cap and stalk a lighter yellower olive where the artwork's stalk is brown, big scale stack small and rounded, rim band loose slabs instead of a tight belt, roots thick and straight, darker patches on the bare cap in Construct). Also done: `carapace_mound_dome` (only 6,509 vertices; plates stayed dark brown; leftover: burrow interior is a flat orange panel without depth, plates too regular and alike so it looks like an igloo, dome low and smooth, sacs flat bright balls on a large dark patch, two tusks instead of three or four, bare dark core in the first quarter of Construct). Also done: `caustic_nursery_dome` (turned 30 degrees; its `unit.py` darkens chitin texels in the atlas after each bake by 0.66; one of the weaker Sylvan models, improvement-round candidate; leftover: chitin ribs read as chains of charcoal blocks instead of dark teal leaf-shaped scales, root web a regular grid without the big A of roots, eggs paler and too alike, cave small and hidden behind a rib, wings thick amber paddles, puddles plain bright discs, faint root lines on the bare heap in Construct). Also done: `spine_den_dome` (turned 30 degrees; chitin darkened in the atlas by 0.68 and kept its teal; leftover: cave inside a flat orange with a sawtooth at the floor instead of honeycomb cells, plates in concentric rows and alike instead of bands along a ridge, heads small, too many evenly sized spines, front-left sacs plain). Flat orange hole interiors are a third recurring Sylvan fault. Also done: `burrow_spire_dome` (turned -33 degrees; chitin darkened in the atlas by 0.62; the left paint picture is drawn a little narrower than the model, overlap 0.869, so its edges are slightly stretched; leftover: burrow is a flat saturated orange without the yellow core, hood smooth and round instead of angular and lobed, arch plates dull bands, spiral shallow, top slabs slate without violet, slime only painted, bare ribbed brown dome early in Construct). Also done: `chitin_spire_dome` (turned 30 degrees; 8,753 vertices; chitin tinted in the bake with `CHITIN_TINT`; back paint picture has invented roots outside the silhouette, overlap 0.858; leftover: slabs flat, blocky and crowded where the artwork has fewer large domed jagged plates, roots cut short at the footprint edge with flat ends, hood a plain roof instead of a peaked arch, sacs an even green, horn thick, no slime, roots appear as separate chunks at the start of Construct). Also done: `infestation_nursery_dome` (leftover: flat shoulders with the crater standing on them like a collar instead of one rounded dome with a sunken crater, plates pale grey-violet, small and fan-faceted instead of big dark teal and maroon slabs with rust edges, crater glow an even ring of ribs, sacs plain bright balls, claws thin and evenly spaced). Also done: `behemoth_den_dome` (turned 30 degrees; tunnel has real depth and a gradient; leftover: tusks flat, low and tube-like instead of two steep crossing arches, inner pair hidden, tunnel's yellow core hidden behind the tusk crossing, chitin limbs small dark lumps, fungus column and root tangle sparse, pale specks on the bare bud early in Construct). Also done: `subterranean_network_dome` (turned 30 degrees; one of the weaker Sylvan models, improvement-round candidate; leftover: the tunnels have ribs but still read as saturated orange panels with square corners instead of round yellow-cored mouths, right front arch small and half under the hood band, big sacs plain glossy balls with a dark spot on one, scales chunky blocks in slate, horns short and straight instead of tall crescents, little moss, slime webs and root lattice missing). Also done: `apex_spire_dome` (from the Chitin Spire's trunk and parts; 2.28 m tall; leftover: roots tangle and loop at the perimeter instead of a clean radiating fan, horn arms slim and tightly curled, plate band reads as a ring instead of a diagonal spiral, front tail plates large and pale, violet weak, an orange glow painted on the bare stump shows early in Construct). Also done: `tunnel_maw_dome` (2.52 m tall; maw tilted 25 degrees to the game camera with a real shaft; leftover: chitin slabs read as charcoal boulders after darkening to 0.55 instead of iridescent beetle shells, trunk ridges run straight where the artwork spirals, fangs pale and evenly spaced, amber crack an orange ribbon, bottom-front sac cluster small, lip slime thin, leaf rosette, vines and grass missing, painted moss lines on the bare bud early in Construct). Note (2026-12-30, the owner noticed it): all Sylvan Swarm buildings were painted from very dark reference views (median brightness 0.05 to 0.15, against 0.35 for the first two factions), because the briefs asked for dark vertex colours; Flow could barely read their shapes, which probably contributes to the pale chitin and the invented parts. The kit now lifts dark reference views (`lift_dark` in `unitkit.py`, commit `c55e4f8`). In the improvement round, repaint the weak Sylvan buildings from lifted views. `moss_seedpod_dome` is done (the Sylvan Swarm is complete; leftover: separate vines where the artwork has a vein net, flat amber tongues).

Nocturne Coven done (complete on 2026-12-31): `crypt_citadel`, `blood_well`, `alchemical_ossuary`, `vampire_keep`, `graveyard_pit` (weak; improvement-round candidate), `bone_turret`, `cathedral_of_night` (leftover: front on +X is foreshortened from the game camera, narrow and tall; front overlap 0.882), `gargoyle_perch` (`fx_muzzle` at the front gargoyle's mouth; Idle videos predate the last rebake), `flesh_forge` (leftover: ribs lie flat on the roof, furnace orange), `gargoyle_rookery` (leftover: slimmer than drawn, gargoyles flat and thin; improvement-round candidate), `plague_vat` (one of the best; leftover: squatter than drawn), `belfry_spire` (has `trim_paintings()`, which cuts the Flow pictures to the render outline before each bake; leftover: soft paint, muddled porch), `necromancy_sanctum` (leftover: squatter, arcade closed, altar hidden), `catacomb_shaft` (leftover: doorway a flat red, door hidden; the cap overshoots the footprint by 9 mm for a few `Construct` frames), `shadow_tunnel` (turned 27 degrees; weak, improvement-round candidate; leftover: stone and paving mid-grey instead of near-black, gate squatter and deeper than drawn, vortex blobby with two wisps reading as a red S, ground glow a hard-edged ellipse, reddish joint lines early in `Construct`, crossed bones missing), `blood_belfry` (turned -15 degrees and scaled 0.8165 like the Belfry Spire, so about 18% smaller than its footprint; leftover: squatter than drawn, bell small and dark, glow too orange, stairs, porch statues and bats missing), `abomination_vault` (leftover: gate faces +X without a turn, so it is foreshortened and the near tusk is half hidden; a turn would fix it; stone mid-grey, flank gargoyles are reliefs, rib clusters and gate light spill missing), `grave_cairn` (leftover: heap flatter and squarer than drawn with the foundation corners showing, gap glow solid red blobs, skulls geometric; back overlap 0.897), `shadow_maw` (turned -27 degrees; one of the best; paving darkened by 0.68 after the bake; leftover: flat violet veil in the opening's lower corners and crown, pier feet simple, bats small).

All 71 buildings are built (2026-12-31). Each overview was compared with its artwork; the clip videos were not played through and no `.glb` was opened in a viewer or in the game. For the buildings since `catacomb_shaft` the bounds through both clips were asked for; `blood_belfry`, `abomination_vault` and `grave_cairn` report them for the rest pose only.

Improvement round, when the owner asks for it. Candidates: `graveyard_pit`, `gargoyle_rookery`, `shadow_tunnel`, `caustic_nursery_dome`, `subterranean_network_dome`, the other Sylvan buildings painted from dark views, and a turn for `abomination_vault`, `cathedral_of_night` and `warp_gate_dome`. Recurring faults worth a kit-level fix: pale chitin, opaque amber and flat orange hole interiors (Swarm); stone that the top view paints mid-grey where the artwork is near-black, red halos on stone (now greyed per building after the bake), thin dark gargoyles, soft paint on tall narrow towers (Coven). Kit candidates: the lone-polygon flip of `recalc_face_normals` in `unitkit.py`, `trim_paintings()` from `belfry_spire`, and the post-bake greying of red texels.

Every structure of the game needs a 3D model. The list is `assets/catalog/structures.ron` in the game repository
(52 entries on 2026-12-28, plus the fourth faction's 19 from `faction_derivations.ron`: 71 in all). The
footprint is in map cells; one cell is one metre in the file.

Artwork: `~/scratch/media-pipeline/raw/keyframes_g3/<slug>_idle.png`, `_construct.png` and `_damaged.png` exist for all
52 catalog structures. Trial settings, to be confirmed by the main agent: delivery `buildings/<slug>/<slug>.glb`, the
plinth fits the footprint exactly (one cell is one metre), centred on the origin; clips `Idle` (loop) and `Construct`
(ends in the idle pose); no damaged state yet.

How a building is made (`kit/buildingkit.py`; from the repository root, `B=buildings/<slug>`, and `unit.py` starts with
`from buildingkit import *`): `kit/unit.sh $B nopaint stills quick`; `clip=Idle fast`, `clip=Construct fast`;
`refviews`; `kit/flow.sh $B paint` (views side, top, front, back; the side is mirrored); `bake stills`; `clip=Idle`,
`clip=Construct`; `glb`; `python3 kit/overview.py $B`.

Open points from the trial: parts wait below the ground or inside other parts during `Construct`, so the game must
draw opaque ground under a building; surfaces seen only during `Construct` are unpainted; lights switch on by
geometry (a glowing shell growing out of a dark core), because the kit's glow materials are constant.

### Automaton Directorate (17)

| Slug | Name | Footprint |
|---|---|---|
| `foundry_core_dome` | Foundry Core Dome | 5x5 |
| `orbital_relay_dome` | Orbital Relay Dome | 5x5 |
| `planetary_bulwark_dome` | Planetary Bulwark Dome | 5x5 |
| `capacitor_dome` | Capacitor Dome | 2x2 |
| `plasma_siphon_dome` | Plasma Siphon Dome | 3x3 |
| `assembly_bay_dome` | Assembly Bay Dome | 3x3 |
| `mechanics_lab_dome` | Mechanics Lab Dome | 3x3 |
| `fortress_bunker_dome` | Fortress Bunker Dome | 3x3 |
| `radar_beacon_dome` | Radar Beacon Dome | 1x1 |
| `flak_array_dome` | Flak Array Dome | 2x2 |
| `machining_plant_dome` | Machining Plant Dome | 3x3 |
| `covert_ops_nexus_dome` | Covert Ops Nexus Dome | 3x3 |
| `aerospace_hangar_dome` | Aerospace Hangar Dome | 3x3 |
| `weapons_arsenal_dome` | Weapons Arsenal Dome | 3x3 |
| `fusion_reactor_dome` | Fusion Reactor Dome | 3x3 |
| `tech_module_pod` | Tech Module Pod | 2x2 |
| `duplicator_module_pod` | Duplicator Module Pod | 2x2 |

### Cosmic Enclave (16)

| Slug | Name | Footprint |
|---|---|---|
| `citadel_nexus_dome` | Citadel Nexus Dome | 5x5 |
| `psi_pylon_dome` | Psi Pylon Dome | 2x2 |
| `rift_siphon_dome` | Rift Siphon Dome | 3x3 |
| `warp_gate_dome` | Gate Dome | 3x3 |
| `phase_gate_dome` | Phase Gate Dome | 3x3 |
| `crystalline_forge_dome` | Crystalline Forge Dome | 3x3 |
| `tesla_sentinel_dome` | Tesla Sentinel Dome | 2x2 |
| `harmonic_recharge_dome` | Harmonic Recharge Dome | 2x2 |
| `cybernetics_conduit_dome` | Cybernetics Conduit Dome | 3x3 |
| `templar_conclave_dome` | Templar Conclave Dome | 3x3 |
| `stellar_portal_dome` | Stellar Portal Dome | 3x3 |
| `robotic_foundry_dome` | Robotic Foundry Dome | 3x3 |
| `psionic_archives_dome` | Psionic Archives Dome | 3x3 |
| `void_sanctuary_dome` | Void Sanctuary Dome | 2x2 |
| `robotic_assembly_bay_dome` | Robotic Assembly Bay Dome | 3x3 |
| `celestial_beacon_dome` | Celestial Beacon Dome | 3x3 |

### Sylvan Swarm (19)

| Slug | Name | Footprint |
|---|---|---|
| `ancient_tree_dome` | Ancient Tree Dome | 5x5 |
| `canopy_grove_dome` | Canopy Grove Dome | 5x5 |
| `primal_world_tree_dome` | Primal World Tree Dome | 5x5 |
| `spore_vent_dome` | Spore Vent Dome | 3x3 |
| `spawning_hollow_dome` | Spawning Hollow Dome | 3x3 |
| `metamorphic_chamber_dome` | Metamorphic Chamber Dome | 3x3 |
| `thorn_lasher_dome` | Thorn Lasher Dome | 2x2 |
| `spore_spire_dome` | Spore Spire Dome | 2x2 |
| `carapace_mound_dome` | Carapace Mound Dome | 3x3 |
| `caustic_nursery_dome` | Caustic Nursery Dome | 3x3 |
| `spine_den_dome` | Spine Den Dome | 3x3 |
| `burrow_spire_dome` | Burrow Spire Dome | 3x3 |
| `chitin_spire_dome` | Chitin Spire Dome | 2x2 |
| `apex_spire_dome` | Apex Spire Dome | 2x2 |
| `infestation_nursery_dome` | Infestation Nursery Dome | 3x3 |
| `subterranean_network_dome` | Subterranean Network Dome | 3x3 |
| `behemoth_den_dome` | Behemoth Den Dome | 3x3 |
| `moss_seedpod_dome` | Moss Seedpod | 1x1 |
| `tunnel_maw_dome` | Tunnel Maw Dome | 3x3 |

### Nocturne Coven (19)

Not in `structures.ron`: its buildings are the Swarm's 19, renamed and described in the `structures:` list of
`faction_derivations.ron`; each has the footprint of the Swarm building it derives from.

| Slug | Name | Footprint |
|---|---|---|
| `crypt_citadel` | Crypt Citadel | 5x5 |
| `vampire_keep` | Vampire Keep | 5x5 |
| `cathedral_of_night` | Cathedral of Night | 5x5 |
| `blood_well` | Blood Well | 3x3 |
| `graveyard_pit` | Graveyard Pit | 3x3 |
| `alchemical_ossuary` | Alchemical Ossuary | 3x3 |
| `bone_turret` | Bone Spine Turret | 2x2 |
| `gargoyle_perch` | Gargoyle Perch | 2x2 |
| `flesh_forge` | Flesh Forge | 3x3 |
| `plague_vat` | Plague Vat | 3x3 |
| `gargoyle_rookery` | Gargoyle Rookery | 3x3 |
| `catacomb_shaft` | Catacomb Shaft | 3x3 |
| `belfry_spire` | Belfry Spire | 2x2 |
| `blood_belfry` | Blood Belfry | 2x2 |
| `necromancy_sanctum` | Necromancy Sanctum | 3x3 |
| `shadow_tunnel` | Shadow Tunnel | 3x3 |
| `abomination_vault` | Abomination Vault | 3x3 |
| `grave_cairn` | Grave Cairn | 1x1 |
| `shadow_maw` | Shadow Maw | 3x3 |

## 3. Map objects (all 21 built, 2026-12-31; brief: `kit/BRIEF_MAPOBJECT.md`)

The request list is `docs/media/map-objects-3d.md` in the game repository (a copy with the sprites is in
`~/scratch/blender-ref/map_objects/`). Delivery: `map_objects/<slug>/<slug>.glb`; variants `<slug>_a.glb`, `<slug>_b.glb`.
Made with `kit/mapkit.py`: flat faces, an atlas the kit paints itself, no Flow; `kit/mapobject.sh <slug> [variant]`.
Each overview was compared with its sprite; no file was looked at in the game, which cannot show still models yet.

**Owner decision of 2026-12-31:** the gas of `gas_geyser` is an effect the game draws, not part of the model. The
file has an empty node `fx_plume` at the crater floor instead of the list's `plume` node.

| Slug | Files | Leftovers for the improvement round |
|---|---|---|
| `mineral_field` | `_a` to `_d` | `_a`'s back row stands upright; rocks are separate blocks, not a closed base; `_d`'s crystals slim |
| `gas_geyser` | plus `gas_geyser_empty` | ring slightly dome-like, outline an even polygon, some cracks run around the ring |
| `watchtower` | node `crystal`, material `owner` | crystal looks short from 58 degrees, collar and claws merge, plinth flags straight-edged, half the budget unused; turned 45 degrees |
| `fungal_tree` | | blisters hard lilac hexagons, roots straight and angular |
| `crystal_pillar` | | crystals fat and blunt, foot a heap of dark chunks instead of tan slabs |
| `spire_tree` | | pods faceted blobs, leaves straight, roots spiky |
| `ruined_column` | | cables fan out like spider legs, stone flat facets, squat |
| `antenna_mast` | | dish a flat fan with a stepped bite, lattice muddled, cables few and stiff |
| `ruin_wall` | | frame square, window narrow from the game camera, rubble added |
| `rock_small` | `_a` to `_c` | six-sided prisms side by side, not rounded stacked slabs |
| `boulder_large` | `_a`, `_b` | angular, no cracks; `_a` pale in the mid tones |
| `boulder_cluster` | `_a`, `_b` | boulders overlap little |
| `pipe_segment` | | slimmer and longer than drawn, few long teeth |
| `crate_wreck` | | weak: lid nearly shut; a lower box with an upright lid would read better |
| `debris_plates` | | plates clean rectangles, mid tones light |
| `glow_flowers` | `_a`, `_b` | petals pointed and angular, little leaf |
| `shrub_dry` | | few thick branches, no fine twigs |
| `shrub_teal` | | few large leaves, not a round dense bush |
| `grass_tuft_a` | | sparse straight blades |
| `grass_tuft_b` | | weakest: angular hooks on a bare painted mound |
| `crystal_shards` | | stones large and separate |

Kit faults to fix before the round: a concave polygon passed to `m.face` can give a flipped triangle that `MAP CHECK`
misses (the picture shows it in magenta); the back-face counter takes magenta-coloured faces (`glow_flowers`) for
back faces; `run` exports one node, so `watchtower` and `gas_geyser` carry their own `to_objects`.

## 4. Effects

The specification is `docs/media/effects-3d.md` in the game repository (on `origin/main` since 2026-12-28; its rules
for the modelling agent are marked "proposed"). In short:

- The glow, trails and bolts painted in Blender (`UNIT['fx']`) are only in the videos; they are not delivered and need
  no change.
- **Marks on a unit** are bones without mesh: `fx_muzzle` (or `fx_muzzle.L`, `fx_muzzle.R`, ...) with its head at the
  weapon's tip, pointing where the shot leaves, parented to the part that carries it. Later `fx_trail_a` / `fx_trail_b`
  on blades and claws. Then deliver the `.glb` again; no new pictures.
- **Solid pieces** go to `effects/<slug>/<slug>.glb`: plain colours, no atlas, no skeleton, no clips, `+X` ahead.

Order (the list's section 5):

1. **Trial (delivered, waits for the owner's look in the game):** `fx_muzzle` bones on `pulse_bot`, `warp_strider`,
   `shock_golem`; the `grenade` (0.2 long, 76 triangles). Nothing below is made before that look. Known: the glTF
   exporter writes a constant channel for each `fx_` bone into every clip.
2. `wreck_metal`, `wreck_hull`, `wreck_chitin`, `wreck_bone`, variants `_a` to `_c` (longest side 1 m, about 60
   triangles).
3. `rocket` (0.45 long, 150 triangles).
4. `ground_spine`, three variants (1 high, 100 triangles).
5. `needle` (0.35 long, 40 triangles).
6. `fx_muzzle` bones on the remaining units whose weapon has a `travel` effect (33 in all) and on units that cast.

Every unit reworked from now on gets its `fx_muzzle` bones in the same pass.

## 5. Missing animations (stage 2, done 2027-01-01)

The list is `kit/CLIPS.md` (187 new clips: `Idle`, `Cast`, mode clips), the builders' brief `kit/BRIEF_CLIPS.md`,
the checker `kit/glbcheck.py`. Batch 0 (`burrow_scorpion`) is done; batches 1 to 12 follow the table in `CLIPS.md`.

Leftovers of the trial, for the improvement round:
- The mound is flatter and smoother than the artwork's rough heap.
- `BurrowedLeave`: the earth spreads flat and pops out. `BurrowedAttack`: without the effect it is a twitching mound.
- The game's `tools/unit_models/reduce.py` keeps only what `Walk` and `Attack` show; it must change before it can
  use mode clips or mode geometry.
- Undecided: no `Cast` for Blink, Shadow Stride, Lunge and Explode; worker load pictures (`-minerals`, `-gas`) are
  not in the list.
- Old `Attack` clips that end slightly off the rest pose (a lagged limb; `glbcheck.py` FAIL, left unchanged):
  `stag_behemoth` (tail3 0.003), `razor_mantis` (right foreleg 0.008), `crypt_stalker` (hand.R 0.021),
  `volatile_tick` (ant2 0.002). Fix in the units round.
- Burrowed leftovers: `razor_mantis` abdomen tip shows behind the heap; `crypt_stalker` a whole forearm lies on the
  heap (artwork: hands only) and its heap exceeds the old bounds; heaps look tiled up close.
- Batch 1 leftovers: heaps read as boulders on the small units (`bone_juggernaut`, `necro_acolyte`); `BurrowedWalk`
  shows little motion in the strips; `rhino_beetle` rear third exposed; `mycelium_shaman` Cast tendril thin;
  `necro_acolyte` a clump covers the hood's opening and its videos predate a bone rename (names only).
- Batch 4 leftovers: `thorn_viper` sinks straight down (artwork: coiled) and its hood rim touches the ground behind
  the heap; `blood_spitter` head largely buried, a shoulder plate shows through; `hive_matron` abdomen sticks out
  beside the heap while sinking, Cast lift modest, old `Attack` ends off rest (talon.R 0.032); `Idle` of
  `thorn_viper` and `blood_spitter` is very subtle.
- Batch 7 leftovers: `glbcheck.py` fails old `Walk`/`Attack` of `stealth_eye_orb`, `grav_harvester`, `flying_saucer`
  because symmetric parts end a partial turn round (looks the same; teach the checker symmetry or accept).
  `grav_harvester` Cast is close to its Attack; `welder_drone` clamp does not grip; orb idles are subtle.
- Batch 8 leftovers: `prism_weaver` shield bubble faceted and blooms white; `star_dreadnought` beam cut by the frame,
  old `Walk` turns the radar half a turn per loop (checker FAIL); Blinding Cloud of `tongue_chameleon` and
  `spectral_lasher` reads as flat discs; `cerebral_elder` Idle subtle.
- Batch 5 leftovers: `grave_burrower` sinks only 0.24, most of it stays above the earth; `nectar_worker` heap flat,
  Cast glow barely visible, old `Attack` ends off rest (ant3 0.004); `ghoul_thrall` heap wider than old bounds;
  `grave_cairn` shows two skulls more than the artwork; building heaps reach 0.18 beyond the footprint.
  Buildings: `Enter`/`Leave` start and end in Idle's first pose, which is not the bind pose.
- Batch 6 leftovers: `railgun_crawler` struts plainer than the artwork's legs, mantlet does not tilt with the rails;
  `colossus_mech` missile tubes stay visible around the high-impact barrels, Idle subtle; `vector_interceptor`
  legs short and half hidden, torpedo pods stay on the wings; `sky_bastion` cannon on the centre line (artwork: off
  to one side), bore shows as a white dot while growing. Checker FAILs on old clips: crawler `Walk` (tread pitch),
  bastion `Walk`/`Attack` (rotor steps).
- Batch 11 (Idle): `saucer_interceptor` disc tilts up to 7°, the strongest hover idle; `shadow_visitor` cape swings more back than forward; `sky_leviathan` wings go further above rest than below; `sonic_bat` strip samples one frame per wing beat, so its strip looks frozen (the clip beats). Old clips failing the checker unchanged: `repair_shuttle` Attack/Walk (fans), `saucer_interceptor` Walk (pod), `soul_ferry` Attack/Walk (fire layers).
- Batch 10 (Idle): `jet_jumper` raised pistol arm sticks out sideways and reads as aiming; `psi_grey` blade is held forward for about half the loop and reads as a jab; `napalm_wheeler` nearly static in stills; `mothership_carrier` bay doors barely visible; `prismatic_saucer` rings turn four times faster than in Walk. Old clips failing the checker unchanged: `mothership_carrier` Walk (crown), `phase_prism_saucer` Walk (halo, shards, fan), `prismatic_saucer` Walk/Attack (ring, cage, crystal), `psi_grey` Attack (fingers.R, uarm.R).
- Batch 12 (Idle): `specter_android` subtle next to the long rifle; `spore_matriarch` feeler/claw flick too small; `twin_soul_avatar` Idle resembles its hover Walk; `vampire_bat_fiend` wing sweep large (34°); `void_goliath` dome swell barely visible. Old clip failing the checker unchanged: `twin_soul_avatar` Attack (six shard bones, 0.010 to 0.083).

## 6. Units improvement round (started 2027-01-01; brief for clip fixes: `kit/BRIEF_CLIPFIX.md`)

- U3, done: `jet_jumper` Idle (pistols at the hips), `psi_grey` Idle (blades low) and Attack (ends in rest),
  `astral_vagrant` Attack (halo float faded in and out), `specter_android` Idle (rifle sweep), `shadow_visitor` Idle
  (cape even around rest). Leftovers: `psi_grey` Idle is quiet, the head turn carries it; `specter_android` sweep
  reads better toward the camera side; `shadow_visitor` cape may touch the back of the legs on the forward swing.
- U5, done: `welder_drone` Cast (clamp grips and pulls), `prism_weaver` Cast (smooth violet bubble), `tongue_chameleon`
  and `spectral_lasher` Cast (cloud of puffs with volume), `cerebral_elder` Idle (rise, robe flare, head turn).
  Leftovers: the clouds exist only in the last 13 frames and the lasher's touches the frame edge; the top puff reads
  as a ball; a pale flash on the weaver's hoop at the release; the elder's second half of the loop is calmer. The
  bubble and puffs are extra effect objects made by wrapping `unitkit.build_fx` in each `unit.py`: a kit candidate.
- U1, done: turning parts. In `kit/symmetry.json` (measured on mesh and paint): `flying_saucer` ring, `saucer_interceptor`
  pod, `stealth_eye_orb` iris, `phase_prism_saucer` fans, `prismatic_saucer` cage, crystal, ring. Clips changed to
  whole turns: `repair_shuttle` fans, `soul_ferry`, `soul_lantern`, `soul_ferry_shroud` flames, `stealth_eye_orb`
  gear (works back and forth), `phase_prism_saucer` halo and shards. Leftovers: fans and flames turn faster in
  Walk (15° a frame) and the shard orbit is four times faster: look at them in motion; the orb's gear is barely
  readable at game size; `soul_ferry`/`soul_lantern` export warns "more than 4 joint vertex influences".
- U6, done: Idle of `napalm_wheeler` (emitter scans), `spore_matriarch` (two flicks of claws and feelers), `void_goliath`
  (dome swells to an egg), `vampire_bat_fiend` (wings breathe instead of beating), `sky_leviathan` (beat even around
  rest). Leftovers: the wheeler has no pilot-flame bone and its shake is a pixel; the matriarch's gesture stays a
  few pixels; the goliath's ribs stand slightly outside the collar at full swell; the fiend hovers on nearly
  still wings; the leviathan's outer joints run slower in the first beat than in the second.
- U4, done: machine modes. `railgun_crawler` siege legs (rams, knee, shin, pad) and a mantlet sleeve that pitches
  with the rails; `colossus_mech` shutters close the missile pods behind the high-impact barrels, Idle stronger;
  `vector_interceptor` longer legs, stands above flight height, missiles drawn in; `sky_bastion` cannon under the
  right shoulder, bore dim. The crawler's tread advances exactly one cleat pitch per loop, which the checker cannot
  compare: its tread bones are listed with n = 0 in `kit/symmetry.json` (skipped). Leftovers: the crawler's sleeve
  is a plain box; the mech's shutter appears only in the last frames of the barrel's travel; the interceptor's
  empty launch tubes and pylons remain (painted wing mesh); the bastion's cannon appears near full size within a
  few frames.
- U2, done: burrow heaps, first version. `clipkit.mound(..., rough=1.0, lumps=13, pebbles=10)` and
  `clods(..., rough=1.0)` build a ragged base with angular clods; `sink_pose` lets the heap crumble into the ground
  in `BurrowedLeave` (no pop). On `burrow_scorpion` (tail rears and stabs in `BurrowedAttack`), `razor_mantis`
  (abdomen tip hidden), `stag_behemoth`, `volatile_tick`; their old `Attack` clips end in rest. Recipe: mound and
  clods with `rough=1.0` in `build_burrow`; in `burrowed_leave` `earth(...)` for f < 6, then
  `sink_pose(fk, scales, 'mound', curve([(6, 0, 's'), (22, 1, 's')], f))`; re-render all `Burrowed*`, five clips
  take about 100 minutes, so two commands. Leftovers: on the large heaps (mantis, behemoth) the base is a flat
  plain brown disc with a 12-sided outline and few dark clods, far from the artwork's lumpy cone; more of the
  behemoth's rear plates stand out. A second heap version (U9) comes before the other burrowers adopt it.
- U7, done: `grav_harvester` gems make whole turns in Walk and Attack, Cast is a new motion (rises, swings, four
  pulses in turn); `mothership_carrier` crown makes a whole turn in Walk, Idle sends four drones out of the front
  bays; `star_dreadnought` radar makes a whole turn in Walk, Cast ends in a short bolt inside the picture;
  `prismatic_saucer` Idle rings at Walk's speed. Leftovers: the harvester's Cast pulses run out of the strip at the
  lower right and its rising strands are thin dotted arcs; the carrier's door panels stay barely visible (the
  drones carry it); the dreadnought's shot reads as a short bolt, and its side strips cut the nose; the saucer's
  crystal turns a full turn in Idle against half in Walk.
- U8, done: `pulse_bot` has a fifth paint view `back` (Flow, second attempt kept; overlap 0.970), mesh and clips
  unchanged. `twin_soul_avatar`: the game keeps only atlas colour times (light + one emission strength per
  material), so the glow structure (violet clouds, forked lightning, hot chest core) is painted into the atlas per
  texel (`repaint` argument in its `unit.py`), strengths Energy 1.5, Flame 0.8, Face 0.5, Eye 3.0; faces have a
  brow, sockets, cheekbones and jaw; Idle is new (leans back, arms low, pauldrons float, shards swing round the
  body); Attack ends in rest. Leftovers: bot's calf backs and inner legs plain; avatar's faces still smooth, flames
  are solid tongues, shards swing about ±50° instead of orbiting, in-game look not yet seen in the client.
- U9, done: second heap version in `kit/clipkit.py` (`mound(..., rough=1.0)`: domed bumpy base with a lobed
  outline, two-toned clumps, many crumbs; counts follow the radii, `verts=330`, `cell=0.30`; `lumps`/`pebbles`
  ignored). Accepted for the rollout. Recipe: in `build_burrow` `mound(b, 'mound', C, rx, ry, h, EARTH, seed=n,
  rough=1.0)` (plus `k=1/scale` on a scaled unit) and `clods(..., rough=1.0)`; run `kit/unit.sh <slug>` with no
  arguments and read `UNIT heap` and `UNIT bounds` (trim radii if the bounds moved, try another seed if a side is
  plain); `burrowed_leave` as in U2; re-render all `Burrowed*` (about 60 minutes). Leftovers: the tick's heap is a
  few coarse slabs in one tone; behemoth's rear plates stand out behind the heap; mantis abdomen tip peeks out in
  `BurrowedAttack`; clumps read slightly as faceted rock and are lighter than the artwork's dark earth.
- U10, done (Flow): `colossus_mech` has a sixth paint view `back` (one attempt, overlap 0.972);
  `prismatic_saucer` has its `bottom` view painted (second attempt, 0.976), `gemtex` run after the bake. The
  saucer's four level views are pinned to their original framing in `unit.py` and keep their committed masks: do
  not regenerate those masks with `refviews` without restoring them. Leftovers: faint radial streaks on the backs
  of the mech's missile pods and the rim of the saucer's engine pod; the saucer's centre disc underneath is flat
  violet; the mech's `stills` run ends with `KeyError "tube.L"` in the HighImpact effect after the stills are
  written (mode geometry is left out of stills runs).
- U12, done: kit heap on `blighted_bloater` (bone `soil`, seed 9), `mortar_stag` (seed 1), `necro_mortar` (seed 3),
  `abomination_behemoth` (`soil`, seed 12, `rx` 1.46, `ry` 1.58). Leftovers: the abomination's skull lies at the
  heap's front foot and its rear iron plate and far shoulder plate stand out (artwork: spine and tusks only); the
  bloater's heap is slightly smaller in x. Fast previews take over two minutes per clip; a one-frame probe is quicker.
- U13, done: kit heap on `thorn_viper` (seed 28; hood folds narrower, enter/leave wind, Idle stronger),
  `blood_spitter` (seed 4; body deeper, neck stretched, Idle stronger), `hive_matron` (seed 7; `Attack` ends in
  rest, abdomen folds under while sinking, `Cast` lift higher), `vampire_matriarch` (seed 28; outer wings swing
  forward out of the heap). Leftovers: viper's coil passes through bare ground beside the young heap in the enter
  clip; spitter's muzzle overhangs the heap's foot; matron's abdomen dips through bare ground behind the heap for
  a few frames; matriarch's crown is hidden and the far wing is an edge-on sliver.
- U16, done (brief for the rest: `kit/BRIEF_HATCH.md`): Hatch interiors of `burial_shroud` (bound figure with
  ember eyes, blood-soaked cloth lining), `blighted_bloater_shroud` (pale stitched body, veined lining, sinew
  threads), `brood_lord_cocoon` (curled larva, slime threads), `dread_nosferatu_shroud` (creature wrapped in its
  wings; `Hatch` moves the ears to its head). Each `unit.py` has an `inside_texels` step after `bake`. Leftovers:
  `Idle` of these four was not re-rendered (strips and videos are the old ones; one-frame probes look unchanged,
  the bloater shroud's was not probed); burial figure's fallen shell halves are flat sheets; the bloater's red bloom
  washes the body toward white; the larva is half hidden by the light ring; nosferatu body reads as a glossy red drop.
- U14, done: kit heap on `nectar_worker` (seed 3; `Attack` ends in rest, `Cast` glow visible), `ghoul_thrall`
  (`cell=0.24`, centre y -0.06, radii 0.86/0.82), `grave_burrower` (height 0.32, `SINK` 0.30), `crypt_stalker`
  (centre x 0.45, radii 1.15, `SINK` 1.90, arms straight; `Attack` ends in rest). On thrall and stalker the earth
  bones moved, so their hidden translations differ in every clip. Leftovers: worker's `BurrowedCast` cracks thin;
  thrall's pickaxe hand is a knob, a white dot flashes for a frame in `BurrowedCast`; burrower's coil arcs show
  less than in the artwork and a tail-blade piece floats for a frame in `BurrowedEnter`; stalker's shoulder plate
  and forearm cut through the heap in `BurrowedAttack`, a pale spine tip shows at the heap's back edge.
- U11, done: kit heap on `rhino_beetle` (radii 1.88/1.52, seed 117, arched burrowed pose), `bone_juggernaut`
  (height 0.44), `mycelium_shaman` (`Cast` tendril wider), `necro_acolyte` (height 0.36, hood tilted toward the
  camera); `BurrowedWalk` rocks the heap more. The second bone (`mound2`/`zmound2`) stays without earth. All 20
  burrowers now carry the kit heap. Leftovers: a thin teal sliver on the beetle's near slope; juggernaut's skull
  lift in `BurrowedAttack` small; a tall clump beside the acolyte's staff; the acolyte's `Idle`, `Walk`, `Attack`,
  `Cast` videos predate the bone rename (names only).
- U17, done: Hatch interiors of `grave_burrower_shroud` (wyrm and wrap lining painted, sinews),
  `necro_mortar_shroud` (pleated `Lining`, molten chest crust, sinews), `ravager_cocoon` (inner sheets on the husk
  plates, dark pupal core with bile furrows, ring lowered and bloom reduced); `Idle` re-rendered.
  `soul_ferry_shroud` left as it was (its lantern reads well). Each changed unit has `inside.py` and
  `tex/atlas_base.png` (the atlas as baked, which `repaint` starts from). Leftovers: wyrm's belly pale at game
  size; mortar's sinews are straight and read as wires; ravager's core is a smooth ball with a bright furrow net.
- U18, done: Hatch interiors of `lurker_egg` (curled scorpion embryo with claws, plates, tail), `grove_larva_egg`
  (the grove larva: ringed grub, plates, head), `baneling_cocoon` (the tick: acid sacs on a web, belly plates, head
  shield), `amber_ferry_cocoon` (amber sacs in a dark web, veined husk lining; core mesh thinned). New materials
  with `paint=False`; `Idle` re-rendered. Leftovers: the single-sided shell shards of the two eggs and the
  baneling dome show the mirrored outside paint on their inner faces (lining needs a second skin); lurker's back
  plates are regular stripes; larva's face is simple; tick's head sits low behind the front shard.
- U20, done: `Idle` of the four U16 units re-rendered. Fixed: `blighted_bloater_shroud` small hand has its own
  material `Hand` (it had turned dark red); `brood_lord_cocoon` petal tips no longer repainted lime (sign in
  `petal_inside`). Leftover: the flesh in `burial_shroud`'s front tear is dark maroon instead of the old bright
  red (brightening it means recolouring the figure `Hatch` bares).
- U19, done (no Flow): `ghoul_thrall` and `pulse_bot` fill unpainted texels after `bake` (thrall: nearest paint of
  the same material and bone; bot: paint of the opposite side of the part, then nearest; `refill` redoes it;
  writes `paint/cover.png`, `paint/atlas_projected.png`; a bake takes about 10 minutes longer; the bot's `.glb`
  grew to 6.7 MB). Stills runs of `colossus_mech` and `ghoul_thrall` end cleanly. Leftovers: filled leg areas are
  smooth; the bot's inner faces mirror the outer ones.

## 7. Buildings improvement round (started 2027-01-02; brief: `kit/BRIEF_BUILDFIX.md`)

Sweep of 2027-01-02: 23 of 71 buildings failed `Idle loops`; contact sheets in `~/scratch/tmp/bround/contact_*.jpg`.

- **B1 (done):** `Idle` loops of `blood_well`, `capacitor_dome`, `duplicator_module_pod`, `fusion_reactor_dome`,
  `machining_plant_dome`, `mechanics_lab_dome`, `orbital_relay_dome`, `shadow_maw`: symmetry entries, and clip
  changes for `gear` (two teeth per loop), `crown` (a whole turn per loop: twice as fast) and `pulse0..3` (return
  hidden for two frames). Leftover: in the old files `Construct`'s last pose differs from `Idle`'s first on
  animated idle bones of `blood_well`, `mechanics_lab_dome`, `shadow_maw`, `machining_plant_dome`,
  `orbital_relay_dome`, `duplicator_module_pod` (the checker does not test it; a pop when the game switches
  clips); gear and fusion swirl barely visible at game size.
- **B2 (done):** `Idle` loops of the 13 failing Cosmic Enclave buildings. Symmetry entries for seven; whole turns
  or sways for `citadel_nexus_dome`, `psionic_archives_dome`, `robotic_assembly_bay_dome`, `robotic_foundry_dome`,
  `stellar_portal_dome`, `templar_conclave_dome`, `tesla_sentinel_dome`. Leftover: `psionic_archives_dome` `pulse2`
  and the Tesla beads fly back in one frame unhidden; `robotic_assembly_bay_dome` windows hidden behind the yoke;
  `stellar_portal_dome` has a flat white rectangle behind the crystal; 11 of the 13 fail the new
  `Construct ends in the first pose of Idle` check (for the batch after B4).
- **B0 (done):** kit helpers in `kit/buildingkit.py`, all opt-in through `UNIT` keys: `after_bake=fn(at)` with
  `Atlas` (`sel`, `mul`, `gamma`, `saturate`, `tint`, `toward`, `grey`), `trim_paint`, `hole_glow`, `tunnel`,
  `amber_cells`, `paint_split` (not tried with Flow). Docs: "Building helpers" in `kit/README.md`. Proved on
  `spine_den_dome` (chitin dark teal, cave gradient), `ancient_tree_dome` (amber cells), `grave_cairn` (charcoal
  stone). Gains are modest: they fix colour, not shape. Leftover: spine den cave lacks the yellow core; amber
  reads as honeycomb, not glass; `tunnel` untested on a building.
- **B3 (done):** turns. `warp_gate_dome` -27° (scaled 1.09; loop by symmetry entries), `abomination_vault` -25°
  and `cathedral_of_night` -25°: both now stand on an unturned square paved slab and are about a quarter smaller
  in plan (a square that fills its footprint cannot turn inside it); the cathedral is also lower (7.65 m, was
  11.55 m). Vault stone darkened, its gargoyles free-standing. Paint views are taken before the turn, so old
  paint keeps fitting. Leftover: warp portal flatter and paler than drawn; cathedral rose window an ellipse,
  front overlap 0.876 (unpainted buttress corners show vertex colours). Open for the owner: turned-and-smaller
  on a slab (default, kept) against full-size and foreshortened.
