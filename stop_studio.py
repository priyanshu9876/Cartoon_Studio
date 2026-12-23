from pathlib import Path
import psutil
base=Path(__file__).resolve().parent
pid=base/'studio.pid'
if pid.exists():
 try:
  process=psutil.Process(int(pid.read_text()))
  if Path(process.cwd()).resolve()!=base or not any(Path(v).name=='run.py' for v in process.cmdline()):
   raise SystemExit('Could not verify Studio. Use Ctrl+C in its window.')
  process.terminate()
  process.wait(12)
 except psutil.NoSuchProcess:pass
 pid.unlink(missing_ok=True)
