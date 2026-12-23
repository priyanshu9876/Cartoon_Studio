# V0.2 update — original character and voice studio

Start with **V0.2.md** for the current Windows setup, 22 character images, voice modes, migration and test limitations. Earlier notes below remain historical.

CARTOON STUDIO  |  WINDOWS

1. Extract the full ZIP to a new folder. Stop the old server with Ctrl+C.
   Python 3.11-3.13 x64, FFmpeg and FFprobe are required.
2. Run Setup.bat once. The built frontend is included.
3. Run Configure-API.bat. Choose 1 for Gemini or 2 for OpenAI.
   Paste an authorized API key into the hidden prompt and press Enter.
   Repeat for a second provider if needed. Only configured providers appear.
   Alternatively copy .env.example to .env if you do not already have .env.
   Model defaults can be changed via GEMINI_MODEL and OPENAI_MODEL.
   Keys are stored in plaintext in .env. Never share the configured folder.
4. Run Start.bat. Open the address printed in the terminal and keep it open.
   Restart after changing keys. Keys are checked by the provider on first use.

STORY > Choose provider and language. Start with 0.5 minutes and eSpeak.
Enter an idea and click Generate story. Try a sample works without keys.
SCENES > Select a shot, edit Dialogue, Hear voice, then Next.
RENDER > Choose Draft for a first test. Test scene creates a short export.
Use Render ... scenes for the complete episode.
DOWNLOAD > Follow progress and click Download MP4 when ready.

The selected service receives your topic, story instructions and generated
text for continuity. One outline plus one request per part, with one retry
for invalid story parts. API use can cost money, including scheduled stories.
ChatGPT subscriptions do not include API credits. Check your provider's
terms, permissions, quota and model availability. An older local schedule
must be recreated with a configured provider. The optional publisher uses
OpenAI if configured, otherwise Gemini, to generate metadata on request.
Voice, animation and video encoding remain local. Keep this server private.

## Historical version notes

**V6 preview** — Open V6.md for current setup, voice licenses and controls. See Results.md for test evidence. Earlier notes below are historical.

**V5 preview** — Start with V5.md for the current demo, changes and tests. The following notes describe previous builds.

**Levels 5 and 6 upgrade** — See LEVELS.md for the new six-scene film, playback and verification. The original V4 notes follow.

# AI Cartoon Studio V4 • preview build

A local upgrade to the supplied FastAPI, React and SQLite application. See FEATURES.md for scope and TEST_REPORT.md for measured results.

## Windows 11 quick start

1. Keep the old Studio folder intact. Extract the entire archive into a new writable folder such as D:\Studio-V4. Avoid running it inside the ZIP.
2. Use Python 3.11–3.13 x64 with the python command enabled. Provide FFmpeg with libx264 and AAC plus FFprobe. Put both executables in bin next to app.py or see TROUBLESHOOTING.md. No dedicated GPU is required.
3. Run Setup.bat from Command Prompt. The initial package installation uses the internet. The compiled frontend is included. No voice models download automatically.
4. To import previous history, follow the next section BEFORE starting Studio.
5. Run Start.bat. Open the exact local address printed in the console. Keep the terminal open. Stop with Ctrl+C. Use only one instance per projects directory.
6. To reproduce the demonstration, import sample/story.json in the scene editor. This sample explicitly selects eSpeak for diagnostic playback. Try Hear voice, Test scene, then the full render. Completed jobs appear in the monitor. You can also play sample/movie.mp4 directly.

## Existing projects

Stop both installations and make a separate backup of the whole old projects directory. From the new installation after setup and before first start, run this in CMD if your old database is at the indicated location.

    .venv\Scripts\python.exe migrate.py "D:\Studio\Studio\projects"

The destination must not exist. The helper copies media and the SQLite database, checks integrity, pauses pending renders and schedules, and disables publishing policy in the copy. Never run two instances on the same database. See MIGRATION.md for limits. For an existing backup of the database alone use restore.py with Studio stopped and keep the matching media folders. Browser drafts are per browser and local address. Export JSON before switching addresses.

## Creating an episode

Choose an episode voice or attach dialogue WAV files. An empty voice expects a configured Piper model. Selecting eSpeak explicitly produces robotic diagnostic audio. A recording takes precedence over line, character, episode and default model assignments in that order. Imported audio does not follow edits to the text. Replace the recording when editing dialogue. For optional local Piper use a licensed model at voices/NAME.onnx and its matching voices/NAME.onnx.json. Reload to see the model. Use a Hindi model for Hindi. No neural model was downloaded or tested.

Choose Gemini or OpenAI and click Generate story. Duration is approximate. The offline maths generator uses Hindi and its own content. Review scripts before publishing. For manual work, select a numbered line, edit its text, drag to reorder, or add another scene. The silent pose preview uses a three-second reference range. Test scene checks actual timing and sound. Use Standard for smoother movement and Draft or Low for less CPU load.

Save cast locally to reuse profiles in the same browser. JSON export includes the profiles. Imported files are referenced by hash, so back up recordings alongside projects. WAV is limited to 24 MB and 120 seconds per clip. SVG and PNG props are rasterized in the browser. Use only assets you can distribute.

## Maintenance

Update.bat reruns dependency setup on your installed source. It does not fetch future releases. To rebuild the React UI use Node 22.12+ and npm ci followed by npm run build. With the virtual environment active, npm run dev builds and starts the local app. The gallery can be regenerated with python gallery.py. The root index.html is the separate publishing interface. The editor starts at frontend/main.jsx.

Core editing and local rendering work without a paid service. Optional YouTube features require internet, Google OAuth, quotas and explicit authorization. Do not enable automation unless you intend it to upload qualifying jobs. The optional publisher metadata action sends text to OpenAI when configured and can incur charges. No credentials are included. Keep this local-only application on a trusted computer.
