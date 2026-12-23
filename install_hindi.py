"""Optional, explicit model installation. Check downloaded bytes before activation."""
import hashlib,sys,urllib.request
from pathlib import Path
root=Path(__file__).resolve().parent
def install():
 dest=root/'voices'
 dest.mkdir(exist_ok=True)
 for entry in (root/'hindi-sha256.txt').read_text().splitlines():
  digest,name=entry.split()
  voice=name.split('-')[1]
  path=dest/name
  if path.exists():
   if hashlib.sha256(path.read_bytes()).hexdigest()==digest:continue
   raise SystemExit(f'{name} differs. Move the existing file to a backup before retrying.')
  print('Downloading',name,flush=True)
  tmp=path.with_suffix(path.suffix+'.partial')
  urllib.request.urlretrieve(f'https://huggingface.co/rhasspy/piper-voices/resolve/main/hi/hi_IN/{voice}/medium/{name}',tmp)
  if hashlib.sha256(tmp.read_bytes()).hexdigest()!=digest:
   raise SystemExit('Checksum mismatch. File was not installed. Check the upstream release.')
  tmp.replace(path)
 print('Hindi voices verified. Reload Studio.')
if __name__=='__main__':
 print('Optional download (~182 MiB). Read licenses/pratham.md, priyamvada.md and rohan.md first.')
 print('Dataset terms include non-commercial restrictions. Check rights before publishing.')
 if input('Type YES to install for local evaluation: ').strip()=='YES':install()
