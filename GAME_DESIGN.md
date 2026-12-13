# Steal an Egg

Open `Steal an Egg.rbxl` in Roblox Studio. Use the official Studio MCP for changes. The place contains the playable build and curated Library. Local Luau sources mirror the runtime scripts. BuildWorld and BalanceCheck run only in Studio Edit.

## Rescue loop

- Spawn outside your assigned ranch. Cross the red stripe and hold E, click or use the action button within 15 studs. Mining is peaceful. Each fossil has its own weighted loot list.
- Auto repeats valid drill hits. Hatching takes 1.15–1.79 seconds depending on rarity, mutation and giant size. Press Q, gamepad Y or the extra action once during your hatch to reduce its remaining time by 62%. If a fossil and a loose pet are both nearby, E drills and Q picks up. The animal remains available for 35 seconds. Pick it up within ten studs to trigger its biome guardian. A carried animal cannot enter the pack before extraction.
- Run back over the red stripe to secure the animal, record its species and mutation and select it. Press 1 to switch to the drill or 2–9 for up to eight secured animals. Slots also accept touch and mouse input.
- The pack holds 48 animals. Locks prevent sale. Bulk sale also skips selected, Epic or higher, mutated, large, giant and event animals. Press E at your own gate to place the selected animal. Use Ranch at home to pack or swap residents. Confirm a release to exchange a secured animal for three seconds of its base mutated income. The server never automatically replaces residents.
- Eight personal ranches start with three spaces and expand to 4, 5, 6, 8, 10 and 12. Each has a personal treadmill. Stand on the belt for active or idle training. Jump to leave. Pet a nearby resident with the contextual action. Slow Mode retains accumulated speed and restores 18 studs per second.
- The Index tracks 12 animals across six biomes and a limited Starfall guest. Each biome pays once for a first discovery, a designated species and the complete set. Claim in safety. The first placement offers a Rune. Later rescue milestones offer three weighted choices subject to stack caps. Dismissed offers can be reopened in safety.

## World and pursuit

Six consecutive 168-stud zones each start with 15 fossils. Regeneration starts after ten seconds. Simultaneous losses refill at two-second intervals across 28 seconds. Replacement points vary up to five studs per axis within the original zone and avoid walls, other deposits and loose animals. Starfall chooses an eligible biome every 30 minutes per server. Its fossil lasts up to 270 seconds and yields Eclipse.

Each guardian prioritizes the nearest active carrier from its zone. Idle → Alert → Chase → Attack → Recovery → Return. The attack drops the animal where the carrier was caught and applies a brief physical impulse toward safety. The carrier keeps health. The drop has a fresh 35-second lifetime and a four-second reservation. A pickup has 1.35 seconds of grace. A returning guardian can turn back after recovery. Bounce can dislodge a nearby opposing carrier outside safety with an eight-second cooldown and five seconds of target protection.

| Biome | Base income per animal | Recommended speed | Effective walk | Guardian top speed | Reach | Recovery |
| --- | --- | --- | --- | --- | --- | --- |
| Primal Jungle | $3–12/s | 0 | 18 | 16.5 | 5.2 | 3.60 s |
| Freak Valley | $29–175/s | 30 | 23.21 | 22.8 | 5.45 | 3.38 s |
| Plush World | $507–1,470/s | 3,000 | 33 | 32.4 | 5.7 | 3.16 s |
| Cursed Lands | $4,263/s | 30,000 | 38 | 37.4 | 5.95 | 2.94 s |
| Monster Factory | $12,362/s | 300,000 | 43 | 42.4 | 6.2 | 2.72 s |
| Celestial Kingdom | $35,849–103,962/s | 3,000,000 | 48 | 47.4 | 6.45 | 2.50 s |

Small, normal, large and giant sizes have 16%, 75.5%, 8% and 0.5% chances. They yield 90%, 100%, 150% and 260% after mutation, rounded down.

## Economy tuning

`Balance.Phases` uses basis points for geometric multipliers. Start with income 3, damage 5, HP 35, training gain 1 and a nine-second drill target. Apply the destination rank's factors and floor each step. Savings targets retain hundredths of a second.

| Destination ranks | Income | Drill damage | Fossil HP | Treadmill gain | Savings time |
| --- | --- | --- | --- | --- | --- |
| 2–3 | ×2 | ×2.25 | ×2.4 | ×3 | ×1.45 |
| 4–6 | ×2.47 | ×2.45 | ×2.6 | ×3.75 | ×1.42 |
| 7–12 | ×2.9 | ×2.6 | ×2.82 | ×4.5 | ×1.37 |

The next drill price equals current rank income × min(rank, 10) residents × target seconds, rounded down. This ties cost growth to both earning power and target time. CostFactors sets the relative prices of drills, treadmills, ranches and trails at 100%, 54%, 72% and 46%. RanchLevels maps capacity tiers to economy ranks. Trail prices use odd ranks. There are 12 drill and treadmill levels and six trails. Trail bonuses increase training by 12–100% with fractional carryover.

Golden, Crystal, Sakura and Rainbow multiply income by 2, 3, 4 and 6. Base probabilities are 5%, 1.7%, 0.65% and 0.15%. Prism adds eight percentage points to the total per stack and preserves relative weights. Harvest adds 35% income per stack. Bedrock, Overdrive and Fault Line affect damage, drill rate and critical chance. With Bedrock, every fourth valid strike also echoes for 35% additional damage. Tailwind adds three physical speed units per stack. Walk speed uses 18 + 5 × log10((speed + 3) / 3) + Tailwind, capped at 60.

### Reproducible checks

Run `src/BalanceCheck.luau` in Studio Edit against the current modules. The first model measures whole seconds from zero cash with same-rank residents. The other columns scale that aggregate income and floor it before calculating whole seconds. No travel or other purchases enter this model.

| Next drill | Price | Standard | 65% | ×2.4 | Current fossil hits |
| --- | --- | --- | --- | --- | --- |
| 2 | 27 | 9 | 27 | 4 | 7 |
| 3 | 156 | 13 | 23 | 6 | 8 |
| 4 | 681 | 19 | 30 | 8 | 9 |
| 5 | 3,115 | 27 | 42 | 12 | 9 |
| 6 | 13,539 | 39 | 59 | 16 | 10 |
| 7 | 56,857 | 55 | 84 | 23 | 11 |
| 8 | 263,264 | 75 | 115 | 31 | 12 |
| 9 | 1,195,051 | 102 | 157 | 43 | 12 |
| 10 | 5,341,070 | 140 | 215 | 59 | 13 |
| 11 | 23,575,570 | 191 | 294 | 80 | 15 |
| 12 | 93,662,682 | 262 | 402 | 109 | 16 |
| Total seconds | | 932 | 1,448 | 391 | |

The route model uses the previous plaza travel approximation and unaccelerated hatches. It carries cash forward, replaces weaker residents, claims available rewards, expands ranch capacity, upgrades the treadmill between drill ranks and equips two trails. It includes a round trip to a representative depth, ideal drill cadence, hatching, two seconds of handling and training to biome recommendations. It assumes successful escapes and specific attainable drops. It excludes contention, unlucky rolls, menu delays and failed trips.

| Route | Drill 2 | Drill 7 | Drill 12 | Trips |
| --- | --- | --- | --- | --- |
| Same-rank excavation | 15 s | 657 s | 2,641 s | 46 |
| Two ranks ahead with ×2.4 income | 24 s | 256 s | 868 s | 12 |

These are deterministic tuning scenarios. Measure live median and upper-quartile time between purchases before changing the phase coefficients. The check asserts increasing baseline savings targets and a last drill beyond 300 seconds in the accelerated scenarios.

## Authority and saves

The server owns damage, rolls, collection flags, cash, training, purchases, inventory, placement and Rune offers. Validate distances, movement, ownership and cooldowns. Amount stores nonnegative decimal strings for exact cash, income, damage, HP and speed. Addition, subtraction and bounded integer scaling operate on digits. Ratios and logarithms serve display and movement. Profiles upgrades version 1 and 2 records in place, retaining stable IDs and increasing capacity to fit existing residents. Collection claims and credits share one leased version 3 record. Studio sessions use temporary data. Production uses guarded UpdateAsync writes in Excavation_1. Peak money, speed and playtime rankings merge the top 20 per category every two minutes outside Studio. No Robux transactions are enabled.