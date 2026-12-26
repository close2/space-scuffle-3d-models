# Space Scuffle 3D units

Procedural Blender models of all 79 Space Scuffle units: rigged, with animation clips and a glowing strike effect.

- **Clips.** A unit that moves has `Walk` (flyers too: it is their flight loop). A unit with a weapon has `Attack`;
  a weaponless caster shows its ability as `Attack`, and a unit with neither has `Idle`. Cocoons, eggs and shrouds
  have `Idle` and a non-looping `Hatch`.
- **Painted.** 36 units carry a painted colour atlas. The other 43 are unpainted (vertex colours only) and their
  clip videos are fast previews, because the image generator used for painting hit its usage limit; they still
  need the paint pass described in `kit/BRIEF.md`. `kit/BRIEF_NOFLOW.md` is the addendum they were built from.

| Faction | Unit | Directory | Clips | Painted |
|---|---|---|---|---|
| Sylvan Swarm | Amber Ferry Balloon Cocoon | `amber_ferry_cocoon/` | Walk, Idle, Hatch | no |
| Sylvan Swarm | Amber Ferry Balloon | `amber_ferry_dome/` | Walk, Attack | no |
| Sylvan Swarm | Amber Spore Balloon | `amber_pollen_dome/` | Walk, Attack | no |
| Sylvan Swarm | Acid-Burst Beetle Cocoon | `baneling_cocoon/` | Idle, Hatch | no |
| Sylvan Swarm | Spore Matriarch Cocoon | `brood_lord_cocoon/` | Idle, Hatch | no |
| Sylvan Swarm | Brood Mite | `brood_mite/` | Walk, Attack | no |
| Sylvan Swarm | Subterranean Ambush Scorpion | `burrow_scorpion/` | Walk, Attack | yes |
| Sylvan Swarm | Grove Larva | `grove_larva/` | Walk, Idle | no |
| Sylvan Swarm | Grove Larva Egg | `grove_larva_egg/` | Idle, Hatch | no |
| Sylvan Swarm | Hive Matron | `hive_matron/` | Walk, Attack | yes |
| Sylvan Swarm | Burrow Scorpion Egg | `lurker_egg/` | Idle, Hatch | no |
| Sylvan Swarm | Bile-Artillery Beetle | `mortar_stag/` | Walk, Attack | yes |
| Sylvan Swarm | Mycelium Shaman | `mycelium_shaman/` | Walk, Attack | no |
| Sylvan Swarm | Forager Ant | `nectar_worker/` | Walk, Attack | yes |
| Sylvan Swarm | Mortar Stag Cocoon | `ravager_cocoon/` | Idle, Hatch | no |
| Sylvan Swarm | Razor Mantis | `razor_mantis/` | Walk, Attack | yes |
| Sylvan Swarm | Bombardier Rhino-Beetle | `rhino_beetle/` | Walk, Attack | yes |
| Sylvan Swarm | Sky Leviathan | `sky_leviathan/` | Walk, Attack | no |
| Sylvan Swarm | Glaive Wasp | `sonic_bat/` | Walk, Attack | no |
| Sylvan Swarm | Spore Matriarch | `spore_matriarch/` | Walk, Attack | no |
| Sylvan Swarm | Armored Stag Behemoth | `stag_behemoth/` | Walk, Attack | yes |
| Sylvan Swarm | Spine-Spitter Cobra | `thorn_viper/` | Walk, Attack | yes |
| Sylvan Swarm | Tongue Chameleon | `tongue_chameleon/` | Walk, Attack | no |
| Sylvan Swarm | Acid-Burst Beetle | `volatile_tick/` | Walk, Attack | yes |
| Cosmic Enclave | Astral Projecting Grey | `astral_vagrant/` | Walk, Attack | yes |
| Cosmic Enclave | Mind-Storm Elder | `cerebral_elder/` | Walk, Attack | yes |
| Cosmic Enclave | Roswell Flying Saucer | `flying_saucer/` | Walk, Attack | yes |
| Cosmic Enclave | Levitation Drone | `grav_harvester/` | Walk, Attack | no |
| Cosmic Enclave | Mothership Carrier | `mothership_carrier/` | Walk, Attack | no |
| Cosmic Enclave | Phase Transporter | `phase_prism_saucer/` | Walk, Attack | no |
| Cosmic Enclave | Force-Matrix Grey | `prism_weaver/` | Walk, Attack | yes |
| Cosmic Enclave | Prismatic Saucer | `prismatic_saucer/` | Walk, Attack | no |
| Cosmic Enclave | Psi-Blade Grey | `psi_grey/` | Walk, Attack | yes |
| Cosmic Enclave | Saucer Interceptor | `saucer_interceptor/` | Walk, Attack | no |
| Cosmic Enclave | Cloaked Abductor | `shadow_visitor/` | Walk, Attack | yes |
| Cosmic Enclave | Stealth Eye Orb | `stealth_eye_orb/` | Walk, Attack | no |
| Cosmic Enclave | Thermal Tripod | `tripod_annihilator/` | Walk, Attack | yes |
| Cosmic Enclave | Twin-Soul Avatar | `twin_soul_avatar/` | Walk, Attack | no |
| Cosmic Enclave | Hardened Shield Walker | `void_goliath/` | Walk, Attack | yes |
| Cosmic Enclave | Phase Tripod | `warp_strider/` | Walk, Attack | yes |
| Automaton Directorate | Cloak Gunship | `cloak_gunship/` | Walk, Attack | no |
| Automaton Directorate | Titan AA-Walker | `colossus_mech/` | Walk, Attack | yes |
| Automaton Directorate | Thruster Hound | `jet_jumper/` | Walk, Attack | yes |
| Automaton Directorate | Pyre Brawler | `napalm_brawler/` | Walk, Attack | yes |
| Automaton Directorate | Pyre Outrider | `napalm_wheeler/` | Walk, Attack | yes |
| Automaton Directorate | Omni-Probe Drone | `omni_probe_drone/` | Walk, Attack | no |
| Automaton Directorate | Aegis Pulse Bot | `pulse_bot/` | Walk, Attack | yes |
| Automaton Directorate | Railgun Crawler | `railgun_crawler/` | Walk, Attack | yes |
| Automaton Directorate | Repair Shuttle | `repair_shuttle/` | Walk, Attack | no |
| Automaton Directorate | Shock Golem | `shock_golem/` | Walk, Attack | yes |
| Automaton Directorate | Sky Bastion | `sky_bastion/` | Walk, Attack | no |
| Automaton Directorate | Null-Wave Android | `specter_android/` | Walk, Attack | yes |
| Automaton Directorate | Star Dreadnought | `star_dreadnought/` | Walk, Attack | no |
| Automaton Directorate | Vector Interceptor | `vector_interceptor/` | Walk, Attack | no |
| Automaton Directorate | Welder Drone | `welder_drone/` | Walk, Attack | yes |
| Nocturne Coven | Abomination Behemoth | `abomination_behemoth/` | Walk, Attack | yes |
| Nocturne Coven | Blighted Bloater | `blighted_bloater/` | Walk, Attack | yes |
| Nocturne Coven | Bloater Shroud | `blighted_bloater_shroud/` | Idle, Hatch | no |
| Nocturne Coven | Blood Batling | `blood_batling/` | Walk, Attack | no |
| Nocturne Coven | Gargoyle Fiend | `blood_spitter/` | Walk, Attack | yes |
| Nocturne Coven | Bone Juggernaut | `bone_juggernaut/` | Walk, Attack | yes |
| Nocturne Coven | Burial Shroud | `burial_shroud/` | Idle, Hatch | no |
| Nocturne Coven | Crypt Grub | `crypt_grub/` | Walk, Idle | no |
| Nocturne Coven | Feral Ghoul | `crypt_stalker/` | Walk, Attack | yes |
| Nocturne Coven | Dread Gargoyle | `dread_gargoyle/` | Walk, Attack | no |
| Nocturne Coven | Dread Nosferatu | `dread_nosferatu/` | Walk, Attack | no |
| Nocturne Coven | Nosferatu Shroud | `dread_nosferatu_shroud/` | Idle, Hatch | no |
| Nocturne Coven | Ghoul Thrall | `ghoul_thrall/` | Walk, Attack | yes |
| Nocturne Coven | Grave Wyrm | `grave_burrower/` | Walk, Attack | no |
| Nocturne Coven | Grave Wyrm Shroud | `grave_burrower_shroud/` | Idle, Hatch | no |
| Nocturne Coven | Necromancer Acolyte | `necro_acolyte/` | Walk, Attack | yes |
| Nocturne Coven | Plague Mortar | `necro_mortar/` | Walk, Attack | yes |
| Nocturne Coven | Plague Mortar Shroud | `necro_mortar_shroud/` | Idle, Hatch | no |
| Nocturne Coven | Soul Ferry | `soul_ferry/` | Walk, Attack | no |
| Nocturne Coven | Soul Ferry Shroud | `soul_ferry_shroud/` | Idle, Hatch | no |
| Nocturne Coven | Soul Lantern | `soul_lantern/` | Walk, Idle | no |
| Nocturne Coven | Chain Wraith | `spectral_lasher/` | Walk, Attack | no |
| Nocturne Coven | Vampire Bat-Fiend | `vampire_bat_fiend/` | Walk, Attack | no |
| Nocturne Coven | Vampire Matriarch | `vampire_matriarch/` | Walk, Attack | yes |

## What is in a unit directory

- `<slug>.glb`: the game-ready model (mesh, skeleton, painted atlas where there is one, and the animation clips). The strike
  effect is render-only and not part of it.
- `<slug>.blend`: the Blender scene with textures packed, the clips and the effect objects.
- `unit.py`: the source. The whole model, rig and animation are generated by this script on top of `kit/`.
- `tex/atlas.png`: the painted colour atlas (painted units only). `flow/`: the generated model sheets and paint-overs it was projected
  from. `paint/`: the reference views and fit checks of that projection.
- `sheet.jpg`, `still_*.png`, `cmp_keyframe.jpg`, `overview.jpg`, `strip_*.jpg`, `*.mp4`: renders.

## Rebuilding

Needs Blender 5.3 on the path. `kit/README.md` has the commands and conventions, `kit/BRIEF.md` the brief a unit
was built from. The scripts were written for `~/scratch/blender/` and the Flow job files contain absolute paths
from that machine; `kit/flow.sh` drives a signed-in browser there and is not portable as is.

`razor_mantis/build_mantis.py` and `build_mantis_v1.py` are the original single-file versions the kit grew out of.
