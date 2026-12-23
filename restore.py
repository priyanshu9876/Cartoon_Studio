"""Restore a trusted local backup with server stopped, retaining original files."""
import sys,shutil,sqlite3,os,time
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()
if Path('studio.pid').exists():raise SystemExit('Stop Studio before restoring.')
source=Path(sys.argv[1]).resolve()
with sqlite3.connect(source.as_uri()+'?mode=ro',uri=True) as con:
 assert con.execute('pragma integrity_check').fetchone()[0]=='ok'
 con.execute('select id,film from jobs limit 1')
dest=Path(os.environ.get('STUDIO_OUTPUT') or 'projects').expanduser()/'studio.db'
dest.parent.mkdir(parents=True,exist_ok=True)
if dest.exists():shutil.copy2(dest,dest.with_suffix('.previous-'+str(time.time_ns())))
temp=dest.with_suffix('.restore')
shutil.copyfile(source,temp)
with sqlite3.connect(temp) as con:
 for table in ('policy','plans'):
  if con.execute("select 1 from sqlite_master where type='table' and name=?",(table,)).fetchone():
   con.execute('delete from policy' if table=='policy' else 'update plans set paused=1')
temp.replace(dest)
print('Restored. Automation disabled. Keep the matching media folders.')
