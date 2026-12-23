import os,socket,uvicorn,psutil
from pathlib import Path
from dotenv import load_dotenv
if __name__=='__main__':
 os.chdir(Path(__file__).resolve().parent)
 load_dotenv()
 pid=Path('studio.pid')
 if pid.exists() and pid.read_text().isdigit() and psutil.pid_exists(int(pid.read_text())):
  raise SystemExit('Studio may already be running. Check studio.url.txt before restarting.')
 for port in range(8080,8100):
  sock=socket.socket()
  try:sock.bind(('127.0.0.1',port))
  except OSError:
   sock.close()
   continue
  break
 else:raise SystemExit('No free local port between 8080 and 8099')
 pid.write_text(str(os.getpid()))
 try:
  url=f'http://127.0.0.1:{port}'
  Path('studio.url.txt').write_text(url)
  print('Open',url,flush=True)
  uvicorn.Server(uvicorn.Config('app:app',host='127.0.0.1',port=port)).run(sockets=[sock])
 finally:
  sock.close()
  pid.unlink(missing_ok=True)
