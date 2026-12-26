#!/usr/bin/env python3
"""Execute real pinned legacy root fixtures then upgrade/negative/rollback B+C.
Private disposable container only. Prints checks, never credential bodies.
"""
import hashlib,http.cookiejar,json,os,secrets,shutil,subprocess,time,urllib.error,urllib.request
from pathlib import Path
H=Path('/root/installation-108');checks=[]
def ok(name,value):assert value,name;checks.append(name);print('PASS',name,flush=True)
def run(*args):return subprocess.check_output(args,text=True).strip()
def proc(*args):return subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
def fresh(label,localkey):
 proc('systemctl','stop','yggaro-server')
 for name in ['yggaro','yggaro-keys']:
  p=Path('/var/lib')/name
  if p.exists():p.rename(p.with_name(name+'-before-'+label))
  p.mkdir(mode=0o700)
 for n in ['yggaro.after-106','yggaro-keys.after-106']:
  p=Path('/var/lib')/n
  if p.exists():p.rename(p.with_name(n+'-before-'+label))
 token=secrets.token_hex(16);password=secrets.token_urlsafe(24)
 env='YGGARO_BOOTSTRAP_TOKEN='+token+'\n'
 if not localkey:env+='YGGARO_DB_PASSPHRASE='+secrets.token_hex(32)+'\n'
 Path('/etc/yggaro-server.env').write_text(env)
 shutil.copyfile('/root/server-101','/opt/yggaro/yggaro-server');Path('/opt/yggaro/yggaro-server').chmod(0o755)
 unit='''[Unit]
Description=Private legacy root fixture
[Service]
ExecStart=/opt/yggaro/yggaro-server -listen 127.0.0.1:80 -data /var/lib/yggaro
EnvironmentFile=/etc/yggaro-server.env
Environment=YGGARO_KEYS=/var/lib/yggaro-keys
UMask=0077
'''
 Path('/etc/systemd/system/yggaro-server.service').write_text(unit);proc('systemctl','daemon-reload');proc('systemctl','reset-failed','yggaro-server');proc('systemctl','start','yggaro-server');time.sleep(.5)
 jar=http.cookiejar.CookieJar();client=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
 def request(path,body=None,csrf=None,ctype='application/json'):
  if isinstance(body,dict):body=json.dumps(body).encode()
  headers={'Content-Type':ctype}
  if csrf:headers['X-CSRF']=csrf
  req=urllib.request.Request('http://127.0.0.1'+path,data=body,headers=headers)
  try:
   with client.open(req) as r:return r.code,r.read()
  except urllib.error.HTTPError as r:return r.code,r.read()
 ok(label+' real old version',json.loads(request('/healthz')[1])['version']=='1.0.1')
 body={'First':'Test','Last':'Upgrade','Login':'spravce','Email':'spravce@ukazka.example','Pw':password,'Token':token}
 ok(label+' old bootstrap',request('/api/bootstrap',body)[0]==200)
 def login():
  code,data=request('/api/login',{'Email':body['Email'],'Pw':password});ok(label+' login200',code==200);return json.loads(data)['csrf']
 csrf=login();boundary='privateBC';payload=b'Legacy attachment continuity.'
 upload=f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="legacy.txt"\r\nContent-Type: text/plain\r\n\r\n'.encode()+payload+f'\r\n--{boundary}--\r\n'.encode()
 code,data=request('/api/files',upload,csrf,'multipart/form-data; boundary='+boundary);ok(label+' old attachment',code==200);fid=json.loads(data)['id']
 def readable(version):
  ok(label+' health '+version,json.loads(request('/healthz')[1])['version']==version);login();code,data=request('/api/files/'+fid);ok(label+' preserved attachment',code==200 and data==payload)
 return request,readable
Path('/srv/backup').mkdir(exist_ok=True)
for label,local in [('B',False),('C',True)]:
 request,readable=fresh(label,local)
 keys_before={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in Path('/var/lib/yggaro-keys').rglob('*.key')}
 if local:ok('C existing local key present',len(keys_before)>0)
 missing=proc('python3',str(H/'upgrade.py'),'migrate','--backup','/srv/backup/absent','--bundle','/root/build-a','--confirm-isolated-test-host')
 ok(label+' missing backup fails before service stop',missing.returncode!=0 and run('systemctl','is-active','yggaro-server')=='active')
 backup='/srv/backup/pre106-'+label
 ok(label+' backup readable real old',proc('python3',str(H/'upgrade.py'),'backup','--backup',backup,'--confirm-isolated-test-host').returncode==0)
 # Resume only to demonstrate corrupted manifest fails before stopping it.
 proc('systemctl','start','yggaro-server');shutil.copytree('/root/build-a','/root/bad-bundle-'+label);Path('/root/bad-bundle-'+label+'/SHA256SUMS').write_text('tampered\n')
 bad=proc('python3',str(H/'upgrade.py'),'migrate','--backup',backup,'--bundle','/root/bad-bundle-'+label,'--confirm-isolated-test-host')
 ok(label+' bad checksums fail before service stop',bad.returncode!=0 and run('systemctl','is-active','yggaro-server')=='active')
 # Snapshot cannot be reused after resuming legacy: new backup after stop required.
 proc('systemctl','stop','yggaro-server')
 backup2='/srv/backup/pre106-'+label+'-final'
 ok(label+' fresh final backup',proc('python3',str(H/'upgrade.py'),'backup','--backup',backup2,'--confirm-isolated-test-host').returncode==0)
 Path('/var/lib/yggaro/unexpected-drift').write_text('drift')
 drift=proc('python3',str(H/'upgrade.py'),'migrate','--backup',backup2,'--bundle','/root/build-a','--confirm-isolated-test-host')
 ok(label+' frozen data drift rejected',drift.returncode!=0 and b'frozen data/key tree changed' in drift.stderr)
 Path('/var/lib/yggaro/unexpected-drift').unlink()
 result=proc('python3',str(H/'upgrade.py'),'migrate','--backup',backup2,'--bundle','/root/build-a','--confirm-isolated-test-host');ok(label+' exact migrate',result.returncode==0)
 proc('systemctl','start','yggaro-server');time.sleep(.5)
 if local:
  ok('C without local-key consent refused78',run('systemctl','show','yggaro-server','-p','ExecMainStatus','--value')=='78')
  with open('/etc/yggaro-server.env','a') as f:f.write('YGGARO_ALLOW_LOCAL_KEY=1\n')
  proc('systemctl','reset-failed','yggaro-server');proc('systemctl','start','yggaro-server');time.sleep(.5)
  after={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in Path('/var/lib/yggaro-keys').rglob('*.key')};ok('C key sha unchanged',after==keys_before)
 readable('1.0.8')
 uid=run('id','-u','yggaro');pid=run('systemctl','show','yggaro-server','-p','MainPID','--value');ok(label+' migrated nonroot',Path('/proc/'+pid+'/status').read_text().split('Uid:\t')[1].split()[0]==uid)
 ok(label+' restore/export maintenance',proc('yggaro-admin','-export','/var/lib/yggaro/export-after.zip').returncode==0)
 ok(label+' complete rollback preimage',proc('python3',str(H/'upgrade.py'),'rollback','--backup',backup2,'--confirm-isolated-test-host').returncode==0)
 proc('systemctl','start','yggaro-server');time.sleep(.5);readable('1.0.1')
 print(label,'complete',flush=True)
print('TOTAL',len(checks),'PASS; old ELF is private rebuilt v1.0.1 fixture, not a new public release')
