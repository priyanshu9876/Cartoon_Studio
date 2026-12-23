**V5 preview** — Start with V5.md for the current demo, changes and tests. The following notes describe previous builds.

**Levels 5 and 6 upgrade** — See LEVELS.md for the new six-scene film, playback and verification. The original V4 notes follow.

# Test report • V4 preview

Tests used Linux x64, Python 3.12.14, FFmpeg 7.1.5, Node 24.22.3, Chromium and CPU encoding. No neural model was downloaded. All synthesized speech used explicit eSpeak diagnostics after the upgrade. The baseline used the old automatic fallback.

## Measurements

| Test | Result |
|---|---|
| Baseline | Installed missing dependencies and rendered the original first scene. The original publishing browser test initially failed because no server was running. |
| Sample | 3 lines, 11.292 s, 1280 × 720, about 24 fps, 889,874 bytes. See sample/quality.json. |
| Final maths benchmark | 108 scenes, target 600 s, measured 601.625 s, Draft 720p, nominal 24 fps, 213,891,801 bytes. Runtime 99.20 s including lesson preparation and mux, excluding subsequent QA. About 6.06 output seconds per wall second. Sampled combined process RSS peaked at 165.16 MiB. Mean sampled system CPU 66.2%. Samples can miss short peaks. |
| Earlier benchmark | 79.02 s before staging changes. Concurrent load varied. Neither timing predicts Windows performance. |
| Decode scan | Both sample and final benchmark passed the supplied stream, duration, caption-count, repetition, cover and decode checks. No sustained black, freeze, silence or ceiling flags. These thresholds cannot guarantee accurate lip sync or exclude all clipping. |

The long test used benchmark.py 600 in a fresh tests-out folder. benchmark-results contains its script and QA JSON. The large benchmark video is separate from the ZIP. The sample is included.

## Regression results

* A controlled shutdown during rendering left an incomplete scene. The forced kill produced expected FFmpeg pipe errors. A new server selected 8081 with 8080 occupied and completed the job without changing the first clip timestamp. Weekly scheduling creation, pause and removal passed. A real future Ollama schedule was not executed.
* Queue pause, resume, cancellation, retry, archive toggling, backup and audio extraction passed on a six-scene project. The early test ran before the last asset additions. Automatic two-retry exhaustion was not exercised.
* Verified validation of zero scenes, unavailable voice errors, voice WAV preview, WAV reimport, music and PNG attachment, preview JPEG and square 720 × 720 export. Confirmed all 25 setting IDs render and the 21 actor IDs are usable. The speech classifier produced closed, open and rounded states. No phoneme-level accuracy measurement.
* Browser automation at 360 px tested the gallery counts, location selection, add and undo, square format, persisted reload, preview, no horizontal overflow and completion of a test scene. Corrected test selectors after the gallery introduced more images.
* Local diagnostic maths generation passed. A mocked Ollama response triggered duplicate rejection and a successful rewrite. The publishing transfer test used a mock session. No external posting or paid API calls.
* Migration accepted one synthetic legacy job with the original baseline story, paused the copied job and left its source status unchanged. No production database was provided.
* Unverified areas include Windows setup, live Ollama, neural and English speech quality, SVG rasterization on Windows, GPU, 1440p/4K, 60 fps, live publishing, full restore, 30-minute generation and production data.

## Visual comparison

The initial application rendered stick limbs, identical small eyes, two basic scenery families and a pulsing mouth. The first upgraded sample reversed the actors when the speaker changed. The final sample keeps Tara left and the farmer right. I inspected a four-frame montage from the exported MP4. It shows a wide orchard, a tighter reply, then a return to the two-shot. The supplied reference has much greater facial detail, more varied silhouettes, finer scenery, more deliberate gestures and natural acting. Our diagnostic track is robotic. This build does not match the reference's production quality. Reference-review.md records the sampled timings.

## Reproducing

Use an isolated test copy without personal projects. Run example.py in a fresh sample directory or python benchmark.py 600 in a clean test directory. For the server tests start run.py and pass its origin, without a trailing slash, to test_queue.py, test_v4.py and then test_browser.py. The browser test needs Playwright, Linux Chromium and a completed job. test_recovery.py starts and kills its own test server and needs a previously initialized projects database with Studio stopped. test_publish.py uses mocks. Keep production data out of the test directory.
