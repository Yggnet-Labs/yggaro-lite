#!/usr/bin/env python3
"""Named disposable test container only: exact reinstall guard, TLS binds, uninstall."""
import hashlib,json,subprocess,time
from pathlib import Path
H=Path('/root/installation-107');checks=[]
def ok(name,v):assert v,name;checks.append(name);print('PASS',name,flush=True)
def p(*args):return subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
def state():return p('systemctl','is-active','yggaro-server').stdout.strip()
backup='/srv/backup/pre106-final-uninstall'
ok('final legacy backup',p('python3',str(H/'upgrade.py'),'backup','--backup',backup,'--confirm-isolated-test-host').returncode==0)
ok('final migrate',p('python3',str(H/'upgrade.py'),'migrate','--backup',backup,'--bundle','/root/build-a','--confirm-isolated-test-host').returncode==0)
with open('/etc/yggaro-server.env','a') as f:f.write('YGGARO_ALLOW_LOCAL_KEY=1\n')
p('systemctl','start','yggaro-server');time.sleep(.5);ok('final107 active',state()==b'active')
env=Path('/etc/yggaro-server.env');envhash=hashlib.sha256(env.read_bytes()).hexdigest()
r=p('python3',str(H/'install.py'),'--bundle','/root/build-a','--offline-loopback-test')
ok('repeat install stops before env/service change',r.returncode!=0 and hashlib.sha256(env.read_bytes()).hexdigest()==envhash and state()==b'active')
unit=Path('/etc/systemd/system/yggaro-server.service');httpunit=unit.read_text();tlsunit=httpunit.replace('-listen 127.0.0.1:80','-domain test.example.invalid -acme-email owner@example.invalid')
p('systemctl','stop','yggaro-server');unit.write_text(tlsunit);p('systemctl','daemon-reload');p('systemctl','start','yggaro-server');time.sleep(.5)
sockets=p('ss','-ltnp').stdout.decode();ok('built-in TLS binds80and443 without root',':80 ' in sockets and ':443 ' in sockets and state()==b'active')
# No public DNS, ACME, token or external call possible: container has no NIC.
p('systemctl','stop','yggaro-server');unit.write_text(httpunit);p('systemctl','daemon-reload');p('systemctl','start','yggaro-server');time.sleep(.5)
saved={str(f):hashlib.sha256(f.read_bytes()).hexdigest() for t in [Path('/var/lib/yggaro'),Path('/var/lib/yggaro-keys')] for f in t.rglob('*') if f.is_file() and not f.name.endswith(('-wal','-shm'))}
# Stop/checkpoint before recording data invariants: unlinking the program cannot
# promise byte-identical WAL across the legitimate shutdown checkpoint.
p('systemctl','stop','yggaro-server');saved={str(f):hashlib.sha256(f.read_bytes()).hexdigest() for t in [Path('/var/lib/yggaro'),Path('/var/lib/yggaro-keys')] for f in t.rglob('*') if f.is_file()}
ok('uninstall returns0',p('python3',str(H/'uninstall.py')).returncode==0)
ok('uninstall retains envhash',hashlib.sha256(env.read_bytes()).hexdigest()==envhash)
ok('uninstall retains all checkpointed data/key bytes',all(Path(f).exists() and hashlib.sha256(Path(f).read_bytes()).hexdigest()==h for f,h in saved.items()))
ok('uninstall removes only service/program/helper',all(not Path(f).exists() for f in ['/opt/yggaro/yggaro-server','/usr/local/sbin/yggaro-admin','/etc/systemd/system/yggaro-server.service']))
print('TOTAL',len(checks),'PASS; ACME certificate and real public HTTPS remain NOT_RUN')
