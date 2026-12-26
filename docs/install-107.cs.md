> Přesná sada pro zdroj 0bdd025b427ff054079e956301c6e3a4e8cf9e87. Instalační kit odpovídá verzi 1.0.7 a ověřuje se úplnými otisky níže. Příkazy jsou určeny pouze pro nový server; aktualizace existující instance má vlastní postup.

# Instalace Yggaro Lite Server 1.0.7

[English](install.md) · [Čeština](install.cs.md)

Serverová edice, nikoli Mesh. Podporovaný cíl Ubuntu 24.04/linux-amd64. Root je potřeba k instalaci; proces běží jako yggaro s jedinou capability CAP_NET_BIND_SERVICE.

1. Připravte nový čistý host, veřejné DNS bez proxy a TCP 80/443; zachovejte SSH. Stávající instance patří do samostatného upgrade postupu.
2. Stáhněte ze stejného GitHub Release binárku, LICENSE, NOTICE, PROVENANCE.json, SBOM.cdx.json, THIRD-PARTY-NOTICES.md, VERSION.txt a SHA256SUMS. Ověřte všech sedm souborů, nikoli ignore-missing:

```bash
bash -euo pipefail <<'CHECK'
printf 'e4bdcba20273323c111fb9f6d619ef43c9a2a42284c443ce224d37a666563006  SHA256SUMS\n' | sha256sum -c -
sha256sum -c SHA256SUMS
CHECK
```

Vydání není podepsané. SHA256SUMS ověřuje integritu, nikoli původ; návod a pin manifestu sdílejí distribuční zdroj. Porovnejte SHA256 binárky s release notes: b80182a6a979528032f0032acf24e134c6aa809d87a7a2dd04c257f42a544d10. Přesný SBOM.cdx.json má SHA256 dfeb0c3b85c4e85230491b09a1d49c99f1713b3ddc27c053d7eb30091765a862 a je také pokryt manifestem.

3. Použijte pomocníky ze stejné veřejné značky v1.0.7 dokumentačního repozitáře, ve složce docs/installation-107. Veřejný export má vlastní historii; interní zdrojový ani instalační commit není veřejná adresa ke stažení. Ze stejného nového pracovního adresáře, kde jsou stažené release soubory, stáhněte a rozbalte pouze instalační složku:

```bash
bash -euo pipefail <<'DOWNLOAD_HELPERS'
curl -fL -o yggaro-lite-docs-1.0.7.tar.gz https://github.com/Yggnet-Labs/yggaro-lite/archive/refs/tags/v1.0.7.tar.gz
tar -xzf yggaro-lite-docs-1.0.7.tar.gz --strip-components=1 yggaro-lite-1.0.7/docs/installation-107
DOWNLOAD_HELPERS
```

Aktuální adresář pak obsahuje SHA256SUMS i docs/installation-107/. Příkazy spusťte z tohoto adresáře; --bundle "$PWD" odkazuje na stažené release soubory. Před spuštěním pomocníka jako root ověřte všechny soubory kitu:

```bash
bash -euo pipefail <<'HELPERS'
printf '3c6af3ed2971e68628a3154c65f858916324bd1f48b781e513fd9a5008347263  docs/installation-107/ASSETS.json\n' | sha256sum -c -
printf 'e4bdcba20273323c111fb9f6d619ef43c9a2a42284c443ce224d37a666563006  docs/installation-107/SHA256SUMS.release\n' | sha256sum -c -
printf '5ecccde3cbce08cd93529848c77d9b4c1f39201c450828b6a1674a68d6b0e686  docs/installation-107/acceptance-a.py\n' | sha256sum -c -
printf 'b6138053da595324b4e5b9e61ba1340d1bfd29b5d9fe24548ef31aabdf8a3cc1  docs/installation-107/acceptance-bc.py\n' | sha256sum -c -
printf 'a42f957e5c5fbc8353fc32b0354dd43c2dc0aa653aca9b6774b57f26307bacb9  docs/installation-107/acceptance-final.py\n' | sha256sum -c -
printf '7895836a4d5eaf1a53f54ca0febd2144905bf763155785a5931d1b669e66e640  docs/installation-107/install.py\n' | sha256sum -c -
printf '10dad88311fcf90ae724468fac0d3a30a76cc134556968d735d46e77f5d80eeb  docs/installation-107/uninstall.py\n' | sha256sum -c -
printf '144d9be412c66d9ac30f5f55261bb85f9975ccdeccda0f1b3e278b18c20f0efe  docs/installation-107/upgrade.py\n' | sha256sum -c -
printf 'cbf58c165b61f502f6a3a249b356195c1bc6aa6291f5d0b0d802e5f52f438614  docs/installation-107/yggaro-admin\n' | sha256sum -c -
printf 'f0185500711f309b16ac8edc42c4579e79dc21200b487bdcd050417024dfbb18  docs/installation-107/yggaro-server.service.in\n' | sha256sum -c -
HELPERS
```

Nahraďte doménu a e-mail svými hodnotami:

```bash
sudo python3 -B docs/installation-107/install.py --bundle "$PWD" --domain lite.example.com --email admin@example.com
```

Instalátor odmítne chybějící či jiný soubor, existující data/env/unit/program a root účet yggaro. Nevypisuje tajemství a službu sám nespouští. Passphrase z /etc/yggaro-server.env bezpečně uchovejte mimo host; její hodnotu ani bootstrap token nedávejte do chatu, logu či nahrávání obrazovky. Potom:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now yggaro-server
sudo systemctl status yggaro-server
timeout 90 bash -c 'until curl -fsS https://lite.example.com/healthz; do sleep 3; done'
```

Při prvním startu server nemusí hned přijímat spojení; poslední řádek to zkouší nejvýš 90 sekund a pak skončí chybou.

4. Ověřte verzi 1.0.7, commit 0bdd025, proces jako yggaro, práva 0600/0700 a platný certifikát. V HTTPS průvodci bezpečně zadejte bootstrap token. Zálohu/obnovu/export spouštějte pouze přes yggaro-admin; adresář cíle musí patřit yggaro. Verify-restore pracuje nad snapshotem, nikoli živým WAL.
5. Ověřte instalaci bez výpisu souboru prostředí či tajemství:

```bash
curl -fsS https://lite.example.com/healthz
ps -o user= -p "$(systemctl show -p MainPID --value yggaro-server)"
sudo stat -c '%a %U:%G %n' /etc/yggaro-server.env /var/lib/yggaro /var/lib/yggaro-keys
```

Health odpověď musí hlásit status ok, verzi 1.0.7 a commit 0bdd025; uživatel procesu musí být yggaro. Soubor prostředí musí patřit rootovi a mít 0600, adresáře dat a klíčů 0700. Výsledek přejímky 1.0.7 a veřejného stažení bude doplněn až po skutečném běhu a publikaci; zatím neověřeno. Interní dodavatelská přejímka není instalační krok zákazníka.
6. Odinstalace zachovávající data: sudo python3 -B docs/installation-107/uninstall.py. Odstraní službu, binárku a pomocníka; data, klíče, env s passphrase, zálohy a účet zůstanou. Jejich trvalý výmaz je jiné rozhodnutí po ověření záloh a výmazových povinností. Síťová pravidla/DNS/certifikáty se nemění automaticky.

Součástí instalace je přesná systemd jednotka User/Group=yggaro, Ambient/Bounding=CAP_NET_BIND_SERVICE, UMask=0077, ProtectSystem=strict a RestartPreventExitStatus=78. Konfigurační chyba tedy nekončí restartovací smyčkou. TLS za proxy používá samostatně přijatý postup; vestavěné TLS verze 1.0.7 zatím nebylo ověřeno na čistém stroji.
