"""Local deterministic checks: run python -m unittest test_cast_v02.py."""
import json,unittest,hashlib
from pathlib import Path
from PIL import Image,ImageDraw
from cast_profiles import CAST,roles,colors,catalog,edge_settings,piper_model
from players import actor

BASE=Path(__file__).resolve().parent
class CastTests(unittest.TestCase):
    def test_registry(self):
        self.assertEqual(len(CAST),22)
        self.assertEqual(len(set(roles)),22)
        self.assertEqual(len({(p.tempo,p.pitch,p.variant) for p in CAST}),22)
        self.assertEqual([x['id'] for x in catalog()],list(range(22)))
        self.assertEqual(json.loads((BASE/'frontend/public/cast-catalog.json').read_text('utf8')),catalog())
    def test_voice_routing_and_stability(self):
        for i,p in enumerate(CAST):
            for language in ('Hindi','English'):
                a=edge_settings(i,language,150,0)
                self.assertEqual(a,edge_settings(i,language,150,0))
                self.assertTrue(a[0].startswith('hi-IN-' if language=='Hindi' else 'en-US-'))
                self.assertGreaterEqual(a[1],-50);self.assertLessEqual(a[1],50)
            self.assertIn(piper_model(i),('hi_IN-pratham-medium','hi_IN-rohan-medium','hi_IN-priyamvada-medium'))
    def test_full_roster_and_assets(self):
        hashes=set()
        for i in range(22):
            for sub in ('frontend/public','dist'):
                with Image.open(BASE/sub/'cast-images'/f'actor{i}.png') as image:
                    self.assertEqual(image.mode,'RGBA');self.assertIsNotNone(image.getbbox())
                    self.assertEqual(image.getpixel((0,0))[3],0)
                with Image.open(BASE/sub/'library'/f'actor{i}.webp') as image:self.assertEqual(image.size,(216,278))
            hashes.add(hashlib.sha256((BASE/'dist'/'cast-images'/f'actor{i}.png').read_bytes()).hexdigest())
        self.assertEqual(len(hashes),22)
    def test_animation_and_customization(self):
        for i in range(22):
            frames=[]
            for time,amp,mood in [(0.1,0,'calm'),(.6,.9,'happy'),(1.2,0,'think')]:
                canvas=Image.new('RGB',(420,440),'white')
                hand=actor(ImageDraw.Draw(canvas),i,210,390,time,amp,mood,'gesture',None,.5)
                self.assertEqual(len(hand),2)
                frames.append(hashlib.sha256(canvas.tobytes()).digest())
            self.assertEqual(len(set(frames)),3)

if __name__=='__main__':unittest.main()
