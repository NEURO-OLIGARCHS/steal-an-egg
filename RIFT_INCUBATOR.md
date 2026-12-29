# RIFT INCUBATOR — STEAL AN EGG
## MASTER IMPLEMENTATION PROMPT

Implement the Rift Incubator update in the existing game. Follow the attached visual references closely. Prioritize exceptional visual quality, satisfying animations, player retention, economic balance and mobile performance.

Preserve all working systems, existing Secret Pets, Medusa, anomaly eggs, player data and the current approximately 7-hour progression.

## 1. RIFT INCUBATOR

Build a recognizable physical landmark in the hub:

- Dark stone-and-metal platform.
- Large violet dimensional rift behind a floating egg.
- Animated dimensional rings.
- Levitating rocks and flowing energy.
- Clear, visually integrated Open Egg button.

Match the approved reference closely in geometry, materials, proportions, colors and composition.

The portal, egg, rings and rocks must have subtle, continuous idle motion. During hatching, amplify their animation, lighting and VFX.

The incubator must feel like a mysterious dimensional artifact, not a casino machine. Never use casino reels, betting, fake near-misses or gambling presentation.

Add a compact Odds button or sign beside the incubator. The interface must display:

- Available hatch capsules.
- Initial free opening progress (0/3).
- Regular capsule delivery progress (0/10) after the free opening.
- Free opening availability.
- Every reward's actual numerical probability.

The incubator must be visible from the beginning of the game. Players must be able to inspect the available rewards and their odds before unlocking their first opening.

Use the existing UI style, mobile-friendly controls and English source text compatible with Roblox localization.

## 2. EARNING AND OPENING

- One free opening per account, available after the first three successful animal deliveries and completion of the existing main tutorial.
- Display initial delivery progress from 0/3 to 3/3.
- Once both requirements are completed, display a notification: "Your free Rift Egg is ready!" and provide a clear visual guide toward the incubator.
- Do not interrupt or modify the existing main tutorial.
- After the free opening is used, every 10 qualifying successful deliveries earn one stackable hatch capsule.
- Only deliveries from the highest biome currently accessible based on the player's Speed qualify toward regular hatch capsules.
- Recalculate eligibility immediately when the next biome unlocks.
- Each newly rescued animal counts exactly once upon its first successful delivery.
- Dropping, re-picking, moving owned animals or duplicate requests must never increase capsule progress twice.
- Bind each earned capsule to the eligible biome at the moment it was earned, preventing stockpiled low-tier capsules from granting high-tier rewards.
- No daily limit. Legitimate active players can continue earning capsules.
- No paid tickets or Robux purchases in this phase.

Validate qualifying deliveries, capsule counts and reward rolls on the server. Persist initial delivery progress, regular delivery progress, capsule biome information, free claim status, inventory and rewards.

Prevent duplicate claims, exploits and reward loss on disconnect, animation skip or interrupted hatching. Rewards must be granted independently of cinematic completion.

## 3. REWARD POOL

Use the following approved probabilities, totaling exactly 100%:

| Reward | Probability |
|---|---:|
| Glow Fox | 30% |
| Rift Turtle | 18% |
| Rift Gorilla | 5% |
| Rift Leviathan | 1.5% |
| Eclipse Dragon | 0.5% |
| Random existing mutation | 25% |
| Temporary boost | 15% |
| Exclusive Rift Mutation | 5% |

Eclipse Dragon must retain its 1 in 200 probability.

Use the existing relative rarity distribution for regular mutations. Display individual final reward probabilities, not misleading category-only odds.

Reuse an existing small temporary boost. Do not introduce a new currency, economy or unnecessary progression system.

## 4. FIVE APPROVED RIFT PETS

Create five premium, original, expressive Roblox models closely matching the attached references.

All five pets must have distinctive silhouettes, recognizable personalities and a consistent dark-violet dimensional theme. They should feel special and powerful without becoming visually cluttered.

Avoid generic low-poly models, simple recolors and excessive particle effects used to compensate for weak geometry.

### Glow Fox — 30%

An adorable dark-purple fox with two large violet crystal tails, luminous expressive eyes and a clear recognizable silhouette.

Make it charming, collectible and visually polished despite being the most common Rift Pet.

### Rift Turtle — 18%

A chunky turtle with a glowing dimensional portal embedded in its shell, expressive face and substantial proportions.

The portal must feel like an integrated part of the creature, not a flat decorative texture.

### Rift Gorilla — 5%

A MASSIVE, powerful gorilla with split obsidian forearms, enormous purple crystal fists, a distinctive glowing chest core and bold proportions.

It must look exceptionally powerful and imposing without overshadowing Eclipse Dragon.

### Rift Leviathan — 1.5%

A beautiful floating cosmic whale/manta creature with a deep violet body, glowing dimensional patterns, elegant broad fins and a distinctive silhouette.

Use smooth, graceful floating motion and controlled energy effects.

### Eclipse Dragon — 0.5%

The flagship and rarest Rift Pet.

Closely recreate the approved dark dragon reference:

- Enormous black-purple wings.
- Formidable obsidian body.
- Glowing violet eyes.
- Dimensional cracks across its body.
- A visibly floating rift moon above and behind its head that follows the creature.

Make it majestic, powerful and recognizable from a distance. It must clearly surpass every other Rift Pet in visual presence.

Create an ORIGINAL character with an Ender-like atmosphere, not a copied Minecraft model.

The dragon's wings, body and floating moon must have coordinated animations.

Stage 1 art direction updates

- Keep four distinct powerful legs, a long angular head and jaw, a tall neck, a strong chest, a long tail and huge wings with articulated shoulder, elbow and wrist motion.
- Keep the floating moon as a separate non-colliding dark 3D sphere. Preserve its position and gentle vertical hover. Animate the violet currents, ripples and soft pulses in a seamless loop around the fixed rim. No orbit, rigid corona spin or flashes.
- Include occasional cosmetic violet fire breath with anticipation, neck movement and an opening jaw. Limit distant and reduced effects.

### Collection and presentation

Add a separate Rift Pets collection to the existing Index.

Use clear labels:

- RIFT EXCLUSIVE
- Pet name
- Actual hatch odds
- Income/s

Eclipse Dragon must have a distinctive eclipse-themed label.

Integrate one-time Index rewards, existing discovery notifications and the unclaimed rewards counter. Keep rewards conservatively balanced, especially Speed rewards.

Preserve readable UI and avoid persistent costly label animations.

No insects. No generic recolors.

## 5. ECONOMIC BALANCE

Use these initial base-income multipliers relative to the strongest ordinary animal in the corresponding biome:

| Pet | Base-income multiplier |
|---|---:|
| Glow Fox | ×0.8 |
| Rift Turtle | ×1.2 |
| Rift Gorilla | ×1.8 |
| Rift Leviathan | ×2.5 |
| Eclipse Dragon | ×3 |

Ordinary Rift Pets receive their base income according to the biome associated with the consumed capsule. Their income remains fixed after unlocking subsequent biomes.

The free opening uses the player's highest unlocked biome when the free opening is earned.

Eclipse Dragon alone dynamically scales with progression up to the Secret-level base income of the highest unlocked biome.

Only one equipped Eclipse Dragon receives dynamic scaling. Additional dragons retain their original base income determined when hatched.

Preserve the existing hierarchy:

- Ordinary biome Secret Pets: ×3.
- Medusa: ×4.5.
- Medusa remains the most valuable and prestigious creature in the game.

Preserve existing anomaly eggs, Secret drop rates and natural mutation mechanics.

Validate:

- Actual qualifying deliveries per hour.
- Expected time to obtain every Rift Pet.
- Economic impact of the first free opening.
- High-speed farming and potential exploits.
- Mutation and size combinations.
- Dynamic Eclipse Dragon scaling.
- Multiple equipped Eclipse Dragons.
- Impact on the existing approximately 7-hour progression.

Compare equivalent mutation and size combinations when evaluating Medusa against Rift Pets.

Keep existing size and mutation rules. Cap display scale in ranch showcases without changing actual stats.

Treat the specified multipliers as approved initial values. If simulations reveal a substantial balance problem, report it before making major changes.

## 6. MUTATIONS

Add an exclusive Rift Mutation with a ×2.5 income multiplier and a distinctive dark-violet fractured appearance.

Rift Mutation is obtainable exclusively through the Rift Incubator. Do not add it to the natural mutation drop pool.

Integrate it into the existing mutation system rather than creating a parallel system.

Store earned mutation items in persistent player inventory until used.

Allow application to eligible owned ordinary and Rift Pets while preserving their unique visual identities.

Use the existing single mutation slot:

- Replace the previous mutation.
- Never stack mutation multipliers.
- Do not change size modifiers.
- Do not allow awarded mutation items to alter Secret Pets or Medusa.
- Preserve their existing natural mutation mechanics.

Allow players to approach and click an owned animal, then select an earned mutation.

The confirmation interface must display:

- The exact selected animal model.
- Animal name.
- Current mutation.
- Selected mutation.
- Current income/s.
- Resulting income/s.

Also allow selecting the animal through the existing Ranch UI if overlapping models make direct selection ambiguous.

Server verifies ownership, compatibility and inventory. Consume the mutation item only after a successful confirmed application.

Prevent duplicate consumption, accidental application and item loss.

## 7. CINEMATIC HATCHING

Create a reusable cinematic controller. Every Rift Incubator opening must feel exceptionally satisfying, exciting and visually impressive, regardless of the reward's rarity. The opening experience itself should be a major attraction of the incubator.

Create dynamic egg movement, accelerating rings, levitating rocks, swirling energy, spreading cracks, powerful flashes, synchronized sound effects, subtle camera shake and impactful reward reveals.

Build genuine anticipation before revealing the reward. Use a shared initial animation phase so players cannot immediately predict the reward's rarity.

Even common pets, mutation items and temporary boosts must receive polished, visually engaging reveals. Never make ordinary openings feel cheap or unfinished.

Create several subtle variations of standard opening animations to keep repeated openings fresh.

Prioritize exceptional animation choreography, anticipation, impact timing, audiovisual feedback and satisfying repeated openings. Make the entire incubator feel alive during the hatching process.

Avoid static particle bursts, fake near-misses and misleading rarity cues. Preserve skip options, reduced-effects settings and mobile performance.

- Common rewards: 1.5–2 seconds.
- Rare rewards: 3–4 seconds.
- Eclipse Dragon: unique 6–8 second cinematic.

### Eclipse Dragon cinematic

1. The egg rises above the platform.
2. Dimensional rings accelerate, lighting shifts and surrounding rocks levitate.
3. Violet cracks spread across the egg.
4. The rift expands and energy surges through the platform.
5. Dramatic camera movement and coordinated original sound effects build anticipation.
6. Reveal the dragon's silhouette, glowing eyes, massive wings and floating eclipse moon.
7. Finish with the full animated pet model, its name, true drop odds and income/s.

The reveal must feel like a short cinematic scene, not particles bursting around a static model.

Use smooth camera transitions, strong impact timing, controlled screen effects, distinctive poses and coordinated wing animation.

Make the composition suitable for both normal gameplay and portrait 9:16 clips.

Provide skip and reduced-effects options. Restore camera, controls and UI reliably after completion, skipping or interruption.

Nearby players should see lightweight world-space effects without camera interruptions or forced cinematics.

Announce particularly rare real hatches on the server.

Never fake reward probabilities or near-misses.

## 8. DEVELOPMENT WORKFLOW

Treat this document as the master specification.

Complete implementation in three stages:

### Stage 1 — Visual assets

Preserve the shop approaches, central Christmas tree, incubator structure, rings, rocks and buttons. A tall, dark violet dimensional tear rises above the arch with irregular glowing edges and flowing energy behind the illuminated crystalline egg.

Rift Turtle is approved and locked. Model the other four pets directly in Blender with the supplied references. Keep both crystal fox tails, a natural muzzle and fitted eyes. Give the gorilla longer legs and torso with massive crystal fists and obsidian armor. Give the leviathan a fuller body and balanced face. Preserve the exact dark background, violet backlight and framing of [the selected Studio lineup](reviews/Rift/Lineup.jpg) for pet showcases. The review preset lives in tools/Rift/Lineup.luau.

- Build the physical Rift Incubator.
- Create all five Rift Pet models.
- Implement their essential idle animations.
- Match the approved references closely.
- Verify visual quality before proceeding.

Prioritize geometry, silhouettes, materials, proportions and animation quality over excessive effects.

### Stage 2 — Server mechanics, UI and mutations

- Implement capsule progression and free opening.
- Integrate reward probabilities and persistence.
- Implement Rift Pet income and Eclipse Dragon scaling.
- Integrate Index rewards and notifications.
- Implement mutation inventory, application and confirmation UI.
- Verify server authority and exploit protection.

### Stage 3 — Cinematics and final verification

- Implement rarity-specific hatch animations.
- Create the premium Eclipse Dragon cinematic.
- Polish VFX, SFX and camera transitions.
- Verify mobile usability, economic impact, persistence and performance.
- Fix discovered issues without rewriting unrelated systems.

Preserve approved visual quality at every stage.

## 9. SKILLS AND TECHNICAL REQUIREMENTS

Reuse the existing CreaturePipeline, approved assets, UI kit and relevant skills under `.agents/skills`:

- roblox-3d-model
- roblox-animation
- roblox-vfx
- roblox-sfx
- roblox-economy-balancing
- stud-ui-clean-roblox
- roblox-code

Use skills selectively when they materially improve implementation.

Use the indexed VFX catalog and select appropriate effects rather than scanning thousands of assets.

Do not create unnecessary pipelines, rewrite working systems, add unrelated features or repeatedly audit the entire repository.

Maintain the 60 FPS target, especially on mobile devices. Optimize persistent effects, animations, model complexity and rendering costs without sacrificing the approved visual quality.

Verify real server reward logic, exact probabilities, capsule eligibility, duplicate protection, mutation application, persistence, Index rewards, cinematic interruption handling and mobile usability.

Provide one meaningful screenshot per major completed component and a concise final report containing actual test results, balance measurements and any unresolved issues.

Save the project locally. Do not publish.

## 10. STARTING IMPLEMENTATION

Start with Stage 1 only.

Stop after completing it and wait for my visual approval before proceeding to Stage 2.

Save the master specification in the project and update a concise implementation progress file after each stage so development can continue in a new session without losing context.
