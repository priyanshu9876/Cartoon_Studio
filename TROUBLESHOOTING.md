# Troubleshooting

* For WinError 2 run Check-System.bat and Setup.bat from CMD. Test both ffmpeg -version and ffprobe -version. If PATH is stale, restart VS Code or put both executables in the local bin folder. Alternatively copy .env.example to .env and set FFMPEG_BIN=C:/ffmpeg/bin using the actual directory. The app also searches common WinGet paths. Check-System lists PATH tools and can miss these alternatives.
* For a stale environment use a fresh extraction and Setup.bat. The launcher uses .venv in that folder. Do not copy an old virtual environment. If PowerShell blocks the optional .ps1 checks, the main CMD setup and startup still work.
* If 8080 is occupied, use the address printed on launch or recorded in studio.url.txt. If a stale PID blocks launch, verify Studio is stopped before moving studio.pid aside.
* If voice preview fails, choose an installed Piper model, attach a PCM WAV, or deliberately select eSpeak. Missing models fail explicitly. A GPU name does not guarantee NVENC support. Use CPU Low mode and two encoder threads if in doubt.
* Empty scenes cannot render. Check API credentials, model availability and quota. Try a shorter topic if story validation fails.
* Resume keeps completed scene files. An interrupted scene is redrawn. If an existing checkpoint is corrupt, use Edit copy and render a new job. Keep adequate free space for video and intermediates. Deleting a job removes its media after confirmation.
