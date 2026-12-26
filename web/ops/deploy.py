import sys,tarfile,io,subprocess,argparse
from pathlib import Path
def package():
 data=io.BytesIO()
 with tarfile.open(mode='w:gz',fileobj=data) as z:
  for p in [Path('web')/n for n in ['app.py','agent.md','seed.json','index.html']]+list(Path('web/assets').glob('*'))+list(Path('web/ops').glob('*.service'))+list(Path('web/ops').glob('*.timer'))+[Path('web/ops/nginx.conf'),Path('web/ops/domain.py')]:
   if p.is_symlink() or not p.is_file():raise Exception(str(p))
   if '--lite' in sys.argv and p.suffix in ('.csv','.docx','.pdf','.png','.jpg','.woff2'):continue
   raw=p.read_bytes()
   if p.suffix in ('.service','.timer','.conf','.md','.js','.css','.html','.py'):raw=raw.decode('utf-8-sig').replace('\r\n','\n').encode()
   info=tarfile.TarInfo(p.relative_to('web').as_posix());info.size=len(raw);info.mode=0o644;z.addfile(info,io.BytesIO(raw))
 return data.getvalue()

if __name__=='__main__':
 parser=argparse.ArgumentParser(description='Update an existing, provisioned Shizheng server over SSH')
 parser.add_argument('target',help='user@host or OpenSSH config alias')
 parser.add_argument('--lite',action='store_true',help='skip large static resources')
 args=parser.parse_args()
 def remote(command,payload):
  subprocess.run(['ssh','-T','--',args.target,command],input=payload,check=True)
 remote('set -e; sudo -n test -s /etc/shizheng.env; sudo -n test -s /etc/shizheng-domain.env; sudo -n tar -xzmf - --no-same-owner -C /opt/shizheng/site',package())
 remote('sudo -n sh -s',Path('web/ops/install.sh').read_bytes())
