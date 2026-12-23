# V6 evaluation | घंटी का रहस्य

**Status — human score pending.** The requested threshold above 90 and the stretch goal of 95–100 remain unverified. Open Review.html alongside the extracted showcase directory. Ten ratings are required. A media test cannot assign an artistic score.

## Reference and sample

Reference-review.md covers selected shots from the uploaded 640×360, 25 fps episode. Additional checks at 04:43–04:46 showed an almost static thinking pose, fingertip touching the chin, asymmetric brows, eye changes and a layered outdoor background. The original V6 film uses a thinking gesture in shot 4, alternating two-person compositions, a shoulder view, reaction poses and a separate bell-and-cat insert in shot 8. The original character silhouettes, facial planes, hair shading, wrist contact and eye acting remain visibly simpler than the reference. This is a sampled comparison. A complete frame-by-frame reference review and reference audio measurements remain outstanding.

## Audio and timing

V5 demo/movie.mp4 lasts 24.50 s at 720p24 with eSpeak, measured −19.48 LUFS integrated and −2.76 dBTP. The first V6 test lasted 39.875 s with three Hindi Piper voices, −16.13 LUFS and −2.02 dBTP. Different stories and mixes prevent a controlled improvement percentage. The first shoulder-shot failure and inverted elbow bend were fixed. The second full render isolates the cat from the talking actors.

The final MP4 uses Pratham for narration, Rohan for the ruler and Priyamvada for Tara. Music and effects are synthesized. Loudness normalization is applied during export in Standard, Ultra and GPU modes. The final audio measurement uses FFmpeg loudnorm on the encoded AAC stream. The distribution target is approximately −16 to −14 LUFS and at most −1 dBTP. No voice acting or Hindi pronunciation rating has been collected. All three ONNX graphs expose audio only. The 40 Hz mouth track estimates 15 speaking poses plus silence from spectrum and energy. Exact phoneme timing, automatic drift correction and the 80 ms target remain unverified. A/V track duration difference cannot measure phoneme sync.

## Engineering tests

Linux cloud CPU with a two-core quota. Render timing includes speech generation and final encoding, excludes QA. Showcase memory is sampled every 200 ms across the renderer and child processes. Draft memory is sampled at progress callbacks. These are sampled RSS estimates, not guaranteed maxima or predictions for Windows.

A separate Ultra test generated 1.23 s of 1080p30 Hindi neural speech at −15.97 LUFS and −2.37 dBTP. A deliberately corrupted scene file was detected and regenerated. The browser tests exercised actual storyboard images, scene selection, undo, auto-direction, the Ultra preset, and layout checks at 1366, 1024, 768 and 390 pixels. The review form required all ratings and correctly combined equal test inputs. The rig tests checked 25 distinct expression frames and arm segment lengths.

Still incomplete are production vector turnarounds, mesh deformation, true foot locking, reliable object handling across arbitrary scripts, additional neural providers, professional sound design and automated artistic defect detection. The sample is scripted. It does not establish that arbitrary generated stories will achieve comparable quality.

## Final measurements

| Test | Encoded duration | Wall time | Sampled peak RSS |
|---|---:|---:|---:|
| 10 shots, Piper, Standard 720p24 | 39.79 s | 140.79 s | 285.72 MiB |
| 108 shots, diagnostic Draft 720p24 | 601.67 s | 384.37 s | 150.27 MiB |

The tests overlapped on the same machine. Draft timing includes lesson generation and uses the earlier V6 working build, before the final arm adjustment and checkpoint validation. Draft repeats frames. The long file was probed for duration and size (244,318,076 bytes) and is excluded from the ZIP. It is a throughput test only.

The final Standard file measured −16.12 LUFS, −1.72 dBTP, 2.6 LU loudness range and 9 ms stream duration difference. Loudness is 0.12 LU below the nominal lower edge. The first measurement parser encountered extra log lines after FFmpeg JSON. After fixing parsing, the same exported file passed decode, freeze, black-frame, silence, caption count and timeline checks. See showcase/quality.json. The settings regression test found 25 distinct locations and 13 mouth states observed in its diagnostic dialogue.
