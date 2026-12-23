import asyncio
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from audio_engine import *

class AudioTests(unittest.TestCase):
    def test_voice(self):
        self.assertEqual(default_voice("Rani").voice,FEMALE)
        self.assertEqual(default_voice("Akbar").voice,MALE)
        self.assertEqual(default_voice("Narrator",narrator="female").voice,FEMALE)
        self.assertEqual(default_voice("Alex",gender="female").voice,FEMALE)
    def test_audio_and_video(self):
        calls=[]
        async def fake_edge(text,voice,out):
            calls.append(voice.voice)
            ffmpeg("-f","lavfi","-i",f"sine=frequency={400 if voice.voice==MALE else 650}:duration=0.5",out)
        with tempfile.TemporaryDirectory() as d, patch("audio_engine.edge_save",fake_edge):
            root=Path(d); cache=root/"cache"
            lines=[{"character":"Akbar","text":"नमस्कार"},{"character":"Rani","text":"स्वागत है"}]
            wav=root/"episode.wav"; source=root/"source.mp4"; output=root/"new.mp4"
            timeline=render_dialogues(lines,wav,cache,pause=0.2)
            self.assertEqual(calls,[MALE,FEMALE])
            self.assertAlmostEqual(duration(wav),1.4,places=1)
            self.assertAlmostEqual(timeline[1]["start"],0.7,places=2)
            self.assertEqual(synthesize(lines[0]["text"],default_voice("Akbar"),cache)[1],"edge-cache")
            self.assertEqual(len(calls),2)
            ffmpeg("-f","lavfi","-i","color=c=blue:s=160x120:r=25:d=2","-c:v","libx264",source)
            before=source.read_bytes()
            mux_video(source,wav,output)
            info=run(["ffprobe","-v","error","-show_entries","stream=codec_type,codec_name","-of","json",output])
            self.assertIn("aac",info)
            self.assertIn("h264",info)
            self.assertAlmostEqual(duration(output),2.0,places=1)
            self.assertEqual(before,source.read_bytes())
            music=root/"music.wav"; fx=root/"fx.wav"
            ffmpeg("-f","lavfi","-i","sine=frequency=220:duration=0.4",music)
            ffmpeg("-f","lavfi","-i","sine=frequency=120:duration=0.1",fx)
            mixed=root/"mixed.wav"
            render_dialogues(lines,mixed,cache,pause=0.2,background=music,effect=fx)
            self.assertAlmostEqual(duration(mixed),1.4,places=1)
            with self.assertRaises(ValueError):
                render_dialogues([lines[0],dict(lines[1],start=0.1)],root/"overlap.wav",cache)
            with self.assertRaises(FileExistsError): mux_video(source,wav,output)
            with self.assertRaises(ValueError): mux_video(source,wav,source)
    def test_fallback(self):
        async def fail(*args): raise OSError("offline")
        def fake_local(text,voice,out):
            ffmpeg("-f","lavfi","-i","sine=frequency=440:duration=0.2",out);return "espeak"
        with tempfile.TemporaryDirectory() as d, patch("audio_engine.edge_save",fail), patch("audio_engine.local_speech",fake_local):
            p,engine=synthesize("test",Voice(),d)
            self.assertTrue(p.exists()); self.assertEqual(engine,"espeak")
            with self.assertRaises(RuntimeError): synthesize("test",Voice(),d,False)
if __name__=="__main__": unittest.main()
