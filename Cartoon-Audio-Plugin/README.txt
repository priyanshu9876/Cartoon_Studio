CARTOON STUDIO — AUDIO LAB
==========================
Standalone Windows app + reusable Python module. No paid API or credentials.
It does NOT modify or patch existing Cartoon Studio source files.

INSTALL
1. Stop Cartoon Studio if desired. Extract the folder Cartoon-Audio-Plugin
   directly under D:\Cartoon-Studio-Cloud (not over the existing project).
2. Open the plugin folder. Double-click Setup.bat, then Start-Audio.bat.
   Alternatively run .\Setup.bat then .\Start-Audio.bat from PowerShell.
   The scripts reuse the parent's .venv if it exists; otherwise setup creates
   a private environment. FFmpeg and FFprobe should already be on PATH.
3. The local desktop application opens. Internet is needed for Edge TTS;
   the service is unofficial and may fail or change. No paid API is added.

USE
- Paste one Character: Hindi dialogue per line. Example included.
- Refresh characters, select one, load its voice, choose male/female and
  change speed, pitch and volume. Save character voice to apply to export.
- Preview selected voice. It uses the first matching dialogue in the script.
- Choose the default male/female narrator. Unknown character names default
  to male; override each ambiguous name manually.
- Optional: browse to your own licensed background audio and sound effect.
  Music loops quietly and the sound effect plays at the beginning.
- Generate episode audio. WAV and timeline JSON are saved to your chosen path.
- Optional: select an existing MP4 and generate a NEW MP4 with replacement
  audio. The video stream is copied, not re-encoded. Source MP4 is untouched.
  New audio is padded with silence if shorter. If longer, mux is refused.
- Timing: use Character@3.5: dialogue to start a line at 3.5 seconds.
  Overlapping lines are rejected; scene timing must be set explicitly
  for accurate sync. The plugin does not change mouth/lip animation.

INTEGRATE INTO FASTAPI / EXISTING PROJECT
Keep video rendering logic unchanged. Move or copy audio_engine.py into your
project or import from the plugin folder (rename folder to cartoon_audio_plugin).
Use render_dialogues where your renderer needs an episode WAV. Supply the
existing scene's start timestamps for matching dialogue. Example:
    from cartoon_audio_plugin.audio_engine import Voice, FEMALE, render_dialogues
    lines = [
        {"character":"Akbar","text":"नमस्कार", "start":0},
        {"character":"Rani","text":"स्वागत है", "start":3},
    ]
    profiles = {"Rani": Voice(FEMALE, rate=-5, pitch=4, volume=0)}
    timeline = render_dialogues(lines, "episode.wav", "audio_cache",
                                profiles=profiles, narrator="female")
Use asyncio.to_thread for this synchronous function in async FastAPI routes.
For single dialogue: synthesize(text, Voice(...), cache_dir) returns (WAV, engine).
Existing React UI will need a new Edge engine option and a preview endpoint
to call the module; this standalone package does not modify React.
The original Cartoon Studio source was not supplied, so an exact adapter
cannot be guaranteed. See test_audio.py for reference usage.

FALLBACKS AND CACHE
- Successful Edge audio is cached using text, voice, pitch, speed and volume.
- When online generation fails, optional local Piper models configured through
  PIPER_MALE_MODEL and PIPER_FEMALE_MODEL are tried; use actual Hindi ONNX models.
- If Piper is unavailable, eSpeak/eSpeak-NG executable or espeakng-loader
  from your existing Cartoon Studio environment is used if available.
  Offline quality and pronunciation differ. Actual engine is shown in UI.
- To preserve neural quality only, uncheck fallback; a network error is shown.
- Dialogue text is transmitted to the Edge TTS online service, not your API key.
  Use only text you are comfortable sending.
- Delete the audio_cache folder to clear cached speech.
- Character settings are held in memory for the current app session.

UNINSTALL
Remove the plugin folder. Your original project files are not changed.
If Setup reused your parent .venv, Edge TTS remains installed there.
