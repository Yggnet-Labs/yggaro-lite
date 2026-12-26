#!/usr/bin/env python3
"""Private-container A checks. Prints assertions only, never secrets/responses."""
import http.cookiejar,json,os,pwd,secrets,subprocess,time,urllib.request,urllib.error
from pathlib import Path
checks=[]
def ok(name,value):
 assert value,name;checks.append(name);print('PASS',name)
def cmd(*args):return subprocess.check_output(args,text=True).strip()
def env():return dict(line.split('=',1) for line in Path('/etc/yggaro-server.env').read_text().splitlines())
e=env();pw=secrets.token_urlsafe(24)
jar=http.cookiejar.CookieJar();client=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
def request(path,body=None,csrf=None,contenttype='application/json'):
 if isinstance(body,dict):body=json.dumps(body).encode()
 headers={'Content-Type':contenttype}
 if csrf:headers['X-CSRF']=csrf
 r=urllib.request.Request('http://127.0.0.1'+path,data=body,headers=headers)
 try:
  with client.open(r) as res:return res.status,res.read()
 except urllib.error.HTTPError as res:return res.code,res.read()
health=json.loads(request('/healthz')[1]);ok('exact 1.0.7 health/commit',health['version']=='1.0.7' and health['commit']=='0bdd025')
pid=cmd('systemctl','show','yggaro-server','-p','MainPID','--value');status=Path('/proc/'+pid+'/status').read_text();uid=pwd.getpwnam('yggaro').pw_uid
ok('service real uid yggaro',f'Uid:\t{uid}\t{uid}\t{uid}\t{uid}' in status)
for cap in ['CapEff','CapPrm','CapBnd','CapAmb']:
 value=int(next(x.split()[1] for x in status.splitlines() if x.startswith(cap+':')),16);ok(cap+' only bind service',value==0x400)
base={'First':'Test','Last':'Owner','Login':'spravce','Email':'spravce@ukazka.example','Pw':pw}
ok('bootstrap missing 403',request('/api/bootstrap',base)[0]==403)
ok('bootstrap wrong 403',request('/api/bootstrap',{**base,'Token':'incorrect'})[0]==403)
ok('bootstrap correct 200',request('/api/bootstrap',{**base,'Token':e['YGGARO_BOOTSTRAP_TOKEN']})[0]==200)
ok('bootstrap repeat 409',request('/api/bootstrap',{**base,'Token':e['YGGARO_BOOTSTRAP_TOKEN']})[0]==409)
code,data=request('/api/login',{'Email':base['Email'],'Pw':pw});ok('login200',code==200);csrf=json.loads(data)['csrf']
boundary='yggaroTestBoundary';payload=b'Only private fictional attachment.'
body=(f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="hello.txt"\r\nContent-Type: text/plain\r\n\r\n'.encode()+payload+f'\r\n--{boundary}--\r\n'.encode())
code,data=request('/api/files',body,csrf,'multipart/form-data; boundary='+boundary);ok('attachment upload200',code==200);fid=json.loads(data)['id'];code,data=request('/api/files/'+fid);ok('attachment original bytes200',code==200 and data==payload)
# Runtime-only private fixture for B/C reuse; no credential copied to receipt.
Path('/root/private-fixture.json').write_text(json.dumps({'pw':pw,'file_id':fid,'payload':payload.decode()}));Path('/root/private-fixture.json').chmod(0o600)
subprocess.run(['install','-d','-m','700','-o','yggaro','-g','yggaro','/var/lib/yggaro/acceptance'],check=True)
for args in [['-backup','/var/lib/yggaro/acceptance/yggaro.db'],['-data','/var/lib/yggaro/acceptance','-verify-restore'],['-export','/var/lib/yggaro/acceptance/export.zip']]:
 r=subprocess.run(['yggaro-admin',*args],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True);ok('maintenance '+args[-2]+' exit0',r.returncode==0)
for p in Path('/var/lib/yggaro').rglob('*'):
 ok('owner/mode '+str(p.relative_to('/var/lib/yggaro')),p.stat().st_uid==uid and p.stat().st_mode&0o777==(0o700 if p.is_dir() else 0o600))
# Secret matches only counts; no full log lines, no credential argv.
journal=cmd('journalctl','--since','today','-o','cat');ok('whole journal secret matches0',all(secret not in journal for secret in e.values()))
# Negative missing passphrase actual systemd start then restoration.
subprocess.run(['systemctl','stop','yggaro-server'],check=True)
original=Path('/etc/yggaro-server.env').read_text();Path('/etc/yggaro-server.env').write_text('\n'.join(x for x in original.splitlines() if not x.startswith('YGGARO_DB_PASSPHRASE='))+'\n')
subprocess.run(['systemctl','start','yggaro-server'],stdout=subprocess.PIPE,stderr=subprocess.PIPE);time.sleep(1)
ok('missing passphrase failed78 no restarts',cmd('systemctl','show','yggaro-server','-p','ExecMainStatus','--value')=='78' and cmd('systemctl','show','yggaro-server','-p','NRestarts','--value')=='0')
Path('/etc/yggaro-server.env').write_text(original);subprocess.run(['systemctl','reset-failed','yggaro-server'],check=True);subprocess.run(['systemctl','start','yggaro-server'],check=True);time.sleep(.5);ok('restored active',cmd('systemctl','is-active','yggaro-server')=='active')
# Missing token uses fresh data and same accepted unit controls, never live DB.
subprocess.run(['systemctl','stop','yggaro-server'],check=True);data=Path('/var/lib/yggaro');data.rename('/var/lib/yggaro-saved-a');data.mkdir(mode=0o700);os.chown(data,uid,pwd.getpwnam('yggaro').pw_gid)
Path('/etc/yggaro-server.env').write_text('\n'.join(x for x in original.splitlines() if not x.startswith('YGGARO_BOOTSTRAP_TOKEN='))+'\n')
subprocess.run(['systemctl','start','yggaro-server'],stdout=subprocess.PIPE,stderr=subprocess.PIPE);time.sleep(.5)
ok('empty DB missing token failed78 no restarts',cmd('systemctl','show','yggaro-server','-p','ExecMainStatus','--value')=='78' and cmd('systemctl','show','yggaro-server','-p','NRestarts','--value')=='0')
data.rename('/var/lib/yggaro-missing-token');Path('/var/lib/yggaro-saved-a').rename(data);Path('/etc/yggaro-server.env').write_text(original)
subprocess.run(['systemctl','reset-failed','yggaro-server'],check=True);subprocess.run(['systemctl','start','yggaro-server'],check=True)
print('TOTAL',len(checks),'PASS; ACME/external TLS NOT_RUN; private loopback only')
