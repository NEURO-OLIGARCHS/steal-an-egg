# Development workflow

- Start with PROJECT_MAP.md and PROGRESS.md. Read only what the task needs. Work autonomously, run targeted checks, and keep reports extremely brief. Reply in Russian. Keep code and technical docs in English.
- Follow the latest developer decisions. PROGRESS.md is a backlog. Preserve working systems, saved data and stable IDs. Keep loot and purchases server-authoritative.
- Use Game Feel videos and developer feedback as primary references. Use judgment where they leave gaps. Preserve production assets and capture only meaningful visual milestones. Keep one front/back preview per creature and use temp storage for animation frames.
- For creature work, run tools/References.ps1 and review pending hashes one biome at a time. Preserve originals, record matches and reserve unsuitable inputs. Keep source references local. Cube is paused. Preserve past outputs and never retry rejected submissions. Any future generation reference must be inspected, original, unbranded and text-free, including watermarks, links and QR codes.
- Use the official Studio MCP and free resources. Open the local place, resolve its Studio ID, and follow relevant Roblox skills. Mirror Luau edits in src and Studio Edit. Use PROJECT_MAP.md for structural rebuilds. Remove Play fixtures, stop Play, verify edited mirrors and save locally. Publish only by request. No Rojo.
- Update PROGRESS.md after major changes. Distinguish implementation, verification and explicit approval. Update other docs only where affected.

## Efficiency and File Safety

- Prefer reusing existing assets, scripts, systems, and skills when they meet the task's quality requirements. Create new solutions when they offer meaningful improvements.
- Avoid redundant analysis, broad repository scans, and unnecessary refactoring.
- Analyze only relevant video keyframes.
- Stop once the requested changes are implemented and sufficiently verified.
- Preserve unrelated and concurrent changes.
- Never run destructive Git commands (e.g., reset --hard, clean -fd).