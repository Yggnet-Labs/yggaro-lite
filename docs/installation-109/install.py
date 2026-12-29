#!/usr/bin/env python3
"""Install exact seven-file 1.0.9 bundle on a NEW host. Never updates an instance.
Missing/hash-changed assets, wrong provenance, existing paths or root service
account => STOP before writes. No download, restart, purchase or public publish.
Offline test mode is private loopback HTTP only, not production TLS acceptance.
"""
import argparse,hashlib,json,os,pwd,re,secrets,shutil,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
EXPECTED_SOURCE='25372e46ca82035372f92fdbbc494d4e472fffa8'
EXPECTED_TAG_OBJECT='11071e75ddce2f91906f85ceeb8e26fa5cea8edc'
NAMES={'LICENSE','NOTICE','PROVENANCE.json','SBOM.cdx.json','THIRD-PARTY-NOTICES.md','VERSION.txt','yggaro-server-linux-amd64'}
# Unbound preparation is deliberately unusable, even for --check.
FILES={};MANIFEST=None
def fail(msg):raise SystemExit('STOP: '+msg)
def pins():
 p=HERE/'ASSETS.json'
 if p.is_symlink() or not p.is_file():fail('pins path')
 d=json.loads(p.read_text())
 if d.get('status')!='BOUND' or d.get('source')!=EXPECTED_SOURCE or d.get('version')!='1.0.9' or d.get('tag_object')!=EXPECTED_TAG_OBJECT:fail('final 109 pins not bound')
 for k in ['manifest_sha256','tag_object','reader_verdict_sha256']:
  if not isinstance(d.get(k),str) or not re.fullmatch('[a-f0-9]{40}' if k=='tag_object' else '[a-f0-9]{64}',d[k]):fail('pin '+k)
 rows=d.get('assets',[])
 if not isinstance(rows,list) or len(rows)!=7 or {x.get('file') for x in rows}!=NAMES:fail('exact seven pins')
 files={}
 for row in rows:
  if not re.fullmatch('[a-f0-9]{64}',row.get('sha256','')) or type(row.get('bytes')) is not int or row['bytes']<=0:fail('asset pin shape')
  files[row['file']]=row['sha256']
 return d,files

def verify(bundle):
 global FILES,MANIFEST
 d,files=pins();FILES=files;MANIFEST=d['manifest_sha256']
 if bundle.is_symlink() or not bundle.is_dir():fail('bundle must be a real directory')
 for name,pin in {**files,'SHA256SUMS':MANIFEST}.items():
  p=bundle/name
  if p.is_symlink() or not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=pin:fail('asset pin '+name)
 rows=(bundle/'SHA256SUMS').read_text().splitlines()
 expected={v+'  '+k for k,v in files.items()}
 if len(rows)!=7 or set(rows)!=expected:fail('exact manifest membership')
 for row in d['assets']:
  if (bundle/row['file']).stat().st_size!=row['bytes']:fail('asset size '+row['file'])
 prov=json.loads((bundle/'PROVENANCE.json').read_text());bom=json.loads((bundle/'SBOM.cdx.json').read_text())
 if prov.get('tag')!='v1.0.9' or prov.get('cleanTree') is not True or prov.get('mode')!='release' or prov.get('goVersion')!='go version go1.26.12 linux/amd64':fail('release provenance')
 if prov.get('commit') not in (EXPECTED_SOURCE,EXPECTED_SOURCE[:7],EXPECTED_SOURCE[:8]) or prov.get('version')!='1.0.9':fail('provenance identity')
 if bom.get('metadata',{}).get('component',{}).get('version')!='v1.0.9':fail('exact tag SBOM')
 return True
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--bundle',type=Path,required=True);ap.add_argument('--check',action='store_true');ap.add_argument('--domain');ap.add_argument('--email');ap.add_argument('--offline-loopback-test',action='store_true');a=ap.parse_args()
 verify(a.bundle)
 if a.check:print('PASS: exact manifest + seven assets');return
 if os.geteuid()!=0:fail('root required for installation; runtime will be unprivileged')
 if a.offline_loopback_test:
  if a.domain or a.email:fail('offline mode cannot use public domain')
 elif not a.domain or not a.email or not re.fullmatch(r'[a-z0-9.-]+',a.domain) or '.' not in a.domain or not re.fullmatch(r'[A-Za-z0-9_.+@-]+',a.email) or '@' not in a.email:fail('domain/email required, literal safe characters only')
 paths=['/opt/yggaro','/var/lib/yggaro','/var/lib/yggaro-keys','/etc/yggaro-server.env','/etc/systemd/system/yggaro-server.service','/usr/local/sbin/yggaro-admin']
 if any(os.path.lexists(p) for p in paths):fail('existing install/data/env/unit/helper; use separately accepted upgrade')
 try:
  u=pwd.getpwnam('yggaro')
  if u.pw_uid==0 or u.pw_gid==0:fail('yggaro must be an unprivileged account')
 except KeyError:
  subprocess.run(['useradd','--system','--user-group','--home-dir','/var/lib/yggaro','--no-create-home','--shell','/usr/sbin/nologin','yggaro'],check=True);u=pwd.getpwnam('yggaro')
 for p in ['/var/lib/yggaro','/var/lib/yggaro-keys']:
  Path(p).mkdir(mode=0o700);os.chown(p,u.pw_uid,u.pw_gid)
 Path('/opt/yggaro').mkdir(mode=0o755)
 for name in FILES:
  dest=Path('/opt/yggaro')/('yggaro-server' if name=='yggaro-server-linux-amd64' else name)
  shutil.copyfile(a.bundle/name,dest);dest.chmod(0o755 if name=='yggaro-server-linux-amd64' else 0o644)
 # Never print credentials or place them in argv; exclusive root-only secret file.
 with open('/etc/yggaro-server.env','x',opener=lambda path,flags:os.open(path,flags,0o600)) as f:
  f.write('YGGARO_DB_PASSPHRASE='+secrets.token_hex(32)+'\nYGGARO_BOOTSTRAP_TOKEN='+secrets.token_hex(16)+'\n')
 unit=(HERE/'yggaro-server.service.in').read_text()
 if a.offline_loopback_test:
  unit=unit.replace('-domain @DOMAIN@ -acme-email @EMAIL@','-listen 127.0.0.1:80')
 else:unit=unit.replace('@DOMAIN@',a.domain).replace('@EMAIL@',a.email)
 Path('/etc/systemd/system/yggaro-server.service').write_text(unit)
 shutil.copyfile(HERE/'yggaro-admin','/usr/local/sbin/yggaro-admin');Path('/usr/local/sbin/yggaro-admin').chmod(0o755)
 print('Installed; secrets not displayed. Back up passphrase privately before starting.')
 print('Then: systemctl daemon-reload; systemctl enable --now yggaro-server')
if __name__=='__main__':main()
