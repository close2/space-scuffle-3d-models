# Clips: what every unit has and what it still needs

The list for the stage "missing animations". One row per unit and for the two buildings that
burrow. "Has now" is read from the `.glb` files (2026-12-31), with each clip's length in frames. How to add the clips
of a row: `BRIEF_CLIPS.md`. The worked example is `burrow_scorpion` (batch 0).

## Clip names and rules

Frame rate 24 (the kit's `FPS`). A length of n frames means `frames=n` in `unit.py`: n + 1 poses, n / 24 seconds.
The **rest pose** is the model's bind pose; `Idle` and `Attack` start in it. The **mode pose** of a mode is the
first pose of its `<Mode>Idle`.

| Clip | Starts in | Ends in | Plays | Frames |
|---|---|---|---|---|
| `Idle` | rest pose | rest pose | seamless loop | 48 |
| `Walk` | (exists) | same as start | seamless loop | as it is |
| `Attack` | rest pose (exists) | rest pose | once | as it is |
| `Cast` | rest pose | rest pose | once for an ability, repeated while a worker harvests or builds | 24 to 36 |
| `<Mode>Enter` | rest pose | mode pose | once, the last pose is held | 24 to 48, usually 36 |
| `<Mode>Idle` | mode pose | mode pose | seamless loop | 48 |
| `<Mode>Walk` | any pose of its cycle | same as start | seamless loop, with `travel` | 16 to 48 |
| `<Mode>Attack` | mode pose | mode pose | once | 24 to 30 |
| `<Mode>Cast` | mode pose | mode pose | once or repeated, as `Cast` | 24 to 36 |
| `<Mode>Leave` | mode pose | rest pose | once, the last pose is held | 24 to 36, usually 30 |

- `<Mode>` is the catalog's `mode_name` in CamelCase: `burrowed` → `Burrowed`, `siege_mode` → `SiegeMode`,
  `high_impact` → `HighImpact`, `assault_mode` → `AssaultMode`, `defender_mode` → `DefenderMode`,
  `surveillance` → `Surveillance`. Examples: `BurrowedEnter`, `SiegeModeAttack`, `HighImpactWalk`.
- The slices of a mode are those of `docs/media/missing-media.md` section 2.2 in the game repository (rows 1 to 27).
  The cloaked modes (rows 28, 29) get no clips: the game draws the cloak itself.
- **`Idle`** goes to every unit that lacks it (64). Cocoons, eggs, shrouds and the three units that already idle keep
  what they have. `Hatch`, `Construct` and all existing clips stay as they are.
- **`Cast`** goes to the four workers (harvesting, building, repairing) and to units with a catalog ability that
  their `Attack` does not show (16 in all). No `Cast` for: mode switches (they are the `Enter` and `Leave` clips),
  teleports (Blink, Shadow Stride: the unit only vanishes and reappears), the self-buff Lunge, Explode (it is the
  `Attack`), unloading a transport, and weaponless units whose `Attack` already is their one ability.
- Geometry that only a mode shows (earth, struts) sits on bones of its own, at full size in the rest pose and scaled
  to nothing in every default-state clip, under 400 vertices, with constant-colour materials (no paint).
- `kit/glbcheck.py` checks the start, end and loop rules of this table on the exported `.glb`.

## Counts

- `Idle`: 64 units. `Cast`: 16 units (4 workers, 12 with abilities); 2 of them also `BurrowedCast`.
- Modes: `burrowed` 20 units and 2 buildings, of which 4 units with `BurrowedWalk`, 14 with `BurrowedAttack`;
  `siege_mode`, `high_impact`, `assault_mode`, `defender_mode`, `surveillance` one unit each.
- 15 units need nothing. New clips in all: 187 (5 of them done, on `burrow_scorpion`).

## Batches

Units with modes first. One agent per batch, one unit after the other; twins (a Swarm unit and its Coven copy) are in
the same batch because their clips follow the same plan. The `Idle`-only batches are larger because one loop per
unit is little work.

| Batch | What | Units |
|---|---|---|
| 0 | trial, done | `burrow_scorpion` |
| 1 | burrowed, with a moving mound | `rhino_beetle`, `bone_juggernaut`, `mycelium_shaman`, `necro_acolyte` |
| 2 | burrowed, small melee | `razor_mantis`, `crypt_stalker`, `volatile_tick`, `blighted_bloater` |
| 3 | burrowed, heavy | `mortar_stag`, `necro_mortar`, `stag_behemoth`, `abomination_behemoth` |
| 4 | burrowed, no attack | `thorn_viper`, `blood_spitter`, `hive_matron`, `vampire_matriarch` |
| 5 | burrowed workers, the Coven lurker, the two buildings | `nectar_worker`, `ghoul_thrall`, `grave_burrower`, `moss_seedpod_dome`, `grave_cairn` |
| 6 | machine stances | `railgun_crawler`, `colossus_mech`, `vector_interceptor`, `sky_bastion` |
| 7 | the orb and the casting workers | `stealth_eye_orb`, `welder_drone`, `grav_harvester`, `flying_saucer` |
| 8 | casters | `prism_weaver`, `cerebral_elder`, `star_dreadnought`, `tongue_chameleon`, `spectral_lasher` |
| 9 | `Idle` only | `amber_ferry_dome`, `amber_pollen_dome`, `astral_vagrant`, `blood_batling`, `brood_mite`, `cloak_gunship`, `dread_gargoyle`, `dread_nosferatu` |
| 10 | `Idle` only | `jet_jumper`, `mothership_carrier`, `napalm_brawler`, `napalm_wheeler`, `omni_probe_drone`, `phase_prism_saucer`, `prismatic_saucer`, `psi_grey` |
| 11 | `Idle` only | `pulse_bot`, `repair_shuttle`, `saucer_interceptor`, `shadow_visitor`, `shock_golem`, `sky_leviathan`, `sonic_bat`, `soul_ferry` |
| 12 | `Idle` only | `specter_android`, `spore_matriarch`, `tripod_annihilator`, `twin_soul_avatar`, `vampire_bat_fiend`, `void_goliath`, `warp_strider` |

## The list

| Directory | Faction | Has now (frames) | Gets | Why `Cast` | Batch |
|---|---|---|---|---|---|
| `abomination_behemoth` | Nocturne Coven | Attack 26, Walk 32 | `Idle`, `BurrowedEnter`, `BurrowedIdle`, `BurrowedAttack`, `BurrowedLeave` |  | 3 |
| `amber_ferry_cocoon` | Sylvan Swarm | Hatch 26, Idle 48, Walk 32 | nothing |  | none |
| `amber_ferry_dome` | Sylvan Swarm | Attack 28, Walk 32 | `Idle` |  | 9 |
| `amber_pollen_dome` | Sylvan Swarm | Attack 26, Walk 24 | `Idle` |  | 9 |
| `astral_vagrant` | Cosmic Enclave | Attack 24, Walk 24 | `Idle` |  | 9 |
| `baneling_cocoon` | Sylvan Swarm | Hatch 24, Idle 48 | nothing |  | none |
| `blighted_bloater` | Nocturne Coven | Attack 24, Walk 32 | `Idle`, `BurrowedEnter`, `BurrowedIdle`, `BurrowedAttack`, `BurrowedLeave` |  | 2 |
| `blighted_bloater_shroud` | Nocturne Coven | Hatch 24, Idle 48 | nothing |  | none |
| `blood_batling` | Nocturne Coven | Attack 24, Walk 12 | `Idle` |  | 9 |
| `blood_spitter` | Nocturne Coven | Attack 24, Walk 24 | `Idle`, `BurrowedEnter`, `BurrowedIdle`, `BurrowedLeave` |  | 4 |
| `bone_juggernaut` | Nocturne Coven | Attack 24, Walk 28 | `Idle`, `BurrowedEnter`, `BurrowedIdle`, `BurrowedWalk`, `BurrowedAttack`, `BurrowedLeave` |  | 1 |
| `brood_lord_cocoon` | Sylvan Swarm | Hatch 24, Idle 48 | nothing |  | none |
| `brood_mite` | Sylvan Swarm | Attack 24, Walk 16 | `Idle` |  | 9 |
| `burial_shroud` | Nocturne Coven | Hatch 24, Idle 48 | nothing |  | none |
| `burrow_scorpion` | Sylvan Swarm | Attack 24, BurrowedAttack 24, BurrowedEnter 36, BurrowedIdle 48, BurrowedLeave 30, Idle 48, Walk 20 | nothing (got `Idle`, `BurrowedEnter`, `BurrowedIdle`, `BurrowedAttack`, `BurrowedLeave`) |  | 0 (trial, done) |
| `cerebral_elder` | Cosmic Enclave | Attack 24, Walk 48 | `Idle`, `Cast` | `Cast`: Psionic Storm | 8 |
| `cloak_gunship` | Automaton Directorate | Attack 24, Walk 48 | `Idle` |  | 9 |
| `colossus_mech` | Automaton Directorate | Attack 26, Walk 40 | `Idle`, `HighImpactEnter`, `HighImpactIdle`, `HighImpactWalk`, `HighImpactAttack`, `HighImpactLeave` |  | 6 |
| `crypt_grub` | Nocturne Coven | Idle 48, Walk 20 | nothing |  | none |
| `crypt_stalker` | Nocturne Coven | Attack 24, Walk 18 | `Idle`, `BurrowedEnter`, `BurrowedIdle`, `BurrowedAttack`, `BurrowedLeave` |  | 2 |
| `dread_gargoyle` | Nocturne Coven | Attack 24, Walk 16 | `Idle` |  | 9 |
| `dread_nosferatu` | Nocturne Coven | Attack 24, Walk 32 | `Idle` |  | 9 |
| `dread_nosferatu_shroud` | Nocturne Coven | Hatch 24, Idle 48 | nothing |  | none |
| `flying_saucer` | Cosmic Enclave | Attack 24, Walk 48 | `Idle`, `Cast` | `Cast`: Graviton Beam | 7 |
| `ghoul_thrall` | Nocturne Coven | Attack 24, Walk 24 | `Idle`, `Cast`, `BurrowedEnter`, `BurrowedIdle`, `BurrowedAttack`, `BurrowedCast`, `BurrowedLeave` | `Cast`: harvests, becomes the building | 5 |
| `grav_harvester` | Cosmic Enclave | Attack 24, Walk 24 | `Idle`, `Cast` | `Cast`: harvests, builds | 7 |
| `grave_burrower` | Nocturne Coven | Attack 24, Walk 36 | `Idle`, `BurrowedEnter`, `BurrowedIdle`, `BurrowedAttack`, `BurrowedLeave` |  | 5 |
| `grave_burrower_shroud` | Nocturne Coven | Hatch 24, Idle 48 | nothing |  | none |
| `grove_larva` | Sylvan Swarm | Idle 48, Walk 24 | nothing |  | none |
| `grove_larva_egg` | Sylvan Swarm | Hatch 24, Idle 48 | nothing |  | none |
| `hive_matron` | Sylvan Swarm | Attack 24, Walk 32 | `Idle`, `Cast`, `BurrowedEnter`, `BurrowedIdle`, `BurrowedLeave` | `Cast`: Inject Larva, Plant Moss Seedpod | 4 |
| `jet_jumper` | Automaton Directorate | Attack 24, Walk 20 | `Idle` |  | 10 |
| `lurker_egg` | Sylvan Swarm | Hatch 24, Idle 48 | nothing |  | none |
| `mortar_stag` | Sylvan Swarm | Attack 24, Walk 20 | `Idle`, `Cast`, `BurrowedEnter`, `BurrowedIdle`, `BurrowedAttack`, `BurrowedLeave` | `Cast`: Bile Mortar | 3 |
| `mothership_carrier` | Cosmic Enclave | Attack 24, Walk 48 | `Idle` |  | 10 |
| `mycelium_shaman` | Sylvan Swarm | Attack 24, Walk 32 | `Idle`, `Cast`, `BurrowedEnter`, `BurrowedIdle`, `BurrowedWalk`, `BurrowedLeave` | `Cast`: Neural Parasite, Microbial Shroud (`Attack` is Fungal Growth) | 1 |
| `napalm_brawler` | Automaton Directorate | Attack 26, Walk 24 | `Idle` |  | 10 |
| `napalm_wheeler` | Automaton Directorate | Attack 26, Walk 16 | `Idle` |  | 10 |
| `necro_acolyte` | Nocturne Coven | Attack 24, Walk 28 | `Idle`, `Cast`, `BurrowedEnter`, `BurrowedIdle`, `BurrowedWalk`, `BurrowedLeave` | `Cast`: Neural Parasite, Microbial Shroud (`Attack` is Fungal Growth) | 1 |
| `necro_mortar` | Nocturne Coven | Attack 24, Walk 24 | `Idle`, `Cast`, `BurrowedEnter`, `BurrowedIdle`, `BurrowedAttack`, `BurrowedLeave` | `Cast`: Bile Mortar | 3 |
| `necro_mortar_shroud` | Nocturne Coven | Hatch 24, Idle 48 | nothing |  | none |
| `nectar_worker` | Sylvan Swarm | Attack 24, Walk 16 | `Idle`, `Cast`, `BurrowedEnter`, `BurrowedIdle`, `BurrowedAttack`, `BurrowedCast`, `BurrowedLeave` | `Cast`: harvests, becomes the building | 5 |
| `omni_probe_drone` | Automaton Directorate | Attack 24, Walk 24 | `Idle` |  | 10 |
| `phase_prism_saucer` | Cosmic Enclave | Attack 30, Walk 48 | `Idle` |  | 10 |
| `prism_weaver` | Cosmic Enclave | Attack 24, Walk 48 | `Idle`, `Cast` | `Cast`: Guardian Shield, Force Field | 8 |
| `prismatic_saucer` | Cosmic Enclave | Attack 24, Walk 48 | `Idle` |  | 10 |
| `psi_grey` | Cosmic Enclave | Attack 24, Walk 24 | `Idle` |  | 10 |
| `pulse_bot` | Automaton Directorate | Attack 24, Walk 24 | `Idle` |  | 11 |
| `railgun_crawler` | Automaton Directorate | Attack 26, Walk 10 | `Idle`, `SiegeModeEnter`, `SiegeModeIdle`, `SiegeModeAttack`, `SiegeModeLeave` |  | 6 |
| `ravager_cocoon` | Sylvan Swarm | Hatch 24, Idle 48 | nothing |  | none |
| `razor_mantis` | Sylvan Swarm | Attack 24, Walk 20 | `Idle`, `BurrowedEnter`, `BurrowedIdle`, `BurrowedAttack`, `BurrowedLeave` |  | 2 |
| `repair_shuttle` | Automaton Directorate | Attack 24, Walk 48 | `Idle` |  | 11 |
| `rhino_beetle` | Sylvan Swarm | Attack 24, Walk 24 | `Idle`, `BurrowedEnter`, `BurrowedIdle`, `BurrowedWalk`, `BurrowedAttack`, `BurrowedLeave` |  | 1 |
| `saucer_interceptor` | Cosmic Enclave | Attack 24, Walk 48 | `Idle` |  | 11 |
| `shadow_visitor` | Cosmic Enclave | Attack 24, Walk 28 | `Idle` |  | 11 |
| `shock_golem` | Automaton Directorate | Attack 26, Walk 32 | `Idle` |  | 11 |
| `sky_bastion` | Automaton Directorate | Attack 24, Walk 48 | `Idle`, `DefenderModeEnter`, `DefenderModeIdle`, `DefenderModeAttack`, `DefenderModeLeave` |  | 6 |
| `sky_leviathan` | Sylvan Swarm | Attack 24, Walk 32 | `Idle` |  | 11 |
| `sonic_bat` | Sylvan Swarm | Attack 24, Walk 12 | `Idle` |  | 11 |
| `soul_ferry` | Nocturne Coven | Attack 30, Walk 24 | `Idle` |  | 11 |
| `soul_ferry_shroud` | Nocturne Coven | Hatch 26, Idle 48 | nothing |  | none |
| `soul_lantern` | Nocturne Coven | Idle 48, Walk 24 | nothing |  | none |
| `specter_android` | Automaton Directorate | Attack 24, Walk 28 | `Idle` |  | 12 |
| `spectral_lasher` | Nocturne Coven | Attack 24, Walk 24 | `Idle`, `Cast` | `Cast`: Blinding Cloud (`Attack` is Abduct) | 8 |
| `spore_matriarch` | Sylvan Swarm | Attack 24, Walk 36 | `Idle` |  | 12 |
| `stag_behemoth` | Sylvan Swarm | Attack 26, Walk 48 | `Idle`, `BurrowedEnter`, `BurrowedIdle`, `BurrowedAttack`, `BurrowedLeave` |  | 3 |
| `star_dreadnought` | Automaton Directorate | Attack 24, Walk 48 | `Idle`, `Cast` | `Cast`: Singularity Cannon, Fold Jump | 8 |
| `stealth_eye_orb` | Cosmic Enclave | Attack 30, Walk 48 | `Idle`, `SurveillanceEnter`, `SurveillanceIdle`, `SurveillanceLeave` |  | 7 |
| `thorn_viper` | Sylvan Swarm | Attack 24, Walk 32 | `Idle`, `BurrowedEnter`, `BurrowedIdle`, `BurrowedLeave` |  | 4 |
| `tongue_chameleon` | Sylvan Swarm | Attack 24, Walk 32 | `Idle`, `Cast` | `Cast`: Blinding Cloud (`Attack` is Abduct) | 8 |
| `tripod_annihilator` | Cosmic Enclave | Attack 26, Walk 36 | `Idle` |  | 12 |
| `twin_soul_avatar` | Cosmic Enclave | Attack 24, Walk 48 | `Idle` |  | 12 |
| `vampire_bat_fiend` | Nocturne Coven | Attack 24, Walk 16 | `Idle` |  | 12 |
| `vampire_matriarch` | Nocturne Coven | Attack 24, Walk 32 | `Idle`, `Cast`, `BurrowedEnter`, `BurrowedIdle`, `BurrowedLeave` | `Cast`: Inject Larva, Plant Moss Seedpod | 4 |
| `vector_interceptor` | Automaton Directorate | Attack 24, Walk 24 | `Idle`, `AssaultModeEnter`, `AssaultModeIdle`, `AssaultModeWalk`, `AssaultModeAttack`, `AssaultModeLeave` |  | 6 |
| `void_goliath` | Cosmic Enclave | Attack 24, Walk 32 | `Idle` |  | 12 |
| `volatile_tick` | Sylvan Swarm | Attack 24, Walk 12 | `Idle`, `BurrowedEnter`, `BurrowedIdle`, `BurrowedAttack`, `BurrowedLeave` |  | 2 |
| `warp_strider` | Cosmic Enclave | Attack 24, Walk 24 | `Idle` |  | 12 |
| `welder_drone` | Automaton Directorate | Attack 24, Walk 24 | `Idle`, `Cast` | `Cast`: harvests, builds, repairs | 7 |
| `buildings/moss_seedpod_dome` | Sylvan Swarm | Construct 72, Idle 60 | `BurrowedEnter`, `BurrowedIdle`, `BurrowedLeave` |  | 5 |
| `buildings/grave_cairn` | Nocturne Coven | Construct 72, Idle 48 | `BurrowedEnter`, `BurrowedIdle`, `BurrowedLeave` |  | 5 |

## Open points

- The game's reader (`tools/unit_models/reduce.py`) takes only `Walk` and `Attack` today, drops triangles those two
  clips never show and simplifies the mesh in the rest pose. To use mode clips it has to keep the mode geometry and
  read the names above; nothing on the game's side fixes these names yet.
- The game shows `Cast` only while a worker harvests or builds, and loops it. For ability units the clip is ready
  for when the game plays it once per cast. Weaponless casters (`mycelium_shaman`, `tongue_chameleon` and their
  twins) keep an ability in `Attack`, which the game does not show for them today.
- Teleports got no `Cast` (above). If the owner wants a flash-and-vanish clip for `warp_strider` and
  `shadow_visitor`, add a row.
- Workers also have artwork for carrying minerals and gas (`<slug>-minerals.png`, `<slug>-gas.png`, a loaded
  walk). It is not a catalog mode and not in this list.
- The two buildings are made with `buildingkit.py`; `clipkit.py` works there too, but the brief was tried on a unit
  only.
