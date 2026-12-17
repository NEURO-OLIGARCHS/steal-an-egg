# Steal an Egg

Open `Steal an Egg.rbxl` in Roblox Studio. Use the official Studio MCP for changes. The place contains the playable build and curated Library. Local Luau sources mirror the runtime scripts. BuildWorld and BalanceCheck run only in Studio Edit.

## Developer-approved target for the egg update

Aim for approximately **4 seconds** from shell break to visible creature without acceleration. Game Feel 02 shows this sequence around 02:29.5–02:33.5. Preserve anticipation and free camera control throughout the fixed sequence.

## Current implementation

The mechanics and numbers below describe the current build and simulation assumptions. Approval of a design target does not imply approval of the current implementation.

### Rescue loop

- Spawn outside your assigned ranch. Cross the red stripe and hold E, click or use the action button within 15 studs. Mining is peaceful. Each fossil has its own weighted loot list.
- The drill shop enables purchases at the displayed cash price, regardless of earlier tiers. Auto repeats valid drill hits. Hatching takes 4 seconds up to ×8 and 0.42 s more per luck step above it (about 6.9 s at ×1000). Only the charged hold is extended. The finder has exclusive pickup for the first 1.15 seconds after reveal. If a fossil and a loose pet are both nearby, E drills and Q picks up. The animal remains available for 35 seconds. Pick it up within ten studs to trigger its biome guardian. A carried animal cannot enter the pack before extraction.
- Run back over the red stripe to secure the animal, record its species and mutation and select it. Press 1 to switch to the drill or 2–9 for up to eight secured animals. Slots also accept touch and mouse input.
- The pack holds 48 animals. Locks prevent sale. Bulk sale also skips selected, Epic or higher, mutated, large, giant and event animals. Open Ranch anywhere for Placed and Pack. Use your own Upgrade Ranch and Upgrade Treadmill signs within 16 studs for cash purchases. Select Place in Pack, then click (or tap) a spot on your lawn within 58 studs of it; the green preview follows the cursor. Gamepads keep facing-based placement with E. Ranch upgrades apply without camera or decor animation. Remove returns a resident to the pack. Swap exchanges it with the selected animal. Equip Best fills capacity by income without selling. Confirm sales for three seconds of base mutated income.
- The 392 × 280 plaza has six 68 × 58 ranches in two rows at x = −118, 0 and 118. Ranches start with three spaces and expand to 4, 5, 6, 8, 10 and 12. Placement uses half-stud offsets and size-dependent radii inside the fence. Add 0.35 studs between footprints. The preview can snap up to three studs from the aim point. Saved positions remain home anchors. Server-planned walks, social pauses and local idle poses leave those anchors unchanged. Each ranch has an exterior personal treadmill. Enter anywhere on the belt for automatic alignment and idle training. Speed progress slides in during training. Jump or release movement and walk away to leave. Stopping on the belt resumes training. Pet a nearby resident with the contextual action. Slow Mode retains accumulated speed and restores 18 studs per second.
- The Index tracks 66 animals across eleven biomes and a limited Starfall guest. Each biome awards cash and Speed for the first discovery, the featured species and the complete set. See DOCUMENTATION.md for the amounts. Existing claims remain spent. Menus open in the field. Secure a wild catch before changing inventory or claiming rewards. The first placement offers a Rune. Later rescue milestones offer three weighted choices subject to stack caps. Reopen dismissed offers with empty hands.
- Visit the drill and trail stalls by the red line. Buy any affordable drill and equip owned drills for free. Trail unlocks remain sequential. Slow Mode, Index, Ranch and the inactive Premium preview stay on the HUD.

### World and pursuit

Eleven consecutive 168-stud zones each start with nine fossils. Sites are scattered with 24 studs of clearance within each biome. Jungle sites are at least 50 studs from the red line. A beginner fossil stays in rotation near the approach. Guardians start nearer the return path. Regeneration starts after 15 seconds and staggers simultaneous losses at four-second intervals. Starfall chooses an eligible biome every 30 minutes per server. Its fossil lasts up to 270 seconds and yields Eclipse.

Each guardian prioritizes the nearest active carrier from its zone. Idle → Alert → Chase → Attack → Recovery → Return. The attack drops the animal where the carrier was caught and applies a brief physical impulse toward safety. The carrier keeps health. The drop has a fresh 35-second lifetime and a four-second reservation. A pickup has 1.35 seconds of grace. A returning guardian can turn back after recovery. Bounce can dislodge a nearby opposing carrier outside safety with an eight-second cooldown and five seconds of target protection.

| Biome | Base income per animal | Recommended speed | Effective walk | Guardian top speed | Reach | Recovery |
| --- | --- | --- | --- | --- | --- | --- |
| Primal Jungle | $3–15/s | 5 | 23.90 | 16.50 | 5.2 | 3.60 s |
| Freak Valley | $24–220/s | 30 | 30.36 | 26.86 | 5.45 | 3.38 s |
| Plush World | $600–2.5K/s | 1K | 42.22 | 38.87 | 5.7 | 3.16 s |
| Cursed Lands | $6K–24K/s | 33K | 53.63 | 50.43 | 5.95 | 2.94 s |
| Monster Factory | $500K–750K/s | 5.2M | 70.11 | 67.06 | 6.2 | 2.72 s |
| Celestial Kingdom | $3M–18M/s | 260M | 77.84 | 74.94 | 6.45 | 2.50 s |
| Sunbaked Savanna | $55M–82.5M/s | 6.7B | 82.08 | 79.33 | 6.7 | 2.30 s |
| Frostpine Hollow | $300M–450M/s | 120B | 85.83 | 83.23 | 6.95 | 2.12 s |
| Marble Sanctum | $1.6B–2.4B/s | 1.6T | 89.21 | 86.76 | 7.2 | 1.96 s |
| Neon Circuit | $8B–12B/s | 43T | 93.50 | 91.20 | 7.45 | 1.82 s |
| Gilded Vault | $45B–67.5B/s | 1.6Qa | 98.21 | 96.06 | 7.7 | 1.70 s |

Guardian speeds include the training curve adjustment at each biome recommendation. Acceleration scales proportionally. Only the current target hears the chase loop.

| Egg | Spawn | Scale | Size-roll luck factor |
| --- | --- | --- | --- |
| Small | 25% | 0.7 | ×0.5 |
| Normal | 60% | 1 | ×1 |
| Large | 15% | 1.5 | ×2.5 |

Sizes (persistent IDs): Normal 1.0 (100% income), Big 1.6 (150%), Large 2.6 (200%), Huge 4.8 (300%), Giant 9.5 (450%), Titanic 12 (600%), Extra Giant 15 (800%). Footprints are capped at ×5; pickup reach grows with size and is measured on the ground. Ranch footprints grow by 42% of the extra scale so towering pets overlap the fence; carried pets cap at 2.2. Legacy Small (ID 1, 90%) is no longer rolled. Base size weights 84/12/3/0.8/0.2/0.07/0.025 use exponents 0/0.2/0.4/0.6/0.85/0.95/1.05 on luck adjusted for shell size. Raw ×256 guarantees Large or better and ×1000 guarantees Giant or better.

### Economy tuning

The 17 rank anchors in Balance set base pet income, drill damage, HP, training gain, savings time and mill price. Drill cost is the previous income × min(previous rank, 10) × target seconds, rounded down after multiplication. Ranch and trail prices use separate lists. From biome 4, species above the first species' rarity earn ×1.5, or ×4 in biome 4. Each Index milestone pays once using the existing claim key.

The reference clips establish scale by zone order. In 05.56.01, the Index shows $3/s and a $100 plus 10 Speed award at 00:02, $6K/s at 00:17 and $500K/s at 00:21. The run from 00:55 to 01:25 supplies the eleven Speed targets. The 05.48.14 clip shows 100K HP at 00:02, 20M at 00:13 and 500K with a 60.6K hit at 00:25. The two upgrade signs in references/world_polish/04.png and 05.png show +36K per step and $14B upgrades. Shop price curves, unobserved gains, luck weights and the mapping to three claims per biome are project tuning choices.

Ordinary luck starts with 570000, 270000, 110000, 36000, 10500, 2600, 620, 180, 65, 28 and 7 parts per million for ×1 through ×1000. At biome b, multiply each weight by (1 + 0.28 × (b − 1)/(b + 10)) raised to its zero-based tier, then normalize. The top rarity receives luck^0.95 weight per pool entry. Other entries keep weight one below ×64 and zero thereafter. Duplicate entries count.

Mutation chance uses kp/(1−p+kp) with p = 4% plus eight points per Prism stack. A Common at ×8 or higher always mutates, and every egg at ×64 or higher mutates. Mutations (persistent IDs, income): Golden ×2, Frozen ×2.5, Crystal ×3, Infernal ×3.5, Sakura ×4, Shadow ×5, Rainbow ×6, Celestial ×8, with base weights 500, 300, 170, 110, 65, 35, 15 and 5 tilted by luck^0 … luck^0.84 in that order. ×128 guarantees Crystal or better, ×512 Sakura or better, ×1000 Rainbow or Celestial. See the conditional income estimates below.

The counter floats above the egg (slid down when the top leaves the screen) and climbs tier by tier. From ×8 the egg rattles and the camera shakes through Humanoid.CameraOffset; from ×64 the shell strobes rainbow and the screen strobes; every step fires a shockwave ring, and high rolls end in chained explosions. From ×128 the hatch uses the full jackpot treatment (boosted shake, strobe and blasts, jackpot slot and coin sounds); ×1000 adds a grand finale with a light pillar, particle fountain, twelve fireworks, gold rain and a JACKPOT banner. Hatch audio layers licensed slot-machine ticks, an ascending run, a riser before big breaks, a double crack and a win fanfare. It also triggers with flashes, confetti, FOV kicks and rising cues; ×8, ×32, ×128, ×512 and ×1000 show LUCKY, SUPER LUCKY, MEGA LUCK, ULTRA LUCK and JACKPOT banners. A hatch lasts 4 s plus 0.42 s per step above ×8. After the break, notable sizes and mutations show their own banners. Intermediate numbers have no effect on loot. Gilded Vault holds one Jackpot Egg (fossil 24, large shell, 400% HP) that always rolls ×1000 and hatches an Extra Giant Celestial of the top rarity; it respawns as a Jackpot Egg.

Harvest adds 35% income per stack. Bedrock, Overdrive and Fault Line affect damage, drill rate and critical chance. With Bedrock, every fourth valid strike also echoes for 35% additional damage. Tailwind adds three physical speed units per stack. Let d = log10((Speed + 2)/2). Walk speed is 18 + 4 × Speed/(Speed + 6) + 7.5 × min(d, 7) + 3 × max(d − 7, 0) + 3 × Tailwind stacks, capped at 132. The run animation plays at clamp(1.12 + 0.031 × (walk − 18), 1.12, 3.2), scaled by partial input in the field and at least 1.18 on the treadmill.

#### Reproducible checks

Run src/BalanceCheck.luau in Studio Edit. The route buys sequential drills, staggers support upgrades, trains to recommendations and cycles same-rank deposits. It claims eligible rewards, keeps the highest earners and sells surplus pets at three seconds of income. Travel includes 89 safe studs each way, ideal hit cadence, the actual reveal and six seconds of handling. The model assumes successful rescues, room to place the best residents, immediate sales and no competition. It excludes event drops, the guaranteed jackpot and offline earnings.

Across seeds 3547–3562, the median time to drill 17 plus Vault Speed is 11 h 28 min with repeated active trips, 29 h 45 min when switching to online idle income after at most six trips per rank, and 6 h 34 min with favorable Harvest and Prism offers. The first upgrade takes 26 s in the model. Median time to drills 4, 7, 10, 13 and 16 is about 3 min, 10 min, 33 min, 2 h 31 min and 7 h 18 min. The game also permits skipping affordable drill ranks. Live purchase times can differ.

#### Regular hatch odds

Each row uses the last regular deposit in that biome, matching drill, no runes and one successful return per hatch. The combination is the featured species with any mutation and Big or larger. The probabilities sum the joint outcomes within each luck tier over the actual shell mix. Hourly values assume uninterrupted farming. The final column is a mean waiting time across independent rolls, with no pity mechanic.

| Biome | Round trip | Hatches/h | Mutated | Giant+ | Combination | Combos/h | ×1000 per million | Mean to ×1000 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 14.5 s | 140.6 | 7.61% | 0.58% | 0.766% | 1.08 | 7.00 | 1016 h |
| 5 | 24.1 s | 98.2 | 7.95% | 0.62% | 0.377% | 0.37 | 13.68 | 744 h |
| 11 | 37.7 s | 64.4 | 8.35% | 0.65% | 0.853% | 0.55 | 22.37 | 694 h |
| 25 | 78.8 s | 37.1 | 8.78% | 0.69% | 0.925% | 0.34 | 35.58 | 757 h |
| 50 | 137.7 s | 23.1 | 9.06% | 0.72% | 0.973% | 0.22 | 46.94 | 922 h |

For Jade Idol, the chance of a Celestial Extra Giant Crownstripe is about 1 in 219,471. Fossil 24 is a separate guaranteed ×1000 Extra Giant Celestial roll. Hatching without returning to the ranch can raise rolls per hour. At 600 ordinary rolls/hour even the projected biome 50 averages about one ×1000 in 35.5 hours.

#### Expansion through biome 50

The projection reuses the Vault's regular pool and 150% toughness. Each future rank scales income and mill cost by 2.6, damage and HP by 2.8, Speed target and training gain by 1.6. Savings time grows by 3% up to 10 hours for ten plain same-rank incomes. At biome 50, recommended walking speed is 122.09 studs/s, the guardian trails by 1.5 studs/s and full Tailwind reaches 131.09. Training from the prior target takes about 47 min at the prior rank's mill before trail bonuses. Regular deposits take 35 or 52 hits. Future zones are temporary simulation inputs only.

## Authority and saves

The server owns damage, rolls, collection flags, cash, training, purchases, inventory, placement and Rune offers. Validate distances, movement, ownership and cooldowns. Amount stores nonnegative decimal strings for exact cash, income, damage, HP and speed. Addition, subtraction and bounded integer scaling operate on digits. Ratios and logarithms serve display and movement. Profiles upgrades version 1 and 2 records in place, retaining stable IDs and increasing capacity to fit existing residents. DrillSet tracks individual purchases. Older profiles without this field retain all drills through their prior highest unlock. Animal fields 6 and 7 store lawn-relative X and Z. Collection claims and credits share one leased version 3 record. Studio sessions use temporary data. Production uses guarded UpdateAsync writes in Excavation_1. Peak money, speed and playtime rankings merge the top 20 per category every two minutes outside Studio. Physical boards highlight personal scores. Only a matching ranked entry supplies a rank. A dash means unknown. No Robux transactions are enabled.
