# Aktualizace Yggaro Lite Server z 1.0.8 na 1.0.9

[English](upgrade-109.md) · [Čeština](upgrade-109.cs.md)

Postup platí pro standardní samostatnou instalaci 1.0.8 na Ubuntu 24.04 (Linux amd64) se službou `yggaro-server` pod účtem `yggaro`. Pro jinou výchozí verzi nebo upravenou instalaci použijte postup ověřený pro svou konfiguraci.

Naplánujte odstávku a do dokončení kontroly pozastavte přístup uživatelů i integrací, které zapisují data. Ponechte si přístup pro vlastní kontroly. Na `/srv`, `/opt` a `/var/lib` potřebujete volné místo na zálohu, novou aplikaci a kopie pro obnovu. Před odstávkou si vyberte jeden záznam s dokumentem nebo přílohou a jeden bez. Zapište si u nich název, popis, umístění a úplnou adresu každého dokumentu (i s mezerami a parametry), u záznamu bez dokumentu prázdný seznam. S těmito poznámkami budete porovnávat po povýšení i po návratu.

## 1. Ověřte vydání a výchozí instalaci

Projděte oddíly 1 až 3 [instalačního návodu 1.0.9](install.cs.md). Ověří celou veřejnou sadu, ověří všech deset souborů kitu včetně `ASSETS.json` a připraví `build-a/`. Potom pokračujte tady. Příkazy níže spouštějte v Bash z téže pracovní složky. Doplňte skutečnou HTTPS adresu `/healthz` a očekávanou hodnotu `/etc/machine-id` ze správy vybraného serveru.

```bash
export HEALTH_URL='https://lite.example.com/healthz'
export UPGRADE_MACHINE_ID='<machine-id>'
export KIT_DIR="$PWD/installation-109" BUNDLE="$PWD/build-a"
export INSTALL_SHA='c03f6a64bcc975a1626f26806ef5c5ef99c7743fc0d1fb9f849509e033edb695'
export SUMS_SHA='ef89cf3128b1958e01dad28a26a453325f72a9dd16c689c836e7aba2c6bfffa2'
export ASSETS_SHA
ASSETS_SHA=$(awk '
  NF == 2 && $2 == "installation-109/ASSETS.json" { print $1; count++ }
  END { if (count != 1) exit 1 }
' installation-109.sha256) || unset ASSETS_SHA

bash <<'VERIFY_UPGRADE_109'
set -euo pipefail

: "${KIT_DIR:?installation kit path is required}"
: "${BUNDLE:?bundle path is required}"
: "${INSTALL_SHA:?installer digest is required}"
: "${ASSETS_SHA:?ASSETS.json digest is required}"
: "${SUMS_SHA:?SHA256SUMS digest is required}"
: "${HEALTH_URL:?health URL is required}"
[[ "$ASSETS_SHA" =~ ^[0-9a-f]{64}$ ]] || { printf '%s\n' 'STOP: published installation kit is pending' >&2; exit 1; }

case "$HEALTH_URL" in
    https://*/healthz|http://127.0.0.1/healthz) ;;
    *) printf '%s\n' 'STOP: supply the HTTPS health URL or local loopback endpoint' >&2; exit 1 ;;
esac
[[ "${UPGRADE_MACHINE_ID:-}" =~ ^[0-9a-f]{32}$ ]] || { printf '%s\n' 'STOP: supply the expected machine ID' >&2; exit 1; }
test "$(cat /etc/machine-id)" = "$UPGRADE_MACHINE_ID"

old_binary_sha=a551c7ba151c9aeef2e51b70dfea87f33b5ccbc62cdb3441048fde6796913844
admin_sha=cbf58c165b61f502f6a3a249b356195c1bc6aa6291f5d0b0d802e5f52f438614
old_source=78813c0f8b44789f7a066be9f4f781ef811aa08e

check_sha() {
    local expected="$1"
    local path="$2"
    local observed
    [[ "$expected" =~ ^[0-9a-f]{64}$ ]]
    observed=$(sha256sum -- "$path")
    test "${observed%% *}" = "$expected"
}

test "$(systemctl is-active yggaro-server)" = active
test "$(systemctl show --property=User --value yggaro-server)" = yggaro
test "$(systemctl show --property=Group --value yggaro-server)" = yggaro
check_sha "$old_binary_sha" /opt/yggaro/yggaro-server
check_sha "$admin_sha" /usr/local/sbin/yggaro-admin
curl --disable --fail --silent --show-error --max-time 10 "$HEALTH_URL" |
    python3 -I -B -c '
import json, sys
d = json.load(sys.stdin)
known = sys.argv[1]
if d.get("status") != "ok" or d.get("version") != "1.0.8" or d.get("commit") not in (known[:7], known[:8], known):
    raise SystemExit("STOP: health endpoint did not confirm the expected 1.0.8")
' "$old_source"

check_sha "$INSTALL_SHA" "$KIT_DIR/install.py"
check_sha "$ASSETS_SHA" "$KIT_DIR/ASSETS.json"
check_sha "$SUMS_SHA" "$BUNDLE/SHA256SUMS"
python3 -I -B "$KIT_DIR/install.py" --check --bundle "$BUNDLE"
printf '%s\n' 'PASS: installed 1.0.8 and target bundle verified'
VERIFY_UPGRADE_109
```

Pokračujte po hlášení `PASS: installed 1.0.8 and target bundle verified`. Pokud některá kontrola selže, ponechte službu beze změny.

## 2. Zastavte službu a ověřte zálohu

Tento blok vytvoří soukromou kopii aplikace, databáze, příloh, klíčů, konfigurace a jednotky služby. Ověří obsah i čitelnost databáze původní binárkou pod účtem služby. Zapište si čas pořízení, verzi, ze které kopie vznikla (1.0.8), a vypsanou cestu k záloze.

```bash
: "${UPGRADE_MACHINE_ID:?expected machine ID is required}"
sudo -- bash -s -- "$UPGRADE_MACHINE_ID" <<'BACKUP_108'
set -euo pipefail

machine_id=$1
service=yggaro-server
application=/opt/yggaro
data=/var/lib/yggaro
keys=/var/lib/yggaro-keys
envfile=/etc/yggaro-server.env
unit=/etc/systemd/system/yggaro-server.service
backups=/srv

stop() { printf 'STOP: %s\n' "$*" >&2; exit 1; }

[[ "$machine_id" =~ ^[0-9a-f]{32}$ ]] || stop 'invalid machine ID'
test "$(cat /etc/machine-id)" = "$machine_id" || stop 'unexpected machine ID'
test "$(systemctl is-active "$service")" = active || stop 'the original service is not running'
test "$(systemctl show --property=User --value "$service")" = yggaro || stop 'unexpected service user'
test "$(systemctl show --property=Group --value "$service")" = yggaro || stop 'unexpected service group'
test "$(systemctl show --property=FragmentPath --value "$service")" = "$unit" || stop 'unexpected service unit path'
test -z "$(systemctl show --property=DropInPaths --value "$service")" || stop 'unexpected service overrides'
for source in "$application" "$data" "$keys" "$envfile" "$unit"; do
    test -e "$source" || stop "missing input $source"
    special=$(find "$source" ! -type f ! -type d -print -quit)
    test -z "$special" || stop "unsupported file type in $source"
done
test -f "$data/yggaro.db" || stop 'database is missing'
if test -e "$data/files"; then
    test -d "$data/files" || stop 'attachments path is not a directory'
fi
test "$(stat -c '%u:%a' "$envfile")" = 0:600 || stop 'unexpected environment file permissions'
binary=$(sha256sum -- "$application/yggaro-server")
test "${binary%% *}" = a551c7ba151c9aeef2e51b70dfea87f33b5ccbc62cdb3441048fde6796913844 ||
    stop 'original 1.0.8 binary changed'

checkpoint=$(mktemp -d "$backups/yggaro-u109.XXXXXXXX")
chmod 0750 "$checkpoint"
chgrp yggaro "$checkpoint"
install -d -o root -g yggaro -m 0750 "$checkpoint/preimage"
printf 'Private backup: %s\n' "$checkpoint"

systemctl stop "$service"
test "$(systemctl show --property=ActiveState --value "$service")" = inactive || stop 'service did not stop'
test ! -s "$data/yggaro.db-wal" || stop 'database has an outstanding write-ahead log'
cp -a -- "$application" "$checkpoint/preimage/application"
cp -a -- "$data" "$checkpoint/preimage/data"
cp -a -- "$keys" "$checkpoint/preimage/keys"
cp -a -- "$envfile" "$checkpoint/preimage/yggaro-server.env"
cp -a -- "$unit" "$checkpoint/preimage/yggaro-server.service"

diff -qr -- "$application" "$checkpoint/preimage/application" >/dev/null || stop 'application copy differs'
diff -qr -- "$data" "$checkpoint/preimage/data" >/dev/null || stop 'data or attachments copy differs'
diff -qr -- "$keys" "$checkpoint/preimage/keys" >/dev/null || stop 'key directory copy differs'
cmp -s -- "$envfile" "$checkpoint/preimage/yggaro-server.env" || stop 'environment file copy differs'
cmp -s -- "$unit" "$checkpoint/preimage/yggaro-server.service" || stop 'unit copy differs'

(
    umask 077
    cd "$checkpoint"
    find preimage -type f -print0 | LC_ALL=C sort -z | xargs -0 -r sha256sum -- > PRIVATE-SHA256SUMS
    sha256sum --check --status PRIVATE-SHA256SUMS
)

systemd-run --quiet --wait --pipe --collect --uid=yggaro --gid=yggaro \
    -p UMask=0077 -p "EnvironmentFile=$checkpoint/preimage/yggaro-server.env" \
    -p "Environment=YGGARO_KEYS=$checkpoint/preimage/keys" \
    "$checkpoint/preimage/application/yggaro-server" -data "$checkpoint/preimage/data" -verify-restore </dev/null
(
    cd "$checkpoint"
    sha256sum --check --status PRIVATE-SHA256SUMS
)
printf '%s\n' 'PASS: backup and database verified, service stopped'
BACKUP_108
```

Pokračujte po hlášení `PASS: backup and database verified, service stopped`. Kopii uložte do chráněného úložiště mimo server včetně údajů potřebných k obnově podle [návodu k zálohám](backup-restore.md). Obsah souboru prostředí, klíče a zálohu neposílejte do chatu ani do výpisů. Při chybě zálohy aktualizaci ukončete. Zkontrolujte stav služby a pokračujte s původní 1.0.8 až po potvrzení, že se její soubory nezměnily. Zůstala-li služba zastavená, spusťte ji potom příkazem `sudo systemctl start yggaro-server`.

## 3. Povýšení a kontrola

Nahraďte ukázkovou cestu skutečnou cestou vypsanou v oddílu 2. Blok znovu ověří kit i sadu v soukromé kopii, připraví aplikaci, vymění její adresář a přezkouší zdraví služby.

```bash
export UPGRADE_BACKUP='/srv/yggaro-u109.REPLACE_ME'
export UPGRADE_ACTION=upgrade
```

```bash
sudo -- bash -s -- "${UPGRADE_MACHINE_ID:?}" "${UPGRADE_BACKUP:?}" "${UPGRADE_ACTION:?}" \
    "${HEALTH_URL:?}" "${KIT_DIR:-}" "${BUNDLE:-}" "${INSTALL_SHA:-}" \
    "${ASSETS_SHA:-}" "${SUMS_SHA:-}" <<'CHANGE_109'
set -euo pipefail

machine_id=$1
checkpoint=$2
action=$3
health_url=$4
kit=$5
bundle=$6
install_sha=$7
assets_sha=$8
sums_sha=$9
service=yggaro-server
application=/opt/yggaro
data=/var/lib/yggaro
keys=/var/lib/yggaro-keys
envfile=/etc/yggaro-server.env
unit=/etc/systemd/system/yggaro-server.service
old_source=78813c0f8b44789f7a066be9f4f781ef811aa08e
new_source=25372e46ca82035372f92fdbbc494d4e472fffa8
old_binary_sha=a551c7ba151c9aeef2e51b70dfea87f33b5ccbc62cdb3441048fde6796913844

stop() { printf 'STOP: %s\n' "$*" >&2; exit 1; }

check_sha() {
    local expected="$1"
    local path="$2"
    local observed
    [[ "$expected" =~ ^[0-9a-f]{64}$ ]] || stop 'invalid expected digest'
    observed=$(sha256sum -- "$path")
    test "${observed%% *}" = "$expected" || stop "digest mismatch for $path"
}

check_health() {
    local version="$1"
    local source="$2"
    local deadline=$((SECONDS + 90))
    until curl --disable --fail --silent --show-error --max-time 4 "$health_url" |
        python3 -I -B -c '
import json, sys
d = json.load(sys.stdin)
version, source = sys.argv[1:]
if d.get("status") != "ok" or d.get("version") != version or d.get("commit") not in (source[:7], source[:8], source):
    raise SystemExit(1)
print("healthz: {} ({})".format(d.get("version"), d.get("commit")))
' "$version" "$source"
    do
        (( SECONDS < deadline )) || stop "health endpoint did not confirm version $version"
        sleep 2
    done
}

test "$action" = upgrade || test "$action" = rollback || stop 'unknown action'
[[ "$machine_id" =~ ^[0-9a-f]{32}$ ]] || stop 'invalid machine ID'
test "$(cat /etc/machine-id)" = "$machine_id" || stop 'unexpected machine ID'
[[ "$checkpoint" =~ ^/srv/yggaro-u109[.][a-zA-Z0-9]{8}$ ]] || stop 'unexpected backup path'
test -d "$checkpoint" && test ! -L "$checkpoint" || stop 'backup is missing'
test "$(stat -c '%u:%a' "$checkpoint")" = 0:750 || stop 'unexpected backup owner or permissions'
(
    cd "$checkpoint"
    sha256sum --check --status PRIVATE-SHA256SUMS
) || stop 'backup changed or is incomplete'
cmp -s "$envfile" "$checkpoint/preimage/yggaro-server.env" || stop 'service environment changed'
cmp -s "$unit" "$checkpoint/preimage/yggaro-server.service" || stop 'service unit changed'
test -z "$(systemctl show --property=DropInPaths --value "$service")" || stop 'service override configuration changed'
check_sha "$old_binary_sha" "$checkpoint/preimage/application/yggaro-server"

if test "$action" = upgrade; then
    test "$(systemctl show --property=ActiveState --value "$service")" = inactive || stop 'service must remain stopped after backup'
    diff -qr -- "$application" "$checkpoint/preimage/application" >/dev/null || stop 'application changed since backup'
    diff -qr -- "$data" "$checkpoint/preimage/data" >/dev/null || stop 'data changed since backup'
    diff -qr -- "$keys" "$checkpoint/preimage/keys" >/dev/null || stop 'key directory changed since backup'

    stage=$(mktemp -d /opt/.yggaro-u109-upgrade.XXXXXXXX)
    install -d -m 0700 "$stage/kit" "$stage/bundle"
    install -m 0600 "$kit/install.py" "$stage/kit/install.py"
    install -m 0600 "$kit/ASSETS.json" "$stage/kit/ASSETS.json"
    files=(LICENSE NOTICE PROVENANCE.json SBOM.cdx.json THIRD-PARTY-NOTICES.md VERSION.txt yggaro-server-linux-amd64)
    for name in "${files[@]}" SHA256SUMS; do
        test -f "$bundle/$name" && test ! -L "$bundle/$name" || stop "regular file is missing $name"
        install -m 0600 "$bundle/$name" "$stage/bundle/$name"
    done
    check_sha "$install_sha" "$stage/kit/install.py"
    check_sha "$assets_sha" "$stage/kit/ASSETS.json"
    check_sha "$sums_sha" "$stage/bundle/SHA256SUMS"
    python3 -I -B "$stage/kit/install.py" --check --bundle "$stage/bundle"

    cp -a -- "$application" "$stage/next"
    for name in "${files[@]}"; do
        case "$name" in
            yggaro-server-linux-amd64)
                install -o root -g root -m 0755 "$stage/bundle/$name" "$stage/next/yggaro-server"
                ;;
            *)
                install -o root -g root -m 0644 "$stage/bundle/$name" "$stage/next/$name"
                ;;
        esac
    done
    candidate_sha=$(sha256sum -- "$stage/bundle/yggaro-server-linux-amd64")
    check_sha "${candidate_sha%% *}" "$stage/next/yggaro-server"
    printf 'Upgrade staging directory: %s\n' "$stage"
    mv -T -- "$application" "$stage/previous"
    mv -T -- "$stage/next" "$application"
    check_sha "${candidate_sha%% *}" "$application/yggaro-server"
    systemctl start "$service"
    check_health 1.0.9 "$new_source"
    printf '%s\n' 'PASS: verified 1.0.9 is running'
else
    app_stage=$(mktemp -d /opt/.yggaro-u109-restore.XXXXXXXX)
    data_stage=$(mktemp -d /var/lib/.yggaro-u109-restore.XXXXXXXX)
    cp -a -- "$checkpoint/preimage/application" "$app_stage/application"
    cp -a -- "$checkpoint/preimage/data" "$data_stage/data"
    cp -a -- "$checkpoint/preimage/keys" "$data_stage/keys"
    diff -qr -- "$checkpoint/preimage/application" "$app_stage/application" >/dev/null || stop 'staged application differs'
    diff -qr -- "$checkpoint/preimage/data" "$data_stage/data" >/dev/null || stop 'staged data differs'
    diff -qr -- "$checkpoint/preimage/keys" "$data_stage/keys" >/dev/null || stop 'staged key directory differs'

    systemctl stop "$service"
    if ! systemctl reset-failed "$service"; then
        printf 'systemd reset-failed did not succeed; checking service state\n' >&2
    fi
    test "$(systemctl show --property=ActiveState --value "$service")" = inactive || stop 'service did not stop'
    printf 'Preserved state: %s a %s\n' "$app_stage" "$data_stage"
    for live in "$application" "$data" "$keys"; do
        if test -e "$live" || test -L "$live"; then
            test -d "$live" && test ! -L "$live" || stop "unsupported existing path $live"
        fi
    done
    for kind in application data keys; do
        case "$kind" in
            application) live=$application; staged=$app_stage ;;
            data) live=$data; staged=$data_stage ;;
            keys) live=$keys; staged=$data_stage ;;
        esac
        if test -d "$live"; then
            mv -T -- "$live" "$staged/previous-$kind"
        fi
        mv -T -- "$staged/$kind" "$live"
        diff -qr -- "$checkpoint/preimage/$kind" "$live" >/dev/null || stop "restored copy differs for $kind"
    done
    check_sha "$old_binary_sha" "$application/yggaro-server"
    systemctl start "$service"
    check_health 1.0.8 "$old_source"
    printf '%s\n' 'PASS: restored 1.0.8 is running'
fi
CHANGE_109
```

Při čekání na start služby se mohou krátce opakovat hlášky `Connection refused` a `JSONDecodeError`. Pokud blok skončí `PASS`, služba kontrolou prošla. Když kontrola po povýšení skončí `STOP` nebo se `PASS` neobjeví, přejděte k návratu.

Po hlášení `PASS: verified 1.0.9 is running` načtěte stránku znovu a porovnejte oba vybrané záznamy s poznámkami: název, popis, umístění, úplnou adresu dokumentu i prázdný seznam. Přílohu nebo dokument otevřete. Přístup uživatelů a integrací obnovte až po shodě verze i dat. Při jakémkoli rozdílu nebo chybě STOP: přístup neobnovujte a přejděte k návratu.

### Přístupy po povýšení

Účtům, které jsou při prvním spuštění 1.0.9 zablokované nebo smazané, server dřívější přihlášení, přístupy AI asistentů a párování zruší a zapíše to do bezpečnostního logu. Účty, které jste dřív zablokovali a zase odblokovali, nepozná. Chcete-li jim zrušit přístup, znovu je zablokujte a odblokujte. Další kroky jsou v [poznámkách k vydání](releases/1.0.9.cs.md#co-udělat-po-aktualizaci).

## 4. Návrat na 1.0.8

Ponechte zastavený přístup uživatelů. Použijte ověřenou zálohu z tohoto pokusu. Návrat obnoví data z okamžiku zálohy. Novější data přesune stranou pro ruční dohledání. Původní nastavení a jednotka musí souhlasit se zálohou.

```bash
export UPGRADE_ACTION=rollback
```

Zopakujte **druhý blok příkazů z oddílu 3**, který začíná `sudo -- bash`. Proměnná `UPGRADE_BACKUP` musí stále ukazovat na stejnou zálohu. V novém terminálu nastavte znovu i `HEALTH_URL` a `UPGRADE_MACHINE_ID`. Vrátí adresáře aplikace, dat a klíčů a zkontroluje zdraví a otisk 1.0.8. Po hlášení `PASS: restored 1.0.8 is running` načtěte stránku znovu a porovnejte oba vybrané záznamy s poznámkami: název, popis, umístění, úplnou adresu dokumentu i prázdný seznam. Přílohu nebo dokument otevřete. Přístup uživatelů a integrací obnovte až po shodě verze i dat. Při jakémkoli rozdílu STOP: přístup neobnovujte, nic neupravujte a ponechte zálohu i odložený stav. Zapsané cesty k záloze a odloženému stavu ponechte k dispozici do vyřešení příčiny.

**Po návratu zkontrolujte přístupy.** Obnovená záloha vrátí i přihlášení, tokeny a souhlasy platné v okamžiku zálohy a verze 1.0.8 je po odblokování účtu znovu uzná. Účty, které jste po záloze zablokovali, zablokujte znovu a jejich přístupy odvolejte v **Administrace → Práva → Aktivní přístupy** (odškrtněte „Jen účty bez lokálního TOTP“, označte řádky účtu a zvolte „Odvolat vybrané“).
