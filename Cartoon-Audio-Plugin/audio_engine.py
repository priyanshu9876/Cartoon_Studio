"""Reusable Hindi dialogue audio generation and non-destructive video muxing."""
from __future__ import annotations
import asyncio
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, asdict
from pathlib import Path

MALE = "hi-IN-MadhurNeural"
FEMALE = "hi-IN-SwaraNeural"

@dataclass(frozen=True)
class Voice:
    voice: str = MALE
    rate: int = 0
    pitch: int = 0
    volume: int = 0
    def __post_init__(self):
        if self.voice not in (MALE, FEMALE):
            raise ValueError("Choose one of the two Hindi voices.")
        for value, lo, hi in ((self.rate,-50,50),(self.pitch,-50,50),(self.volume,-50,50)):
            if not isinstance(value, int) or not lo <= value <= hi:
                raise ValueError("Voice controls must be integers from -50 to 50.")

def default_voice(name: str, gender: str = "", narrator: str = "male") -> Voice:
    name = name.strip().casefold()
    gender = gender.strip().casefold()
    if gender in ("female", "woman", "f", "स्त्री", "महिला"):
        return Voice(FEMALE)
    if gender in ("male", "man", "m", "पुरुष"):
        return Voice(MALE)
    if name in ("narrator", "सूत्रधार", "कथावाचक", "narration"):
        return Voice(FEMALE if narrator == "female" else MALE, -8, -3)
    if re.search(r"\b(rani|queen|princess|mother|girl|begum|woman)\b|रानी|बेगम|राजकुमारी|माँ|लड़की", name):
        return Voice(FEMALE)
    if re.search(r"akbar|अकबर", name):
        return Voice(MALE, -12, -18)
    if re.search(r"birbal|बीरबल", name):
        return Voice(MALE, 3, 5)
    return Voice(MALE)

def run(args):
    p = subprocess.run([str(x) for x in args], capture_output=True, text=True, errors="replace")
    if p.returncode:
        raise RuntimeError(p.stderr[-1800:] or "Command failed.")
    return p.stdout

def ffmpeg(*args):
    return run([os.environ.get("FFMPEG_BIN") or "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args])

def duration(path):
    result = run([os.environ.get("FFPROBE_BIN") or "ffprobe", "-v", "error", "-show_entries",
                  "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", path])
    return float(result.strip())

async def edge_save(text, voice, output):
    import edge_tts
    await asyncio.wait_for(edge_tts.Communicate(
        text, voice.voice, rate=f"{voice.rate:+d}%", pitch=f"{voice.pitch:+d}Hz",
        volume=f"{voice.volume:+d}%").save(str(output)), timeout=90)

def local_speech(text, voice, output):
    # Piper is optional; supply matching Hindi models with the environment variables.
    model = os.getenv("PIPER_FEMALE_MODEL" if voice.voice == FEMALE else "PIPER_MALE_MODEL")
    if model and Path(model).is_file():
        try:
            import sys
            p = subprocess.run([sys.executable, "-m", "piper", "--model", model,
                                "--output_file", str(output)], input=text, text=True,
                                encoding="utf-8", capture_output=True, timeout=90)
            if p.returncode == 0 and output.exists():
                return "piper"
        except (OSError, subprocess.TimeoutExpired):
            pass
    exe = shutil.which("espeak-ng") or shutil.which("espeak")
    if not exe:
        try:
            import espeakng_loader
            from ctypes import CDLL, CFUNCTYPE, POINTER, c_int, c_short, c_void_p, c_char_p, c_uint, c_size_t
            import wave
            lib = CDLL(str(espeakng_loader.get_library_path()))
            lib.espeak_Initialize.argtypes = [c_int,c_int,c_char_p,c_int]
            sr = lib.espeak_Initialize(2, 0, str(espeakng_loader.get_data_path()).encode(), 0)
            if sr <= 0: raise RuntimeError("eSpeak initialization failed")
            lib.espeak_SetVoiceByName.argtypes = [c_char_p]
            lib.espeak_SetVoiceByName(b"hi+f3" if voice.voice == FEMALE else b"hi")
            lib.espeak_SetParameter(1, max(80, 175 + voice.rate), 0)
            lib.espeak_SetParameter(3, max(0,min(99,50+voice.pitch)), 0)
            lib.espeak_SetParameter(2, max(0,100+voice.volume), 0)
            chunks = []
            import ctypes
            callback_type = CFUNCTYPE(c_int, POINTER(c_short), c_int, c_void_p)
            @callback_type
            def callback(samples, count, events):
                if samples and count: chunks.append(ctypes.string_at(samples,count*2))
                return 0
            lib.espeak_SetSynthCallback.argtypes=[callback_type]
            lib.espeak_SetSynthCallback(callback)
            lib.espeak_Synth.argtypes=[c_void_p,c_size_t,c_uint,c_int,c_uint,c_uint,c_void_p,c_void_p]
            raw=text.encode("utf-8")+b"\0"
            lib.espeak_Synth(raw,len(raw),0,1,0,1,None,None)
            lib.espeak_Synchronize()
            lib.espeak_Terminate()
            with wave.open(str(output),"wb") as f:
                f.setparams((1,2,sr,0,"NONE","not compressed"))
                f.writeframes(b"".join(chunks))
            if not chunks: raise RuntimeError("No eSpeak audio")
            return "espeak"
        except Exception as e:
            raise RuntimeError("No usable offline eSpeak/Piper installation.") from e
    run([exe,"-v","hi+f3" if voice.voice == FEMALE else "hi","-s",str(max(80,175+voice.rate)),
         "-p",str(max(0,min(99,50+voice.pitch))),"-a",str(max(0,100+voice.volume)),
         "-w",output,text])
    return "espeak"

def synthesize(text: str, voice: Voice, cache_dir, allow_fallback=True):
    """Returns (16-bit mono WAV path, actual engine). Run from a worker thread in async apps."""
    text = text.strip()
    if not text or len(text)>4500: raise ValueError("Dialogue must have 1–4500 characters.")
    cache = Path(cache_dir); cache.mkdir(parents=True,exist_ok=True)
    key = hashlib.sha256(json.dumps([2,text,asdict(voice)],sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    target=cache/(key+".wav")
    if target.exists() and target.stat().st_size>44:
        return target, "edge-cache"
    with tempfile.TemporaryDirectory(dir=cache) as d:
        tmp=Path(d); mp3=tmp/"voice.mp3"; normalized=tmp/"voice.wav"
        try:
            asyncio.run(edge_save(text,voice,mp3))
            ffmpeg("-i",mp3,"-ar",48000,"-ac",1,"-c:a","pcm_s16le",normalized)
            os.replace(normalized,target)
            return target,"edge"
        except Exception as error:
            if not allow_fallback:
                raise RuntimeError(f"Online voice unavailable: {type(error).__name__}: {error}") from error
            raw=tmp/"local.wav"
            engine=local_speech(text,voice,raw)
            if engine=="piper":
                # Piper CLI has model-dependent voice; apply requested rate/pitch/volume at mix time.
                factor=2**(voice.pitch/120)
                tempo=(1+voice.rate/100)/factor
                tempo_filters=[]
                while tempo < 0.5:
                    tempo_filters.append("atempo=0.5"); tempo*=2
                while tempo > 2:
                    tempo_filters.append("atempo=2"); tempo/=2
                tempo_filters.append(f"atempo={tempo}")
                filt=f"asetrate=48000*{factor},aresample=48000,"+",".join(tempo_filters)+f",volume={1+voice.volume/100}"
                ffmpeg("-i",raw,"-ar",48000,"-ac",1,"-c:a","pcm_s16le","-af","aresample=48000,"+filt,normalized)
            else:
                ffmpeg("-i",raw,"-ar",48000,"-ac",1,"-c:a","pcm_s16le",normalized)
            target=cache/(key+"."+engine+".wav")
            os.replace(normalized,target)
            return target,engine

def render_dialogues(dialogues, output, cache_dir, profiles=None, narrator="male", pause=0.35,
                     background=None, background_gain=0.13, effect=None, effect_gain=0.32, allow_fallback=True):
    """Mix ordered dialogue dicts: character,text, optional gender and start (seconds).
    Explicit starts must not overlap speech; use video scene timestamps to align precisely.
    """
    if not 0<=pause<=10: raise ValueError("Pause must be between 0 and 10 seconds.")
    if not 0<=background_gain<=1 or not 0<=effect_gain<=1: raise ValueError("Invalid mix gain.")
    if not dialogues: raise ValueError("Add at least one dialogue.")
    output=Path(output); output.parent.mkdir(parents=True,exist_ok=True)
    profiles=profiles or {}; cursor=0.0; timeline=[]; voices=[]
    resolved={}
    with tempfile.TemporaryDirectory() as d:
        tmp=Path(d); clips=[]
        for i,item in enumerate(dialogues):
            name=str(item["character"]).strip(); text=str(item["text"]).strip()
            canonical=name.casefold()
            voice=resolved.setdefault(canonical,profiles.get(name) or profiles.get(canonical) or default_voice(name,item.get("gender",""),narrator))
            clip, engine=synthesize(text,voice,cache_dir,allow_fallback)
            seconds=duration(clip); start=float(item.get("start",cursor))
            if start < cursor-pause-0.001 or start < 0: raise ValueError(f"Dialogue {i+1} overlaps previous speech.")
            timeline.append({"character":name,"start":round(start,3),"end":round(start+seconds,3),"engine":engine})
            voices.append(engine); clips.append((clip,start))
            cursor=start+seconds+pause
        total=cursor
        args=[]; tracks=[]; filters=[]
        for i,(clip,start) in enumerate(clips):
            args+=["-i",clip]
            filters.append(f"[{i}:a]adelay={round(start*1000)}:all=1[a{i}]")
            tracks.append(f"[a{i}]")
        idx=len(clips)
        if background:
            args+=["-stream_loop",-1,"-i",background]
            filters.append(f"[{idx}:a]atrim=duration={total},volume={background_gain}[bg]")
            tracks.append("[bg]"); idx+=1
        if effect:
            args+=["-i",effect]
            filters.append(f"[{idx}:a]atrim=duration={total},volume={effect_gain}[fx]")
            tracks.append("[fx]")
        filters.append("".join(tracks)+f"amix=inputs={len(tracks)}:normalize=0:duration=longest,alimiter=limit=0.95:latency=1,apad,atrim=duration={total}[out]")
        ffmpeg(*args,"-filter_complex",";".join(filters),"-map","[out]","-ar",48000,"-ac",2,"-c:a","pcm_s16le",output)
    return timeline

def mux_video(video, audio, output):
    video=Path(video); audio=Path(audio); output=Path(output)
    if output.resolve() in (video.resolve(),audio.resolve()):
        raise ValueError("Choose a new output path; never overwrite input.")
    if output.exists(): raise FileExistsError("Output already exists; choose a new name.")
    seconds=duration(video)
    if duration(audio)>seconds+0.25:
        raise ValueError("New dialogue is longer than the video. Adjust timing/speed before muxing.")
    try:
        ffmpeg("-i",video,"-i",audio,"-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac",
               "-b:a","192k","-af","apad","-t",f"{seconds:.6f}","-movflags","+faststart",output)
    except Exception:
        output.unlink(missing_ok=True)
        raise
    return output
