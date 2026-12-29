# Instalace Yggaro Lite Server 1.0.8

[English](install-108.md) · [Čeština](install-108.cs.md)

Pro nový server Ubuntu 24.04, Linux/amd64. Zdroj této sady je `78813c0f8b44789f7a066be9f4f781ef811aa08e`. Existující instanci 1.0.7 aktualizujte podle [návodu k aktualizaci](upgrade-108.cs.md). Instalátor spouští správce a služba běží pod účtem `yggaro`.

## 1. Ověřte vydávací sadu

Do nové pracovní složky uložte deset souborů z [vydání 1.0.8](https://github.com/Yggnet-Labs/yggaro-lite/releases/tag/v1.0.8) pod `release/`. Kontroly popisuje [návod na ověření vydání](https://github.com/Yggnet-Labs/yggaro-lite/blob/v1.0.8/docs/release-verification.cs.md). Připravte veřejné DNS, ponechte přístup přes SSH a pro vestavěné TLS zpřístupněte porty TCP 80 a 443.

Z pracovní složky zkontrolujte přesný soupis a devět souborů proti otiskům níže. Při neshodě zastavte a nespouštějte instalaci. Vydání 1.0.8 není digitálně podepsané; otisky odhalí poškozené nebo jiné stažení.

```bash
bash -euo pipefail <<'VERIFY_108'
cd release
printf '%s  %s\n' \
  'ac1cb7d66277c8163335227802d99cf1fd12fd17d350d0ffe57ee8cbd3dfd1d2' SHA256SUMS \
  'a551c7ba151c9aeef2e51b70dfea87f33b5ccbc62cdb3441048fde6796913844' yggaro-server-linux-amd64 | sha256sum --strict -c -
sha256sum --strict -c SHA256SUMS
VERIFY_108
```

## 2. Ověřte instalační kit

V pracovní složce, kde leží `release/`, stáhněte z veřejné značky `v1.0.8` [složku `installation-108/`](installation-108/) a [soupis instalačního kitu](installation-108.sha256):

```bash
bash -euo pipefail <<'DOWNLOAD_KIT_108'
curl -fL -o yggaro-lite-docs-1.0.8.tar.gz https://github.com/Yggnet-Labs/yggaro-lite/archive/refs/tags/v1.0.8.tar.gz
tar -xzf yggaro-lite-docs-1.0.8.tar.gz --strip-components=2 yggaro-lite-1.0.8/docs/installation-108 yggaro-lite-1.0.8/docs/installation-108.sha256
DOWNLOAD_KIT_108
```

Pokračujte, až kontrola potvrdí všech deset souborů včetně `installation-108/ASSETS.json`.

```bash
bash -euo pipefail <<'VERIFY_KIT_108'
if grep -q '^PENDING_RELEASE_1_0_8_ASSETS ' installation-108.sha256; then
  printf '%s\n' 'STOP: published installation kit is pending' >&2
  exit 1
fi
test "$(wc -l < installation-108.sha256)" -eq 10
sha256sum --strict -c installation-108.sha256
VERIFY_KIT_108
```

## 3. Připravte sedm souborů pro instalátor

Veřejný `SHA256SUMS` pokrývá devět souborů. Instalátor používá sedm a očekává soupis ze svého kitu. V nové podsložce `build-a/` se zkopírují ověřené soubory a soupis komponent dostane jméno `SBOM.cdx.json`. Veřejné soubory zůstanou v `release/`.

```bash
bash -euo pipefail <<'PREPARE_108'
mkdir build-a
cp -- release/{LICENSE,NOTICE,PROVENANCE.json,THIRD-PARTY-NOTICES.md,VERSION.txt,yggaro-server-linux-amd64} build-a/
cp -- release/yggaro-server-linux-amd64.cdx.json build-a/SBOM.cdx.json
cp -- installation-108/SHA256SUMS.release build-a/SHA256SUMS
(cd build-a && sha256sum --strict -c SHA256SUMS)
python3 -B installation-108/install.py --check --bundle "$PWD/build-a"
PREPARE_108
```

## 4. Nainstalujte a spusťte službu

Před spuštěním nastavte vlastní doménu a e-mail. Příkaz nastaví `umask 022` až uvnitř `sudo`, aby účet služby mohl vstoupit do adresáře programu.

```bash
sudo sh -c 'umask 022; exec python3 -B "$@"' sh installation-108/install.py \
  --bundle "$PWD/build-a" --domain lite.example.com --email admin@example.com
```

Instalátor službu nespouští. Passphrase z `/etc/yggaro-server.env` bezpečně uložte mimo server. Passphrase ani bootstrap token nepřepisujte do chatu, logu či snímku obrazovky. Potom spusťte službu.

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now yggaro-server
sudo systemctl status yggaro-server
```

## 5. Ověřte výsledek

Použijte vlastní doménu. Očekávejte `status: ok`, verzi `1.0.8`, commit `78813c0`, uživatele `yggaro` a shodný otisk programu. Adresář programu má režim 0755, soubor prostředí 0600, adresáře dat a klíčů 0700. Průvodce otevřete až přes funkční HTTPS; první přihlášení popisuje postup pod příkazy.

```bash
timeout 90 bash -c 'until curl -fsS https://lite.example.com/healthz; do sleep 3; done'
ps -o user= -p "$(systemctl show -p MainPID --value yggaro-server)"
sudo stat -c '%a %U:%G %n' /opt/yggaro /etc/yggaro-server.env /var/lib/yggaro /var/lib/yggaro-keys
printf '%s  %s\n' \
  'a551c7ba151c9aeef2e51b70dfea87f33b5ccbc62cdb3441048fde6796913844' /opt/yggaro/yggaro-server | sha256sum --strict -c -
```

Když příkazy projdou, založte prvního správce:

1. V prohlížeči otevřete `https://lite.example.com`, tedy doménu, kterou jste zadali do `--domain`. Ukáže se **První spuštění**, databáze je prázdná.
2. Aktivační token je na serveru v souboru `/etc/yggaro-server.env`, na řádku `YGGARO_BOOTSTRAP_TOKEN`. Soubor smí číst jen root. Když správce založit nejde, pokračujte podle [řešení potíží](troubleshooting.cs.md#nejde-založit-prvního-správce).
3. Vyplňte jméno, příjmení, e-mail, dvakrát heslo (nejméně 10 znaků) a aktivační token. Klikněte na **Vytvořit superadministrátora**.
4. Ukáže se okno **Obnovovací kódy**. Uložte si kódy na bezpečné místo mimo server a klikněte na **Mám uloženo**. Potom vidíte **Přehled** bez zakázek, vpravo nahoře své jméno s rolí `superadmin` a vlevo nahoře verzi `v1.0.8`.

Pokud služba po instalaci nestartuje, [zkontrolujte práva adresáře programu](troubleshooting.cs.md#server-nenastartuje). Zálohu, obnovu a export spouštějte přes `yggaro-admin`; cílový adresář musí být přístupný účtu `yggaro`.

## Odinstalace se zachováním dat

Následující příkaz z ověřeného kitu odstraní službu, program a pomocníka. Zachová data, klíče, konfigurační soubor s passphrase, zálohy i účet služby.

```bash
sudo python3 -B installation-108/uninstall.py
```
