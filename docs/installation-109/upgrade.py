#!/usr/bin/env python3
"""Finite root 1.0.1 -> exact 1.0.9 self-host drill; explicit backup/migrate/rollback.
Never retries or automatically rolls back. Only use on the named isolated #70
host or an independently accepted customer maintenance plan. Backup contains
secrets; never attach it to receipts. Downgrade restores the complete preimage.
"""
import argparse,hashlib,json,os,pwd,shutil,subprocess
from pathlib import Path
from install import verify,fail,HERE
DATA=Path('/var/lib/yggaro');KEYS=Path('/var/lib/yggaro-keys');ENV=Path('/etc/yggaro-server.env');BIN=Path('/opt/yggaro/yggaro-server');UNIT=Path('/etc/systemd/system/yggaro-server.service')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(*args,env=None):
 r=subprocess.run(args,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 if r.returncode:fail('command failed '+args[0]+' exit '+str(r.returncode)+'; inspect private stderr on host')
 return r.stdout
def environment(envfile,keys):
 result=os.environ.copy();result['YGGARO_KEYS']=str(keys)
 for line in envfile.read_text().splitlines():
  if line and not line.startswith('#'):
   k,v=line.split('=',1)
   if k not in ['YGGARO_DB_PASSPHRASE','YGGARO_BOOTSTRAP_TOKEN','YGGARO_ALLOW_LOCAL_KEY']:fail('unexpected environment variable in finite upgrade scope '+k)
   result[k]=v
 return result
def source_tree():
 return {str(p):digest(p) for t in [DATA,KEYS] for p in t.rglob("*") if p.is_file()}
def nonsymlinks(p):
 if p.is_symlink():fail('symlink in controlled path')
 for f in p.rglob('*'):
  if f.is_symlink():fail('symlink in controlled tree')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('action',choices=['backup','migrate','rollback']);ap.add_argument('--backup',type=Path,required=True);ap.add_argument('--bundle',type=Path);ap.add_argument('--confirm-isolated-test-host',action='store_true');a=ap.parse_args();b=a.backup
 if not a.confirm_isolated_test_host or os.geteuid()!=0:fail('explicit isolated-host acknowledgement and root required')
 if not b.is_absolute() or b.is_symlink() or b==Path('/'):fail('private absolute backup path required')
 for p in [DATA,KEYS]:
  if not p.is_dir():fail('missing expected data/key tree')
  nonsymlinks(p)
 for p in [ENV,BIN,UNIT]:
  if not p.is_file() or p.is_symlink():fail('missing/symlink controlled file')
 if a.action=='backup':
  if b.exists():fail('backup output exists')
  version=run(str(BIN),'-version').decode()
  if 'Server 1.0.1 (' not in version:fail('this legacy fixture procedure is restricted to 1.0.1')
  b.mkdir(mode=0o700,parents=False)
  run('systemctl','stop','yggaro-server')
  # Frozen app, then consistent DB snapshot plus attachments and matching secrets.
  run(str(BIN),'-data',str(DATA),'-backup',str(b/'yggaro.db'),env=environment(ENV,KEYS))
  for src,name in [(ENV,'env'),(BIN,'binary'),(UNIT,'unit')]:shutil.copyfile(src,b/name);(b/name).chmod(0o600)
  shutil.copytree(KEYS,b/'keys');shutil.copytree(DATA/'files',b/'files')
  verifydir=b/'restore-check';verifydir.mkdir(mode=0o700);shutil.copyfile(b/'yggaro.db',verifydir/'yggaro.db')
  run(str(BIN),'-data',str(verifydir),'-verify-restore',env=environment(b/'env',b/'keys'))
  files={str(p.relative_to(b)):digest(p) for p in b.rglob('*') if p.is_file()}
  (b/'PROOF.json').write_text(json.dumps({'old_version':version.strip(),'restore_exit':0,'files':files,'frozen_source_tree':source_tree()},indent=2)+'\n');(b/'PROOF.json').chmod(0o600)
  print('PASS: frozen legacy snapshot readable; backup private; service remains stopped');return
 if not (b/'PROOF.json').is_file():fail('verified backup proof missing; running service not stopped')
 proof=json.loads((b/'PROOF.json').read_text())
 if proof['restore_exit']!=0:fail('backup not accepted')
 for rel,h in proof['files'].items():
  if not (b/rel).is_file() or (b/rel).is_symlink() or digest(b/rel)!=h:fail('backup changed; no service stop')
 if a.action=='migrate':
  if not a.bundle:fail('exact bundle required')
  verify(a.bundle) # pin failure before stopping a running legacy service
  if digest(BIN)!=proof['files']['binary'] or digest(ENV)!=proof['files']['env'] or digest(UNIT)!=proof['files']['unit']:fail('live legacy binary/env/unit drift')
  if source_tree()!=proof['frozen_source_tree']:fail('frozen data/key tree changed since backup')
  # Freeze data must still match the backup: restarting legacy between steps is STOP.
  state=subprocess.run(['systemctl','is-active','yggaro-server'],stdout=subprocess.PIPE,stderr=subprocess.PIPE).stdout.strip()
  if state!=b'inactive':fail('legacy service must remain stopped after snapshot')
  lines=[line for line in UNIT.read_text().splitlines() if line.startswith('ExecStart=')]
  if len(lines)!=1 or not lines[0].startswith('ExecStart=/opt/yggaro/yggaro-server '):fail('unsupported legacy unit')
  try:u=pwd.getpwnam('yggaro')
  except KeyError:
   run('useradd','--system','--user-group','--home-dir',str(DATA),'--no-create-home','--shell','/usr/sbin/nologin','yggaro');u=pwd.getpwnam('yggaro')
  if u.pw_uid==0 or u.pw_gid==0:fail('root service account')
  for tree in [DATA,KEYS]:
   for p in [tree,*tree.rglob('*')]:os.chown(p,u.pw_uid,u.pw_gid);p.chmod(0o700 if p.is_dir() else 0o600)
  shutil.copyfile(a.bundle/'yggaro-server-linux-amd64',BIN);BIN.chmod(0o755)
  # Keep preflight-validated ExecStart; do not guess a hostname.
  new=(HERE/'yggaro-server.service.in').read_text();new='\n'.join(lines[0] if x.startswith('ExecStart=') else x for x in new.splitlines())+'\n';UNIT.write_text(new)
  shutil.copyfile(HERE/'yggaro-admin','/usr/local/sbin/yggaro-admin');Path('/usr/local/sbin/yggaro-admin').chmod(0o755)
  run('systemctl','daemon-reload');print('PASS: migrated nonroot files/unit, NOT started; explicit local-key consent if applicable');return
 # Complete DB preimage restores future-schema safety, rather than assuming
 # binary-only downgrade works after arbitrary 1.0.9 writes.
 if (DATA.parent/'yggaro.after-106').exists() or (KEYS.parent/'yggaro-keys.after-106').exists():fail('rollback preservation destinations exist')
 run('systemctl','stop','yggaro-server')
 DATA.rename(DATA.parent/'yggaro.after-106');KEYS.rename(KEYS.parent/'yggaro-keys.after-106')
 DATA.mkdir(mode=0o700);shutil.copyfile(b/'yggaro.db',DATA/'yggaro.db');(DATA/'yggaro.db').chmod(0o600)
 shutil.copytree(b/'files',DATA/'files');shutil.copytree(b/'keys',KEYS)
 for src,dest in [('env',ENV),('binary',BIN),('unit',UNIT)]:shutil.copyfile(b/src,dest)
 ENV.chmod(0o600);BIN.chmod(0o755);UNIT.chmod(0o644)
 run('systemctl','daemon-reload');run('systemctl','reset-failed','yggaro-server');print('PASS: complete legacy DB/files/keys/env/binary/unit restored; NOT started')
if __name__=='__main__':main()
