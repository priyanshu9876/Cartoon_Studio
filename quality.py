from media_tools import tool
import subprocess,json,hashlib,re
def check(path,f,duration):
 movie=path/'movie.mp4'
 data=json.loads(subprocess.check_output([tool('ffprobe'),'-v','error','-show_streams','-show_format','-of','json',str(movie)]))
 v=next(s for s in data['streams'] if s['codec_type']=='video')
 a=next(s for s in data['streams'] if s['codec_type']=='audio')
 w,h=v['width'],v['height'];num,den=map(int,v['avg_frame_rate'].split('/'))
 issues=[]
 if abs(float(v['duration'])-float(a['duration']))>.3:issues.append('AV duration mismatch')
 if min(w,h)!=f.height or abs(num/den-f.fps)>.15:issues.append('Resolution or fps mismatch')
 if abs(float(v['duration'])-duration)>.3:issues.append('Incomplete timeline')
 if f.target and abs(duration-f.target)>.02*f.target:issues.append('Outside target by over 2%')
 if not (path/'cover.jpg').exists():issues.append('Missing cover')
 if (path/'hi.srt').read_text('utf8').count(' --> ')!=len(f.scenes):issues.append('Subtitle count')
 if len({s.text.strip() for s in f.scenes})!=len(f.scenes):issues.append('Repeated line')
 r=subprocess.run([tool('ffmpeg'),'-v','info','-xerror','-threads','2','-i',str(movie),'-vf','scale=320:-2,blackdetect=d=1,freezedetect=d=4','-af','silencedetect=n=-45dB:d=3,volumedetect','-f','null','-'],stderr=subprocess.PIPE,text=True)
 if r.returncode:issues.append('Decode error')
 for token,label in [('black_start:','Black frames'),('freeze_start:','Frozen picture'),('silence_start:','Long silence'),('max_volume: 0.0','Peak at ceiling')]:
  if token in r.stderr:issues.append(label)
 with movie.open('rb') as fp:digest=hashlib.file_digest(fp,'sha256').hexdigest()
 from audit import loudness
 stats=loudness(movie)
 if stats['input_tp'] is None or stats['input_tp']>-1:issues.append('Check true peak')
 if stats['input_i'] is None or not -16.5<=stats['input_i']<=-14:issues.append('Check programme loudness')
 report=dict(audio=stats,avDifferenceMs=round(abs(float(v['duration'])-float(a['duration']))*1000),seconds=duration,bytes=movie.stat().st_size,sha=digest,issues=issues,resolution=f'{w} × {h}',fps=num/den)
 (path/'quality.json').write_text(json.dumps(report))
 return report
