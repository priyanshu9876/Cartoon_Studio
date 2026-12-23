**V5 preview** — Start with V5.md for the current demo, changes and tests. The following notes describe previous builds.

**Levels 5 and 6 upgrade** — See LEVELS.md for the new six-scene film, playback and verification. The original V4 notes follow.

# V4 feature status

| Area | Delivered | Limits and remaining work |
|---|---|---|
| 1. Audit | Compared a fresh baseline render with selected reference frames. Reused job, publishing, subtitle, project and monitoring infrastructure. | No prior user-generated clip or actual projects were uploaded. |
| 2–3. Animation and characters | 21 visible roles and a separate narrator, shared procedural joint animation, poses, gait, jump, turn, wave, eyes, brows, costumes, per-role voices, saved profiles, handheld props. | Shared drawing system and proportions. Limited hands, hair, physical contact and gaze. No general physics, IK editor, arbitrary character rig import, personality simulation or independent facial sculpting. |
| 4–5. Speech and sync | Optional Piper CLI, diagnostic eSpeak, recorded lines, spectral and energy mouth cues, per-scene music, ducking, peak control and optional effects. | Eight mouth states with timed diagnostic phonemes. No neural phoneme alignment, guaranteed individual neural voices, emotional synthesis, cloud voice service or professional mastering. Speech quality depends on local models or recordings. |
| 6–7. Stage | 25 selectable locations, shared scenery components, daylight tint, night, stars, rain, water, clouds, birds, foreground motion, pan, zoom, medium, close and reaction crops. | Shared bases and limited parallax. No detailed animal system, full over-the-shoulder rig or film-level lighting. Some poses can crop at extreme framing. |
| 8–9. Story | Gemini or OpenAI planning, structured batches, revision after duplicate or language errors, target duration adjustment with selected voice, one-click write and render, manual JSON, Hindi maths generator. | Prompted grammar and logic review only. No durable series memory, autonomous multi-episode planning or cloud story provider. Duration remains approximate. |
| 10–12. Editing and history | Existing React editor, dark theme, drag ordering, undo, local draft, live WebSocket events, pose preview, render monitor, SQLite history, copy editing, JSON import/export, media downloads and backup. | Scene strip rather than multitrack editing. No version graph or complete asset manager. GPU identification only. Progress measures animation work, excluding final mux and validation. |
| 13. Automation | Persistent queue, scene checkpoints, pause, resume, cancel, manual retry, two retries for OS and subprocess errors, day intervals, existing authorized YouTube tools. | App must remain running. No adaptive resource scheduling or general cleanup policy. Completed checkpoints consume disk. |
| 14–15. Output | H.264 and AAC, SRT, cover, three aspect ratios, bitrate, CPU thread settings, 720p through 2160p and optional NVENC. | Source artwork is rasterized at 960 × 540 or a crop and scaled. Higher export resolutions do not add native detail. Draft and Low repeat frames. Live GPU encoding and 8 GB Windows performance unverified. |
| 16–18. Distribution | Tool lookup, port fallback, CMD launchers, packaged frontend, sample and regression tests. | Windows scripts and actual user data require local verification. See TEST_REPORT.md. |
