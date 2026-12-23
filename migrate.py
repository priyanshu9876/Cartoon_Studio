"""Import a stopped legacy installation into a fresh, empty Studio directory."""
import sqlite3,shutil,sys,os
from pathlib import Path
from dotenv import load_dotenv
from engine import Film
base=Path(__file__).resolve().parent
os.chdir(base)
load_dotenv()
if len(sys.argv)!=2:raise SystemExit('Supply the old projects folder as one argument.')
source=Path(sys.argv[1]).resolve()
dest=Path(os.environ.get('STUDIO_OUTPUT') or 'projects').expanduser().resolve()
if (base/'studio.pid').exists() or (source.parent/'studio.pid').exists():raise SystemExit('Stop both installations first.')
if dest.exists() or source in dest.parents or dest in source.parents:raise SystemExit('Choose a fresh installation. Destination must be absent and separate.')
if not (source/'studio.db').is_file():raise SystemExit('Missing studio.db. Select the old projects folder.')
if any(p.is_symlink() or getattr(p,'is_junction',lambda:False)() for p in source.rglob('*')):raise SystemExit('Use a projects folder without links or junctions.')
stage=dest.with_name(dest.name+'.importing')
shutil.copytree(source,stage)
with sqlite3.connect(stage/'studio.db') as con:
 if con.execute('pragma integrity_check').fetchone()[0]!='ok':raise SystemExit('Database failed integrity checks.')
 rows=con.execute('select id,film from jobs').fetchall()
 invalid=[]
 for key,film in rows:
  try:Film.model_validate_json(film)
  except ValueError:invalid.append(key)
 con.execute("update jobs set status='paused' where status in ('queued','running','pausing')")
 con.execute("update jobs set status='cancelled' where status='stopping'")
 tables={r[0] for r in con.execute("select name from sqlite_master where type='table'")}
 if 'plans' in tables:con.execute('update plans set paused=1')
 if 'policy' in tables:con.execute('delete from policy')
con.close()
stage.rename(dest)
print('Copied',len(rows),'jobs. Automation disabled. Unreadable scripts retained:',invalid)
