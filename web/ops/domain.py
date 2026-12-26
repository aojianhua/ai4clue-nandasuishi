"""Activate a validated HTTPS hostname, keeping the IP working during DNS setup."""
from pathlib import Path
import subprocess as sp
import os, time, tempfile
from ipaddress import IPv4Address
import re

host = os.environ['SITE_DOMAIN']
ip = str(IPv4Address(os.environ['SITE_IP']))
if not re.fullmatch(r'[a-z0-9-]+(?:\.[a-z0-9-]+)+',host):
    raise ValueError('Invalid domain')
www = 'www.' + host
base = Path('/etc/shizheng-acme/live')
conf = Path('/etc/nginx/sites-available/shizheng.conf')
root = Path('/opt/shizheng/site/ops')
certbot = ['/opt/shizheng/runtime/bin/certbot','certonly','--webroot','-w','/var/www/shizheng-acme','-n','--agree-tos','--register-unsafely-without-email','--config-dir','/etc/shizheng-acme','--work-dir','/var/lib/shizheng-cert','--logs-dir','/var/log/shizheng-cert']
def ready(name):
    for rr in ['A','AAAA']:
        result=sp.run(['dig','+time=4','+tries=1','+short',name,rr],capture_output=True,text=True)
        if result.returncode or set(result.stdout.split())!=({ip} if rr=='A' else set()):
            return False
    return True
def issue(name):
    cert=base/name/'fullchain.pem'
    if cert.exists():
        return True
    if not ready(name):
        print('Awaiting DNS for',name)
        return False
    marker=Path('/var/lib/shizheng-cert')/('last-try-'+name)
    if marker.exists() and time.time()-marker.stat().st_mtime < 3600:
        return False
    marker.touch()
    sp.run(certbot+['--cert-name',name,'-d',name],check=True)
    return cert.exists()
def render(active,alias):
    source=(root/'nginx.conf').read_text()
    template=source.replace('SITE_IP',ip).replace('SITE_DOMAIN',host)
    if not active:
        return template
    block=template[template.index(' client_max_body_size'):template.rindex('}')]
    block=block.replace('proxy_set_header Host '+ip+';', 'proxy_set_header Host '+host+';')
    redirect=' return 308 https://'+host+'$request_uri;'
    template=template.replace('return 301 https://'+ip,'return 308 https://'+host)
    template=template.replace(' location / { return 503; }',' location / {'+redirect+' }')
    # Allow an existing IP-based contributor to copy their own local token.
    template=template.replace(' location / {\n  limit_req', ' location = / {'+redirect+' }\n location /c/ {'+redirect+' }\n location /pending/ {'+redirect+' }\n location = /admin {'+redirect+' }\n location / {\n  limit_req')
    template=template.replace('proxy_set_header Host '+ip+';', 'proxy_set_header Host '+host+';')
    for name in ([host,www] if alias else [host]):
        template+='\nserver {\n listen 443 ssl;\n server_name '+name+';\n ssl_certificate '+str(base/name/'fullchain.pem')+';\n ssl_certificate_key '+str(base/name/'privkey.pem')+';\n'+(block if name==host else redirect)+'\n}\n'
    return template
def atomic(path,data):
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        f.write(data)
    os.chmod(f.name,0o644)
    os.replace(f.name,path)
def apply(text):
    prev=conf.read_bytes() if conf.exists() else b''
    if prev == text.encode():
        return
    atomic(conf,text.encode())
    try:
        sp.run(['nginx','-t'],check=True)
        sp.run(['systemctl','reload','nginx'],check=True)
    except Exception:
        atomic(conf,prev)
        raise
    print('Updated HTTPS routes')
if __name__=='__main__':
    active=(base/host/'fullchain.pem').exists()
    alias=(base/www/'fullchain.pem').exists()
    apply(render(active,alias))
    if issue(host):
        apply(render(True,alias))
        if issue(www):
            apply(render(True,True))
            sp.run(['systemctl','disable','--now','shizheng-domain.timer'],check=True)
