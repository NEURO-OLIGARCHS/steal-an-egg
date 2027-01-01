# Steal an Egg

Open `Steal an Egg.rbxl` in Roblox Studio. Use the official Studio MCP for changes. The place contains the playable build and curated Library. Local Luau sources mirror the runtime scripts. BuildWorld and BalanceCheck run only in Studio Edit.

## Developer-approved target for the egg update

Aim for approximately **4 seconds** from shell break to visible creature without acceleration. Game Feel 02 shows this sequence around 02:29.5–02:33.5. Preserve anticipation and free camera control throughout the fixed sequence.

## Current implementation

The mechanics and numbers below describe the current build and simulation assumptions. Approval of a design target does not imply approval of the current implementation.

### Rescue loop

- Spawn outside your assigned ranch. Cross the red stripe and hold E, click or use the action button within 15 studs. Mining is peaceful. Each fossil has its own weighted loot list.
- The drill shop enables purchases at the displayed cash price, regardless of earlier tiers. Auto repeats valid drill hits. The server fixes luck at spawn and rolls the pet when the egg breaks. Hatching takes four seconds through ×8, then adds 0.42 s per doubling of luck, continuously up to 6.51 s at ×500. Only the charged hold extends. Pickup stays locked for everyone during the 1.75 s rise, hover and landing. A full 35-second countdown starts on landing. The English label shows an hourglass, time remaining, rarity and green income per second. Ranch labels omit the timer. If a fossil and a loose pet are both nearby, E drills and Q picks up. Pick up within ten studs, with extra reach for oversized pets, to trigger the biome guardian. A carried animal cannot enter the pack before extraction.
- Run back over the red stripe to secure the animal, record its species and mutation and select it. Press 1 to switch to the drill or 2–9 for up to eight secured animals. Slots also accept touch and mouse input.
- The pack holds 48 animals. Locks prevent sale. Bulk sale also skips selected, Epic or higher, mutated, Big or larger and event-tagged animals. Cogpup (ID 90) retains its former Epic sale protection. Open Ranch anywhere for Placed and Pack. Use the front of your Ranch and Treadmill signs to buy upgrades. Select Place in Pack, then click or tap a spot on your own lawn. Pets can share a spot while the ranch has free slots. Gamepads keep facing-based placement through the action button. Remove returns a resident to the pack. Swap exchanges it with the selected animal. Equip Best fills capacity by income without selling. Confirm sales for three seconds of base mutated income.
- The 392 × 280 plaza has six 68 × 58 ranches in two rows at x = −118, 0 and 118. Ranches start with three spaces and expand to 4, 5, 6, 8, 10 and 12. Placement uses half-stud offsets and size-dependent radii inside the fence. Add 0.35 studs between footprints. The preview can snap up to three studs from the aim point. Saved positions remain home anchors. Server-planned walks, social pauses and local idle poses leave those anchors unchanged. Each ranch has an exterior personal treadmill. Enter anywhere on the belt for automatic alignment and idle training. Speed progress slides in during training. Jump or release movement and walk away to leave. Stopping on the belt resumes training. Pet a nearby resident with the contextual action. Slow Mode retains accumulated speed and restores 18 studs per second.
- The Index pays one cash and Speed reward per discovered species (96 total). Existing species claims stay spent. Menus open in the field. Secure a wild catch before changing inventory or claiming rewards.
- Visit the drill and trail stalls by the red line. Buy any affordable drill and equip owned drills for free. Trails follow the same rule. TrailSet stores individual purchases. Slow Mode, Index, Ranch and the inactive Premium preview stay on the HUD.

### World and pursuit

At 40Qa Speed, field movement reaches 483.63 studs/s. The cap at 200Qa is 515.95 studs/s, matching Studio F4 at 200. The plaza caps at 91.91 studs/s.

Twelve consecutive zones span 5,060 studs, growing from 182 to 704 with larger increases in later biomes. They start with 9–31 fossils each (223 total), with luck rolled independently at spawn. Sites are scattered with 24 studs of clearance within each biome. Jungle sites are at least 65.47 studs from the red line. A beginner fossil stays in rotation near the approach. Guardians start nearer the return path. Regeneration starts after 15 seconds and staggers simultaneous losses at four-second intervals.

Each guardian prioritizes the nearest active carrier from its zone. Idle → Alert → Chase → Attack → Return. The attack drops the animal where the carrier was caught and applies a brief physical impulse toward safety. The carrier keeps health. The drop has a fresh 35-second lifetime and a four-second reservation. Every pickup locks voluntary dropping for 3 seconds. Pickup grants no immunity. Voluntarily dropped animals retain chase speed and skip the next alert on recovery. Contact locks the carried animal during the 0.10 s wind-up. The guardian returns immediately after impact and can target another active carrier.

| Biome | Base income per animal | Recommended speed | Base walk | Base guardian speed | Reach | Recovery |
| --- | --- | --- | --- | --- | --- | --- |
| Primal Jungle | $2–150/s | 5 | 24.35 | 17.14 | 5.2 | 3.60 s |
| Oasis | $70–2.5K/s | 30 | 32.01 | 30.49 | 5.45 | 3.38 s |
| Plush World | $2K–20K/s | 1K | 49.25 | 46.90 | 5.7 | 3.16 s |
| Cursed Lands | $44K–198K/s | 100K | 77.21 | 73.53 | 5.95 | 2.94 s |
| Monster Factory | $1M–4.5M/s | 5M | 106.12 | 101.07 | 6.2 | 2.72 s |
| Celestial Kingdom | $20M–90M/s | 200M | 137.74 | 131.19 | 6.45 | 2.50 s |
| Sunbaked Savanna | $400M–1.8B/s | 6B | 170.65 | 162.52 | 6.7 | 2.30 s |
| Frostpine Hollow | $7B–31.5B/s | 180B | 207.15 | 197.28 | 6.95 | 2.12 s |
| Marble Sanctum | $110B–495B/s | 5T | 246.29 | 234.56 | 7.2 | 1.96 s |
| Neon Circuit | $1.8T–8.1T/s | 120T | 286.93 | 273.27 | 7.45 | 1.82 s |
| Gilded Vault | $26T–165T/s | 2.4Qa | 328.11 | 312.48 | 7.7 | 1.70 s |
| Volcanic Ascent | $350T–3Qa/s | 40Qa | 369.32 | 351.73 | 7.7 | 1.70 s |

The table uses base speeds. The server multiplies player WalkSpeed by 220/168 beyond the red line and applies the plaza slowdown on return. Guardian steering, acceleration, lead and return use the original course units, mapping longitudinal movement back into world space. Capture reach stays in physical studs. Only the current target hears the chase loop.

Oasis uses a separate roll for its two equally likely designs. Normal has 85% probability, 1,250 HP and size factor ×0.75. Large has 15% probability, 1,950 HP and size factor ×2 with a higher-tier loot pool. Other biomes retain the defaults below.

| Egg | Spawn | Scale | Size-roll luck factor |
| --- | --- | --- | --- |
| Small | 0% | 0.7 | ×0.5 |
| Normal | 85% | 1 | ×0.9 |
| Large | 15% | 1.5 | ×2.5 |

Persistent sizes include Normal 1.0 (100% income), Big 1.6 (153%), Large 2.6 (197%), Huge 4.8 (270%), Giant 9.5 (414%), Titanic 12 (414%), Extra Giant 15 (414%). Footprints are capped at ×5. Pickup reach grows with size and is measured on the ground. Ranch footprints grow by 42% of the extra scale so towering pets overlap the fence. Carried pets cap at 2.2. Legacy Small (ID 1, 90%) is no longer rolled. Base size weights 84/12/3/0.8/0.2/0.07/0.025 use exponents 0/0.38/0.65/0.9/1.15/1.28/1.42 on max(1, f) + f × (luck^1.15 − 1), where f is the shell factor. Big and larger weights scale from 25% in biome 1 to 100% in biome 11. All seven active sizes remain possible from ×1 through ×500.

### Economy tuning

Balance sets per-species income, deposit weights, claim bases, drill and mill ranks, Trails and ranch prices. Both claim amounts increase geometrically between the lowest and highest rarity in each biome. The local maximum pays ×16 in Jungle, ×32 in Oasis, ×4 in Vault and Volcano and ×2 elsewhere. Claims fund early purchases and reduce training time. Trails multiply the current mill gain. Mill 17 with Meteor gives 120T Speed/s. Training from 40Qa to 200Qa at this rate takes 1,334 seconds. At ×4M on Mill 15 the same interval takes 4 h 27 min. Income and training require an online session.

Natural luck runs from ×1.00 to ×500.00. The server draws an integer ticket from one million. For biome b, let g = 1 + 0.28 × (b − 1)/(b + 10) and r be natural replacements per minute. Each row gives the cumulative number of tickets at or above the threshold, rounded to the nearest integer.

| Luck | ≥×1 | ≥×2 | ≥×4 | ≥×25 | ≥×50 | ×500 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Tickets | 1,000,000 | 296,975 × g | 106,975 × g² | 1,000,000/(3.5 × r) | 1,000,000/(62.5 × r) | 20 |

For six active players in one biome, r = 60 × min(9/15, 8/32, 6/cycleSeconds). A cycle includes travel to the biome midpoint and back at recommended Speed, drilling at the top local rank averaged across deposits and egg sizes, four seconds to hatch, 1.75 seconds to land and six seconds of overhead. The check recomputes the rate with the mean hatch time. Deposits only refill after a break. Idle servers do not reroll luck on a timer.

Within each band, monotone cubic interpolation maps the negative logarithm of the cumulative probability to log luck. Round down to hundredths and stop one hundredth below the next threshold. Only the top 20 tickets give ×500, exactly 0.002% in every biome. Each rarity step multiplies relative species weight by the square root of luck. Normalize once within the deposit. All listed species keep positive weight.

For mutation chance, let p be 4%. Multiply base odds by luck^0.9, convert back to probability q and use p + (0.92 − p) × (q − p)/(1 − p) through ×500. This preserves p at ×1.00 and approaches a 92% ceiling. Mutation income multipliers in order are Golden ×2.5, Frozen ×1.2, Crystal ×1.8, Infernal ×2.1, Sakura ×2.3, Shadow ×3, Rainbow ×3.5 and Celestial ×4. The base weights are 500, 300, 170, 110, 65, 35, 15 and 5, with luck exponents rising by 0.17 from 0 to 1.19. Even at ×500 an unmutated roll is possible.

From ×25, nearby eggs appear with a ring, flash, particles and a short sound. The rainbow aura grows in intensity with log luck through ×500. The clover counter starts at 1.00x and counts up to the fixed value. Milestones play ticks and show colored rings and tier labels. At ×500, a short beam, a fountain of sparks and fireworks frame the reveal. Intermediate values have no effect on loot. The shell bursts and the pet rises against rarity-colored rays, hangs in the air, then settles into a ring of dust. From Mythical through Prismatic the rarity text shimmers left to right with increasing intensity. Divine is red and Celestial blends blue and purple. Drop odds stay hidden. The permanent Vault Jackpot Egg is retired and ID 24 remains reserved.

For t = min(1, log10((Speed + 2)/2) / 17), course speed is 18 + 4 × Speed/(Speed + 6) + 372t(0.36 + 0.64t). The field multiplies this by 220/168. Plaza speed is 18 + delta/(1 + delta/92), where delta is course speed minus 18. The run animation plays at clamp(1.12 + 0.031 × (walk − 18), 1.12, 3.2), scaled by partial input in the field and at least 1.18 on the treadmill.

#### Reproducible checks

BalanceCheck uses seeds 3547–3562. The median first drill purchase takes 29 s and Oasis readiness takes 123 s. The last drill and 40Qa Speed take 7 h 33 min including 3 h 17 min of training. Limiting successful outings to six per rank and waiting for cash takes 13 h 06 min. These estimates assume immediate claims, simulated escape failures and the shopping route in BalanceCheck. Monitor live time to each biome, skipped purchases and cash after rare catches.

Natural target waits with six active players are 3.5 minutes for ×25+ and 62.5 minutes for ×50+. Scheduled eggs are separate.

For the Raptor deposit, expected pet income without Prism averages $14.07/s across natural rolls. The same calculation gives $9.53/s at ×1, $52.14/s at ×25, $106.87/s at ×50, $227.53/s at ×100, $545.15/s at ×250 and $882.74/s at ×500. These are averages across species, mutations and egg and pet sizes.

Every 30 minutes one ×50 and one ×100 egg spawn in two distinct random biomes. The entrance sign counts down to replacement. All timed gameplay events share one three-minute slot every quarter hour.

## Authority and saves

The server owns damage, rolls, collection flags, cash, training, purchases, inventory, and placement. Validate distances, movement, ownership and cooldowns. Amount stores nonnegative decimal strings for exact cash, income, damage, HP and speed. Addition, subtraction and bounded integer scaling operate on digits. Ratios and logarithms serve display and movement. Profiles upgrades version 1 and 2 records in place, retaining stable IDs and increasing capacity to fit existing residents. DrillSet tracks individual purchases. Older profiles without this field retain all drills through their prior highest unlock. Animal fields 6 and 7 store lawn-relative X and Z. Optional field 8 retains the pre-hatch species chance for that deposit. Older records can omit it. The 96 active species retain their IDs and claim keys. Collection claims and credits share one leased version 3 record. Studio sessions use temporary data. Production uses guarded UpdateAsync writes in Excavation_1. Peak money, speed and playtime rankings merge the top 20 per category every two minutes outside Studio. Physical boards highlight personal scores. Only a matching ranked entry supplies a rank. A dash means unknown. No Robux transactions are enabled.
