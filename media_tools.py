import os,shutil,subprocess
from pathlib import Path
from functools import lru_cache

@lru_cache(None)
def tool(name):
    paths=[Path(__file__).parent/"bin"/(name+".exe" if os.name=="nt" else name)]
    if os.environ.get("FFMPEG_BIN"):
        paths.append(Path(os.environ["FFMPEG_BIN"])/(name+".exe" if os.name=="nt" else name))
    if os.name=="nt" and os.getenv("LOCALAPPDATA"):
        winget=Path(os.environ["LOCALAPPDATA"])/"Microsoft"/"WinGet"
        paths.extend(winget.glob("Packages/Gyan.FFmpeg_*/ffmpeg-*/bin/"+name+".exe"))
        paths.append(winget/"Links"/(name+".exe"))
    location=shutil.which(name)
    if location:paths.append(Path(location))
    for path in paths:
        if not path.is_file():continue
        path=str(path.resolve())
        try:
            subprocess.run([path,"-version"],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,timeout=15,check=True)
            print(name, path,flush=True)
            return path
        except (OSError,subprocess.SubprocessError) as exc:
            print(name,path,exc,flush=True)
    raise RuntimeError(f"{name} missing or failed to launch. Set FFMPEG_BIN in .env to the bin directory.")

if __name__=="__main__":
    for program in ("ffmpeg","ffprobe"):tool(program)
