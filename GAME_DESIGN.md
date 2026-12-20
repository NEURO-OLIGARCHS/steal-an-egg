# Steal an Egg

Open `Steal an Egg.rbxl` in Roblox Studio. Use the official Studio MCP for changes. The place contains the playable build and curated Library. Local Luau sources mirror the runtime scripts. BuildWorld and BalanceCheck run only in Studio Edit.

## Developer-approved target for the egg update

Aim for approximately **4 seconds** from shell break to visible creature without acceleration. Game Feel 02 shows this sequence around 02:29.5–02:33.5. Preserve anticipation and free camera control throughout the fixed sequence.

## Current implementation

The mechanics and numbers below describe the current build and simulation assumptions. Approval of a design target does not imply approval of the current implementation.

### Rescue loop

- Spawn outside your assigned ranch. Cross the red stripe and hold E, click or use the action button within 15 studs. Mining is peaceful. Each fossil has its own weighted loot list.
- The drill shop enables purchases at the displayed cash price, regardless of earlier tiers. Auto repeats valid drill hits. Hatching takes 4 seconds up to ×8 and 0.42 s more per luck step above it (about 6.9 s at ×1000). Only the charged hold is extended. The finder has exclusive pickup for the first 1.15 seconds after reveal. If a fossil and a loose pet are both nearby, E drills and Q picks up. A loose animal's overhead tag shows its 35-second despawn countdown, rarity and income. Pick it up within ten studs to trigger its biome guardian. A carried animal cannot enter the pack before extraction.
- Run back over the red stripe to secure the animal, record its species and mutation and select it. Press 1 to switch to the drill or 2–9 for up to eight secured animals. Slots also accept touch and mouse input.
- The pack holds 48 animals. Locks prevent sale. Bulk sale also skips selected, Epic or higher, mutated, large, giant and event animals. Open Ranch anywhere for Placed and Pack. Use the front of your Ranch and Treadmill signs to buy upgrades. Select Place in Pack, then click or tap a spot on your own lawn. Pets can share a spot while the ranch has free slots. Gamepads keep facing-based placement through the action button. Remove returns a resident to the pack. Swap exchanges it with the selected animal. Equip Best fills capacity by income without selling. Confirm sales for three seconds of base mutated income.
- The 392 × 280 plaza has six 68 × 58 ranches in two rows at x = −118, 0 and 118. Ranches start with three spaces and expand to 4, 5, 6, 8, 10 and 12. Placement uses half-stud offsets and size-dependent radii inside the fence. Add 0.35 studs between footprints. The preview can snap up to three studs from the aim point. Saved positions remain home anchors. Server-planned walks, social pauses and local idle poses leave those anchors unchanged. Each ranch has an exterior personal treadmill. Enter anywhere on the belt for automatic alignment and idle training. Speed progress slides in during training. Jump or release movement and walk away to leave. Stopping on the belt resumes training. Pet a nearby resident with the contextual action. Slow Mode retains accumulated speed and restores 18 studs per second.
- The Index pays one cash and Speed reward per discovered species (88 total). Existing species claims stay spent. Menus open in the field. Secure a wild catch before changing inventory or claiming rewards. The first placement offers a Rune. Later rescue milestones offer three weighted choices subject to stack caps. Reopen dismissed offers with empty hands.
- Visit the drill and trail stalls by the red line. Buy any affordable drill and equip owned drills for free. Trail unlocks remain sequential. Slow Mode, Index, Ranch and the inactive Premium preview stay on the HUD.

### World and pursuit

Eleven consecutive zones span 3,212 studs, growing from 182 to 402 in 22-stud steps. They start with 9–16 fossils each (134 total), with at most one jackpot slot per zone. Sites are scattered with 24 studs of clearance within each biome. Jungle sites are at least 65.47 studs from the red line. A beginner fossil stays in rotation near the approach. Guardians start nearer the return path. Regeneration starts after 15 seconds and staggers simultaneous losses at four-second intervals.

Each guardian prioritizes the nearest active carrier from its zone. Idle → Alert → Chase → Attack → Recovery → Return. The attack drops the animal where the carrier was caught and applies a brief physical impulse toward safety. The carrier keeps health. The drop has a fresh 35-second lifetime and a four-second reservation. A pickup has 3 seconds of grace. A returning guardian can turn back after recovery. Bounce can dislodge a nearby opposing carrier outside safety with an eight-second cooldown and five seconds of target protection.

| Biome | Base income per animal | Recommended speed | Base walk | Base guardian speed | Reach | Recovery |
| --- | --- | --- | --- | --- | --- | --- |
| Primal Jungle | $2–150/s | 5 | 23.90 | 17.14 | 5.2 | 3.60 s |
| Freak Valley | $70–2.5K/s | 30 | 30.36 | 28.92 | 5.45 | 3.38 s |
| Plush World | $1.65K–18.5K/s | 1K | 42.22 | 40.21 | 5.7 | 3.16 s |
| Cursed Lands | $14K–55K/s | 33K | 53.63 | 51.08 | 5.95 | 2.94 s |
| Monster Factory | $65K–260K/s | 5.2M | 70.11 | 66.77 | 6.2 | 2.72 s |
| Celestial Kingdom | $320K–1.3M/s | 260M | 77.84 | 74.14 | 6.45 | 2.50 s |
| Sunbaked Savanna | $1.6M–6.5M/s | 6.7B | 82.08 | 78.17 | 6.7 | 2.30 s |
| Frostpine Hollow | $8M–32.5M/s | 120B | 85.83 | 81.75 | 6.95 | 2.12 s |
| Marble Sanctum | $40M–160M/s | 1.6T | 89.21 | 84.96 | 7.2 | 1.96 s |
| Neon Circuit | $200M–800M/s | 43T | 93.50 | 89.05 | 7.45 | 1.82 s |
| Gilded Vault | $1B–6B/s | 1.6Qa | 98.21 | 93.53 | 7.7 | 1.70 s |

The table uses base speeds. The server multiplies player WalkSpeed by 220/168 beyond the red line and restores base speed on the plaza. Guardian steering, acceleration, lead and return use the original course units, mapping longitudinal movement back into world space. Capture reach stays in physical studs. Only the current target hears the chase loop.

| Egg | Spawn | Scale | Size-roll luck factor |
| --- | --- | --- | --- |
| Small | 25% | 0.7 | ×0.5 |
| Normal | 60% | 1 | ×1 |
| Large | 15% | 1.5 | ×2.5 |

Sizes (persistent IDs): Normal 1.0 (100% income), Big 1.6 (153%), Large 2.6 (197%), Huge 4.8 (270%), Giant 9.5 (414%), Titanic 12 (414%), Extra Giant 15 (414%). Footprints are capped at ×5; pickup reach grows with size and is measured on the ground. Ranch footprints grow by 42% of the extra scale so towering pets overlap the fence; carried pets cap at 2.2. Legacy Small (ID 1, 90%) is no longer rolled. Base size weights 84/12/3/0.8/0.2/0.07/0.025 use exponents 0/0.38/0.65/0.9/1.15/1.28/1.42 on max(1, luck^1.15 × shell factor). Big and larger weights scale from 25% in biome 1 to 100% in biome 11. Every size from Normal through Extra Giant can roll below ×1000. The ordinary ×1000 tier starts at Huge.

### Economy tuning

Balance sets per-species income, deposit weights, claim bases, drill and mill ranks, Trails and ranch prices. Each rarity step above the biome’s first species doubles both claim amounts. Claims fund early purchases and reduce training time. Trails multiply the current mill gain. Mill 9 with Trail 5 gives 7.5M Speed/s, or 4.5B in ten minutes online.

Ordinary luck starts with 568025, 270000, 110000, 36000, 10500, 2600, 1050, 700, 475, 350 and 300 parts per million for ×1.00 through ×1000. At biome b, multiply each weight by (1 + 0.28 × (b − 1)/(b + 10)) raised to its zero-based tier, then normalize. Each extra rarity rank multiplies relative species weight by luck^0.62. The selected tier is spread into a continuous, two-decimal luck value within its band, except the exact ×1000 jackpot. All listed species retain positive weight on ordinary eggs, with base percentages by deposit in Balance.

For mutation chance, let p be 4% plus eight percentage points per Prism stack. Multiply base odds by luck^0.9, convert back to probability q and use p + (0.92 − p) × (q − p)/(1 − p) through ×512. This preserves p at ×1.00 and approaches a 92% ceiling. Mutation income multipliers in order are Golden ×2.5, Frozen ×1.2, Crystal ×1.8, Infernal ×2.1, Sakura ×2.3, Shadow ×3, Rainbow ×3.5 and Celestial ×4. The base weights are 500, 300, 170, 110, 65, 35, 15 and 5, with luck exponents rising by 0.17 from 0 to 1.19. An ordinary ×1000 always rolls Shadow, Rainbow or Celestial and Huge or larger, for ×8.1–×16.56 base income. The Vault Jackpot Egg guarantees the top rarity, Celestial and Extra Giant.

The clover counter floats above the egg and slides down when the shell reaches the top of the screen. It starts at 1.00x and counts up to the rolled value in about 1.4–2.4 s. Tier milestones keep the slot ticks, colored rings and banners. From ×128 the hatch uses the full jackpot treatment with stronger shake, strobe, blasts and coin sounds. ×1000 adds a light pillar, particle fountain, twelve fireworks, gold rain and a JACKPOT banner. The hatch lasts 4 s plus 0.42 s per step above ×8. Pet rarity, size and mutation appear above the revealed pet. Intermediate numbers have no effect on loot. Gilded Vault holds one Jackpot Egg (fossil 24, large shell, 400% HP) that always rolls ×1000 and respawns as a Jackpot Egg.

Harvest adds 35% income per stack. Bedrock, Overdrive and Fault Line affect damage, drill rate and critical chance. With Bedrock, every fourth valid strike also echoes for 35% additional damage. Tailwind adds three physical speed units per stack. Let d = log10((Speed + 2)/2). Base walk speed is 18 + 4 × Speed/(Speed + 6) + 7.5 × min(d, 7) + 3 × max(d − 7, 0) + 3 × Tailwind stacks, capped at 132. The run animation plays at clamp(1.12 + 0.031 × (walk − 18), 1.12, 3.2), scaled by partial input in the field and at least 1.18 on the treadmill.

#### Reproducible checks

BalanceCheck uses seeds 3547–3562. The median first drill purchase takes 27 s. Drill IV, Breeze, four ranch slots and 30 Speed take 141 s. Median time to the last drill and Vault Speed is 2 h 54 min on the active route, including 74 min of training. The passive route takes 3 h 22 min. These estimates model failed escapes and immediate claims. Open access, shared deposits, drill skips and rare catches can change the route.

The project targets a maximum of 15 biomes plus a future New Year event. Starfall and the recurring x50 event are inactive.

## Authority and saves

The server owns damage, rolls, collection flags, cash, training, purchases, inventory, placement and Rune offers. Validate distances, movement, ownership and cooldowns. Amount stores nonnegative decimal strings for exact cash, income, damage, HP and speed. Addition, subtraction and bounded integer scaling operate on digits. Ratios and logarithms serve display and movement. Profiles upgrades version 1 and 2 records in place, retaining stable IDs and increasing capacity to fit existing residents. DrillSet tracks individual purchases. Older profiles without this field retain all drills through their prior highest unlock. Animal fields 6 and 7 store lawn-relative X and Z. Collection claims and credits share one leased version 3 record. Studio sessions use temporary data. Production uses guarded UpdateAsync writes in Excavation_1. Peak money, speed and playtime rankings merge the top 20 per category every two minutes outside Studio. Physical boards highlight personal scores. Only a matching ranked entry supplies a rank. A dash means unknown. No Robux transactions are enabled.
