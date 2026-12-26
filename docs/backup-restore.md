# Backup and restore

A useful backup includes a consistent database snapshot, attachments, the key directory and an independently stored passphrase.

```bash
sudo bash <<'BACKUP'
set -eu
install -d -m 700 -o yggaro -g yggaro /srv/backup
yggaro-admin -backup /srv/backup/yggaro.db
if [ -L /var/lib/yggaro/files ]; then
  printf '%s\n' 'Unexpected attachment path: /var/lib/yggaro/files' >&2
  exit 1
elif [ -d /var/lib/yggaro/files ]; then
  tar -C /var/lib/yggaro -czf /srv/backup/files.tgz files
elif [ -e /var/lib/yggaro/files ]; then
  printf '%s\n' 'Unexpected attachment path: /var/lib/yggaro/files' >&2
  exit 1
else
  tar -czf /srv/backup/files.tgz --files-from /dev/null
fi
tar -C /var/lib -czf /srv/backup/yggaro-keys.tgz yggaro-keys
BACKUP
```

On a standard installation with no uploaded attachments, the `files` directory may not exist yet. In that case the backup includes an empty attachment archive and still saves the key directory. If you expect attachments, confirm their configured location before treating an empty archive as valid.

`yggaro-admin` (see [install guide](install.md#5-verify-the-installation)) runs the command under the service account with the service's secrets, so the passphrase never appears on a command line. `-backup` is consistent and works while the instance is running.

Copy artifacts off the instance. Store `YGGARO_DB_PASSPHRASE` separately.

`-verify-restore` reads a standalone database snapshot without modifying it.
It rejects a nonempty `yggaro.db-wal`, rather than silently checking an older
main file. Use the snapshot produced by `-backup`; never delete a live WAL
to make the check pass. A missing source database is an error, not a new
instance. A zero exit does not check attachment files or business completeness.

Restore only into an isolated directory first:

```bash
sudo install -d -m 700 -o yggaro -g yggaro /srv/restore /srv/restore/yggaro
sudo install -m 600 -o yggaro -g yggaro /srv/backup/yggaro.db /srv/restore/yggaro/yggaro.db
sudo tar -C /srv/restore/yggaro -xzf /srv/backup/files.tgz
sudo tar -C /srv/restore -xzf /srv/backup/yggaro-keys.tgz
sudo chown -R yggaro:yggaro /srv/restore
sudo systemd-run --quiet --wait --pipe --collect --uid=yggaro --gid=yggaro \
  -p UMask=0077 -p EnvironmentFile=/etc/yggaro-server.env \
  /usr/bin/env YGGARO_KEYS=/srv/restore/yggaro-keys \
  /opt/yggaro/yggaro-server -data /srv/restore/yggaro -verify-restore
```

The command reads the verification settings from `/etc/yggaro-server.env` and explicitly points the server at the restored key directory. For a recovery drill, use a separate test machine. For a passphrase-based installation, use the independently stored passphrase in that machine’s protected environment file. For a legacy installation using a local key, preserve its original key mode and restore its original key material on the test machine. Keep other copies of the key out of the test environment so a successful check demonstrates recovery from the backup.

A zero exit proves technical readability, not business completeness. Record version, timestamp, hashes and drill result. Test restoration regularly.
