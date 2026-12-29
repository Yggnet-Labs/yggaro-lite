# Install Yggaro Lite Server 1.0.9

[English](install.md) · [Čeština](install.cs.md)

For a new Ubuntu 24.04 server on Linux/amd64. This release uses source `25372e46ca82035372f92fdbbc494d4e472fffa8`. To upgrade an existing 1.0.8 instance, follow the [upgrade guide](upgrade-109.md). An administrator runs the installer and the service runs as `yggaro`.

## 1. Verify the release files

Save the ten files from [release 1.0.9](https://github.com/Yggnet-Labs/yggaro-lite/releases/tag/v1.0.9) into `release/` inside a new working directory. The [release verification guide](release-verification.md#verify-the-complete-109-download) explains the checks. Prepare public DNS, keep SSH access and allow TCP ports 80 and 443 for built-in TLS.

From the working directory, verify the exact manifest and nine files against the digests below. Stop if anything differs. 1.0.9 is not digitally signed; the digests detect a damaged or different download.

```bash
bash -euo pipefail <<'VERIFY_109'
cd release
printf '%s  %s\n' \
  '845a2771a8ab4063d860f5ab95a01c4f36a9c8f520370260e7df31c08eea6eec' SHA256SUMS \
  '4c559142edda975be2bc9a14493cc97a4e24a8f6cdfc716e17d73c72cf8bb225' yggaro-server-linux-amd64 | sha256sum --strict -c -
sha256sum --strict -c SHA256SUMS
VERIFY_109
```

## 2. Verify the installation kit

From the working directory that contains `release/`, download the [`installation-109/` directory](installation-109/) and the [installation kit checksums](installation-109.sha256) from the public `v1.0.9` tag:

```bash
bash -euo pipefail <<'DOWNLOAD_KIT_109'
curl -fL -o yggaro-lite-docs-1.0.9.tar.gz https://github.com/Yggnet-Labs/yggaro-lite/archive/refs/tags/v1.0.9.tar.gz
tar -xzf yggaro-lite-docs-1.0.9.tar.gz --strip-components=2 yggaro-lite-1.0.9/docs/installation-109 yggaro-lite-1.0.9/docs/installation-109.sha256
DOWNLOAD_KIT_109
```

Continue once the check confirms all ten files, including `installation-109/ASSETS.json`.

```bash
bash -euo pipefail <<'VERIFY_KIT_109'
if grep -q '^PENDING_RELEASE_1_0_9_ASSETS ' installation-109.sha256; then
  printf '%s\n' 'STOP: published installation kit is pending' >&2
  exit 1
fi
test "$(wc -l < installation-109.sha256)" -eq 10
sha256sum --strict -c installation-109.sha256
VERIFY_KIT_109
```

## 3. Prepare the seven files used by the installer

The public `SHA256SUMS` covers nine files. The installer uses seven and expects the checksum list from its kit. The commands copy the verified files into a new `build-a/` subdirectory and name the inventory `SBOM.cdx.json` there. The public files stay in `release/`.

```bash
bash -euo pipefail <<'PREPARE_109'
mkdir build-a
cp -- release/{LICENSE,NOTICE,PROVENANCE.json,THIRD-PARTY-NOTICES.md,VERSION.txt,yggaro-server-linux-amd64} build-a/
cp -- release/yggaro-server-linux-amd64.cdx.json build-a/SBOM.cdx.json
cp -- installation-109/SHA256SUMS.release build-a/SHA256SUMS
(cd build-a && sha256sum --strict -c SHA256SUMS)
python3 -B installation-109/install.py --check --bundle "$PWD/build-a"
PREPARE_109
```

## 4. Install and start the service

Replace the example domain and email address with your own. The command sets `umask 022` inside `sudo` so the service account can traverse the program directory.

```bash
sudo sh -c 'umask 022; exec python3 -B "$@"' sh installation-109/install.py \
  --bundle "$PWD/build-a" --domain lite.example.com --email admin@example.com
```

The installer leaves the service stopped. Store the passphrase from `/etc/yggaro-server.env` somewhere secure off the server. Keep the passphrase and bootstrap token out of chat, logs and screenshots. Then start the service.

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now yggaro-server
sudo systemctl status yggaro-server
```

## 5. Verify the installation

Use your own domain. Expect `status: ok`, version `1.0.9`, commit `25372e4`, process user `yggaro` and a matching binary checksum. The program directory has mode 0755, the environment file 0600 and the data and key directories 0700. Wait for working HTTPS before opening the setup wizard; the first sign-in is described after the commands.

```bash
timeout 90 bash -c 'until curl -fsS https://lite.example.com/healthz; do sleep 3; done'
ps -o user= -p "$(systemctl show -p MainPID --value yggaro-server)"
sudo stat -c '%a %U:%G %n' /opt/yggaro /etc/yggaro-server.env /var/lib/yggaro /var/lib/yggaro-keys
printf '%s  %s\n' \
  '4c559142edda975be2bc9a14493cc97a4e24a8f6cdfc716e17d73c72cf8bb225' /opt/yggaro/yggaro-server | sha256sum --strict -c -
```

When the commands pass, create the first administrator:

1. Open `https://lite.example.com` in a browser, that is the domain you passed to `--domain`. You see **First run**, the database is empty.
2. The activation token is on the server in `/etc/yggaro-server.env`, on the `YGGARO_BOOTSTRAP_TOKEN` line. Only root can read the file. If you cannot create the administrator, see [troubleshooting](troubleshooting.md#nobody-can-create-the-first-administrator).
3. Fill in first name, last name, e-mail, the password twice (at least 10 characters) and the activation token. Click **Create superadministrator**.
4. A **Recovery codes** window appears. Keep the codes in a safe place away from the server and click **Saved**. You then see **Overview** with no orders, your name with the role `superadmin` at the top right and version `v1.0.9` at the top left.

If the service cannot start, [check the program directory permissions](troubleshooting.md#the-server-will-not-start). Run backup, restore and export through `yggaro-admin`; the destination must be accessible to `yggaro`.

## Uninstall while preserving data

This command from the verified kit removes the service, program and helper. It preserves data, keys, the environment file with the passphrase, backups and the service account.

```bash
sudo python3 -B installation-109/uninstall.py
```
