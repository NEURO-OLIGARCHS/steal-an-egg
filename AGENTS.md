# Development workflow

- Start with PROJECT_MAP.md and PROGRESS.md. Read only what the task needs. Work autonomously, run targeted checks, and keep reports extremely brief. Reply in Russian. Keep code and technical docs in English.
- Follow the latest developer decisions. PROGRESS.md is a backlog. Preserve working systems, saved data and stable IDs. Keep loot and purchases server-authoritative.
- Use Game Feel videos and developer feedback as primary references. Use judgment where they leave gaps. Preserve production assets and capture only meaningful visual milestones. Keep one front/back preview per creature and use temp storage for animation frames.
- For biome eggs follow tools/Eggs/README.md for shared visuals, import, preflight, batched tests and one approval capture per design.
- For creature work, run tools/References.ps1 and review pending hashes one biome at a time. Preserve originals, record matches and reserve unsuitable inputs. Keep source references local. Cube is paused. Preserve past outputs and never retry rejected submissions. Any future generation reference must be inspected, original, unbranded and text-free, including watermarks, links and QR codes.
- Use the official Studio MCP and free resources. Open the local place, resolve its Studio ID, and follow relevant Roblox skills. Mirror Luau edits in src and Studio Edit. Use PROJECT_MAP.md for structural rebuilds. Remove Play fixtures, stop Play, verify edited mirrors and save locally. Publish only by request. No Rojo.
- Update PROGRESS.md after major changes. Distinguish implementation, verification and explicit approval. Update other docs only where affected.

## Efficiency and File Safety

## Efficiency and File Safety

- Prefer reusing existing assets, scripts, systems, and skills when they meet the task's quality requirements. Select skills per task; load more only when they meaningfully improve the result.
- Prefer indexed searches when available. Avoid redundant analysis and unnecessary refactoring, tool calls, or screenshots. Avoid broad repository scans and full skill or asset library scans unless justified by the task.
- Analyze only relevant video keyframes. Treat approved visual results as quality benchmarks.
- Never sacrifice visual quality, functionality, performance, or necessary verification to reduce token usage.
- Ask when ambiguity could cause significant rework.
- Stop once the requested changes are implemented and sufficiently verified.
- Preserve unrelated and concurrent changes.
- Never run destructive Git commands (e.g., reset --hard, clean -fd).