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
- The Index tracks 22 animals across eleven biomes and a limited Starfall guest. Each biome pays once for a first discovery, a designated species and the complete set. Rewards combine cash and 10%, 15% or 25% of the next biome's recommended speed, floored with a minimum of one. The final biome uses its own recommendation. Existing claims remain spent. Menus open in the field. Secure a wild catch before changing inventory or claiming rewards. The first placement offers a Rune. Later rescue milestones offer three weighted choices subject to stack caps. Reopen dismissed offers with empty hands.
- Visit the drill and trail stalls by the red line. Buy any affordable drill and equip owned drills for free. Trail unlocks remain sequential. Slow Mode, Index, Ranch and the inactive Premium preview stay on the HUD.

### World and pursuit

Eleven consecutive 168-stud zones each start with nine fossils. Sites are scattered with 24 studs of clearance within each biome. Jungle sites are at least 50 studs from the red line. A beginner fossil stays in rotation near the approach. Guardians start nearer the return path. Regeneration starts after 15 seconds and staggers simultaneous losses at four-second intervals. Starfall chooses an eligible biome every 30 minutes per server. Its fossil lasts up to 270 seconds and yields Eclipse.

Each guardian prioritizes the nearest active carrier from its zone. Idle → Alert → Chase → Attack → Recovery → Return. The attack drops the animal where the carrier was caught and applies a brief physical impulse toward safety. The carrier keeps health. The drop has a fresh 35-second lifetime and a four-second reservation. A pickup has 1.35 seconds of grace. A returning guardian can turn back after recovery. Bounce can dislodge a nearby opposing carrier outside safety with an eight-second cooldown and five seconds of target protection.

| Biome | Base income per animal | Recommended speed | Effective walk | Guardian top speed | Reach | Recovery |
| --- | --- | --- | --- | --- | --- | --- |
| Primal Jungle | $4–16/s | 0 | 18 | 16.5 | 5.2 | 3.60 s |
| Freak Valley | $42–253/s | 30 | 30.36 | 29.96 | 5.45 | 3.38 s |
| Plush World | $507–1,470/s | 400 | 39.21 | 37.57 | 5.7 | 3.16 s |
| Cursed Lands | $4,263/s | 3,000 | 45.81 | 44.61 | 5.95 | 2.94 s |
| Monster Factory | $12,362/s | 24,000 | 52.59 | 51.48 | 6.2 | 2.72 s |
| Celestial Kingdom | $35,849–103,962/s | 216,000 | 59.75 | 58.46 | 6.45 | 2.50 s |
| Sunbaked Savanna | $322,282/s | 1.8M | 66.66 | 65.37 | 6.7 | 2.30 s |
| Frostpine Hollow | $999,074/s | 15M | 73.56 | 72.27 | 6.95 | 2.12 s |
| Marble Sanctum | $3,097,129/s | 125M | 80.47 | 79.17 | 7.2 | 1.96 s |
| Neon Circuit | $9,601,099/s | 1B | 87.24 | 86.03 | 7.45 | 1.82 s |
| Gilded Vault | $29,763,406/s | 8B | 94.02 | 92.89 | 7.7 | 1.70 s |

Guardian speeds include the training curve adjustment at each biome recommendation. Acceleration scales proportionally. Only the current target hears the chase loop.

| Egg | Spawn | Scale | Size-roll luck factor |
| --- | --- | --- | --- |
| Small | 25% | 0.7 | ×0.5 |
| Normal | 60% | 1 | ×1 |
| Large | 15% | 1.5 | ×2.5 |

Sizes (persistent IDs): Normal 1.0 (100% income), Big 1.6 (150%), Large 2.6 (200%), Huge 4.8 (300%), Giant 9.5 (450%), Titanic 12 (600%), Extra Giant 15 (800%). Footprints are capped at ×5; pickup reach grows with size and is measured on the ground. Ranch footprints grow by 42% of the extra scale so towering pets overlap the fence; carried pets cap at 2.2. Legacy Small (ID 1, 90%) is no longer rolled. Base size weights 84/12/3/0.8/0.2/0.07/0.025 use exponents 0/0.2/0.4/0.6/0.85/0.95/1.05 on luck adjusted for shell size. Raw ×256 guarantees Large or better and ×1000 guarantees Giant or better.

### Economy tuning

`Balance.Phases` uses basis points for geometric multipliers. Start with income 3, damage 5, HP 35, training gain 2 and a nine-second drill target. Apply the destination rank's factors and floor each step. Savings targets retain hundredths of a second.

| Destination ranks | Income | Drill damage | Fossil HP | Treadmill gain | Savings time |
| --- | --- | --- | --- | --- | --- |
| 2–3 | ×2 | ×2.25 | ×2.4 | ×2 | ×1.45 |
| 4–6 | ×2.47 | ×2.45 | ×2.6 | ×2.25 | ×1.42 |
| 7–12 | ×2.9 | ×2.6 | ×2.82 | ×2.5 | ×1.37 |
| 13–17 | ×3.1 | ×2.7 | ×2.95 | ×3.1 | ×1.32 |

The next drill price equals current rank income × min(rank, 10) residents × target seconds, rounded down. This ties cost growth to both earning power and target time. CostFactors sets the relative prices of drills, treadmills, ranches and trails at 100%, 54%, 72% and 46%. RanchLevels maps capacity tiers to economy ranks. Trail prices use odd ranks. There are 17 drill and treadmill levels and six trails. The drill shop shows drills 11–17 as Mythic. Trail bonuses increase training by 12–100% with fractional carryover.

Primal Jungle uses 76% rank HP and 135% income. Freak Valley uses 115% HP and 145% income. The first six Index milestones award $20, $156, $681, $934, $4,874 and $23,879. Later biome milestones pay at least 30%, 36% and 42% of the reference drill prices in Balance. Claim keys and speed bonuses are unchanged.

The server selects the creature before the timed reveal. One luck tier per egg drives species, size and mutation. Tiers are geometric: ×1, 2, 4, 8, 16, 32, 64, 128, 256, 512 and 1000, with base weights 25.2%, 26%, 20%, 13%, 7.5%, 4.5%, 2.2%, 1%, 0.4%, 0.15% and 0.05% in the first biome. Each later biome multiplies tier n by (1 + 0.06 × (biome − 1))^(n − 1) and renormalizes, so every biome raises all luck. Each entry at the highest rarity in its deposit receives weight k^1.5. Other entries keep weight one until ×64, when their weight becomes zero. Preserve duplicate entries.

Mutation chance uses kp/(1−p+kp) with p = 6% plus eight points per Prism stack. A Common at ×8 or higher always mutates, and every egg at ×64 or higher mutates. Mutations (persistent IDs, income): Golden ×2, Frozen ×2.5, Crystal ×3, Infernal ×3.5, Sakura ×4, Shadow ×5, Rainbow ×6, Celestial ×8, with base weights 500, 300, 170, 110, 65, 35, 15 and 5 tilted by luck^0 … luck^0.84 in that order. ×128 guarantees Crystal or better, ×512 Sakura or better, ×1000 Rainbow or Celestial. See the conditional income estimates below.

The counter floats above the egg (slid down when the top leaves the screen) and climbs tier by tier. From ×8 the egg rattles and the camera shakes through Humanoid.CameraOffset; from ×64 the shell strobes rainbow and the screen strobes; every step fires a shockwave ring, and high rolls end in chained explosions. From ×128 the hatch uses the full jackpot treatment (boosted shake, strobe and blasts, jackpot slot and coin sounds); ×1000 adds a grand finale with a light pillar, particle fountain, twelve fireworks, gold rain and a JACKPOT banner. Hatch audio layers licensed slot-machine ticks, an ascending run, a riser before big breaks, a double crack and a win fanfare. It also triggers with flashes, confetti, FOV kicks and rising cues; ×8, ×32, ×128, ×512 and ×1000 show LUCKY, SUPER LUCKY, MEGA LUCK, ULTRA LUCK and JACKPOT banners. A hatch lasts 4 s plus 0.42 s per step above ×8. After the break, notable sizes and mutations show their own banners. Intermediate numbers have no effect on loot. Gilded Vault holds one Jackpot Egg (fossil 24, large shell, 400% HP) that always rolls ×1000 and hatches an Extra Giant Celestial of the top rarity; it respawns as a Jackpot Egg.

Harvest adds 35% income per stack. Bedrock, Overdrive and Fault Line affect damage, drill rate and critical chance. With Bedrock, every fourth valid strike also echoes for 35% additional damage. Tailwind adds three physical speed units per stack. Walk speed uses 18 + 4 × speed / (speed + 6) + 7.5 × log10((speed + 2) / 2) + Tailwind, capped at 100. The run animation plays at clamp(1.12 + 0.031 × (walk − 18), 1.12, 3.2), scaled by partial input in the field and at least 1.18 on the treadmill.

#### Reproducible checks

Run `src/BalanceCheck.luau` in Studio Edit against the current modules. The first model measures whole seconds from zero cash with same-rank residents. The other columns scale that aggregate income and floor it before calculating whole seconds. No travel or other purchases enter this model.

| Next drill | Price | Standard | 65% | ×2.4 | Current fossil hits |
| --- | --- | --- | --- | --- | --- |
| 2 | 27 | 9 | 27 | 4 | 6 |
| 3 | 156 | 13 | 23 | 6 | 6 |
| 4 | 681 | 19 | 30 | 8 | 7 |
| 5 | 3,115 | 27 | 42 | 12 | 11 |
| 6 | 13,539 | 39 | 59 | 16 | 11 |
| 7 | 56,857 | 55 | 84 | 23 | 12 |
| 8 | 263,264 | 75 | 115 | 31 | 12 |
| 9 | 1,195,051 | 102 | 157 | 43 | 12 |
| 10 | 5,341,070 | 140 | 215 | 59 | 13 |
| 11 | 23,575,570 | 191 | 294 | 80 | 15 |
| 12 | 93,662,682 | 262 | 402 | 109 | 16 |
| Total seconds | | 932 | 1,448 | 391 | |

Drills 13–17 cost 372M, 1.52B, 6.23B, 25.5B and 104B. Their standard same-rank paybacks are 358, 473, 624, 824 and 1,087 seconds. The sequential route now reaches drill 17 in about 7,826 simulated seconds. BalanceCheck looks up the first regular deposit of each rank instead of assuming fossil ID equals rank.

BalanceCheck assumes sequential upgrades, 89 studs of safe travel per leg, four-second hatches and Index speed awards. It carries cash forward, replaces weaker residents, claims available rewards, expands ranch capacity, upgrades the treadmill between drill ranks and equips two trails. It includes a round trip to a representative depth, ideal drill cadence, hatching, two seconds of handling and training to biome recommendations. It assumes successful escapes and specific attainable drops. It excludes contention, unlucky rolls, menu delays and failed trips.

| Route | Drill 2 | Drill 7 | Drill 12 | Trips |
| --- | --- | --- | --- | --- |
| Same-rank excavation | 25 s | 557 s | 2,429 s | 38 |
| Two ranks ahead with ×2.4 income | 31 s | 300 s | 758 s | 11 |

From the previous milestone, levels 1, 3, 5, 7 and 9 train to 30, 400, 3,000, 24,000 and 216,000 in 15, 47, 65, 94 and 137 seconds without trails or claims. SpeedAwards tracks celebrations by stable biome ID. Profiles credit existing milestones silently on load.

These are deterministic tuning scenarios. Measure live median and upper-quartile time between purchases before changing the phase coefficients. The check asserts increasing baseline savings targets and a last drill beyond 300 seconds in the accelerated scenarios.

### Expansion stress test through biome 50

BalanceCheck projects one rank per new biome, the final economy phase, ×8 recommended training points and +4.6 raw guardian speed per biome. No future content ships. Round trips use the biome midpoint and 89 safe studs each way at recommended speed. Lead is player speed minus guardian top speed. A negative lead does not predict every catch.

| Biome | Round trip | Lead | Regular ×1000 | Mutated | Giant or larger | Mutation income | Size income | Combined income |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 19.2 s | +1.50 | 0.05% | 23.6% | 1.8% | ×1.53 | ×1.24 | ×2.06 |
| 11 | 39.4 s | +1.13 | 1.51% | 51.7% | 8.8% | ×2.51 | ×1.66 | ×5.21 |
| 25 | 84.1 s | −0.05 | 11.11% | 83.5% | 29.9% | ×4.12 | ×2.78 | ×13.65 |
| 50 | 168.1 s | −2.17 | 33.91% | 97.6% | 58.6% | ×5.47 | ×4.15 | ×24.42 |

Luck probabilities are exact before rounding. Trait estimates use 4,096 seeded draws per luck tier and shell size, weighted by spawn share, for a non-Common pet without Prism or a guaranteed jackpot. Combined income accounts for shared luck before averaging and excludes integer rounding. The maximum is ×64. At biome 50, 94.5% of rolls reach ×64 or higher, excluding lower rarities in mixed pools.

The 100 stud/s cap binds at biome 12, or 11 with full Tailwind. Raising the target from 49 to 50 at the previous mill rate would take about 3.94 × 10¹⁹ seconds without bonuses, with no speed gain. Rank 56 takes 815 baseline hits. Its next price would require 20,078 hours at ten plain resident rates or about 822 hours at the mean combined rate. These are isolated savings times without claims, purchases or selection of the best pets. The old bounded price multiplier overflowed at rank 41. Digit arithmetic preserves every current price.

**Proposals for review only.** For biomes 12 onward, test a minimum one stud/s escape lead and training goals tied to attainable mill gains. Test shorter outbound trips from checkpoints, with the full escape intact. Set new drill prices from measured earning rates and target upgrade intervals. Flatten HP growth relative to damage and taper the luck boost to keep rare rolls distinct. Keep existing IDs and biome 1–11 tuning.

## Authority and saves

The server owns damage, rolls, collection flags, cash, training, purchases, inventory, placement and Rune offers. Validate distances, movement, ownership and cooldowns. Amount stores nonnegative decimal strings for exact cash, income, damage, HP and speed. Addition, subtraction and bounded integer scaling operate on digits. Ratios and logarithms serve display and movement. Profiles upgrades version 1 and 2 records in place, retaining stable IDs and increasing capacity to fit existing residents. DrillSet tracks individual purchases. Older profiles without this field retain all drills through their prior highest unlock. Animal fields 6 and 7 store lawn-relative X and Z. Collection claims and credits share one leased version 3 record. Studio sessions use temporary data. Production uses guarded UpdateAsync writes in Excavation_1. Peak money, speed and playtime rankings merge the top 20 per category every two minutes outside Studio. Physical boards highlight personal scores. Only a matching ranked entry supplies a rank. A dash means unknown. No Robux transactions are enabled.
