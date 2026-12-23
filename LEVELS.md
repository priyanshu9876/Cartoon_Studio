# Levels 5 and 6 • River song

After installation, import festival/story.json through the editor. Choose Standard for full-rate animation. Use Test scene to hear and inspect a line. The pose slider is silent. The included project explicitly uses diagnostic eSpeak. The movie is festival/movie.mp4. The earlier orchard sample remains in sample/.

The diagnostic renderer now requests timed phoneme events from eSpeak NG and converts them to seven speaking poses and a closed pose. Mouth cues are sampled against the dry speech before the music mix. Imported recordings and Piper use energy and spectral estimates, not aligned phonemes. Timing is recalculated for each new scene render. To update a job with saved checkpoints, use Edit copy and render again.

Fifteen locations use the new cached landscape layers, including the palace, court, orchard, village, river and falls. Other settings use the earlier artwork. Choose pan for depth movement. Foreground and distant scenery shift by different amounts. Daylight, dawn, sunset and night affect color. The gallery shows base designs. All imagery is drawn from code. The reference video was used to guide composition and staging only.

## Upgrade checks

Linux CPU, diagnostic Hindi, 6 lines, Standard, 720p at 24 fps. H.264 video measured 18.292 seconds and AAC 18.293 seconds. The quality scan reported zero issues. A six-frame montage was inspected. The regression test test_levels.py checked all eight mouth states, leading and trailing silence, speaker isolation, 25 unique setting frames, pan movement and night variation. The audio and video durations agree within one millisecond. This is not a measure of individual phoneme accuracy.

The 10-minute measurements in the previous report apply to the earlier V4 build. Windows, neural models and long exports were not retested for this revision. Character anatomy, voice acting and scenic detail still differ substantially from the reference.
