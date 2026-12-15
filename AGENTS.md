# Development workflow

- Prioritize visual quality, gameplay feel, and functional completeness over token savings.
- Work autonomously within the requested scope.
- Read only files relevant to the current task.
- Avoid redundant exploration, testing, and repeated tool calls.
- Prefer implementation over lengthy planning and reporting.
- Use existing assets and systems when appropriate.
- Never substitute missing production assets with crude placeholders.
- Capture screenshots at meaningful visual milestones, not after every minor edit. Never save per-animation screenshots into the project. Keep one image per creature with front and back views (CreaturePipeline writes exports/<name>/preview.png); use temp folders for debugging frames.
- Keep PROGRESS.md concise and current after completing major tasks.
- Report blockers immediately rather than repeating unsuccessful attempts.
- Respond in Russian. Keep code and technical documentation in English.

## Decisions and scope

- The latest developer decisions supersede conflicting older design decisions. Only work within the current request. Deferred items in PROGRESS.md do not authorize unrelated work.
- Use Game Feel videos and developer commentary as primary references for visual quality, animation timing, interaction design, UI and world layout. Use independent artistic and technical judgment where these sources leave gaps.
- Record implementation, technical verification and explicit developer approval separately.

## Continuity

- Start with AGENTS.md, PROJECT_MAP.md and PROGRESS.md. Read REFERENCES.md for visual work, then inspect only the relevant modules.
- Use the official Studio MCP directly. Keep the saved local place and src in sync. No Rojo. Use free tools and resources only.
- On creature work, run tools/References.ps1. Review pending hashes one biome at a time, preserve originals and record matches. Keep unsuitable references in reserve.
- All source references are local only. Never upload watermarked, branded, promotional or text-bearing images, logos, links, QR codes or unverified inputs. Any future generation reference must be an original, clean, text-free image inspected in full first.
- Cube is paused after a moderation rejection on the single authorized reactivation test. Do not retry rejected requests. Preserve all successful models.
- Never reuse persistent IDs. Update the relevant guides, asset records, changelog and progress after meaningful changes.

## Studio workflow

- Open the local Steal an Egg.rbxl. Use list_roblox_studios to resolve the current Studio ID. IDs change when Studio restarts. Apply the relevant Roblox MCP skills and official docs.
- Edit the local Luau mirrors and their matching Studio instances. Use Studio Edit for source and scene changes, Play Client and Play Server for targeted checks. Rebuild Workspace.Expedition through src/BuildWorld.luau only for structural changes. See PROJECT_MAP.md.
- Use temporary Play fixtures for rare outcomes or loaded profiles. Restore any edited fixtures and stop Play before saving. Save the local place through Studio MCP and verify touched runtime sources against src. Publish only when the developer requests it.
- Reuse the successful hatch rhythm, free camera, free ranch placement and stable saved IDs. Keep loot draws and purchases server-authoritative. Treat a captured frame or solo Play test as verification of its specific scenario.