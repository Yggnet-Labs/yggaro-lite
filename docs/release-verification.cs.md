# Kontrola stažených souborů vydání 1.0.9

[Full guide in English](release-verification.md)

Do prázdné složky stáhněte všech deset souborů [vydání 1.0.9](https://github.com/Yggnet-Labs/yggaro-lite/releases/tag/v1.0.9) se stejnými názvy a ve stejné složce spusťte příkaz pro svůj systém.

**Linux (GNU Coreutils)**

```bash
sha256sum --strict -c SHA256SUMS
```

**macOS**

```bash
shasum -a 256 --strict -c SHA256SUMS
```

Mezi devíti výsledky `OK` musí být také binárka `yggaro-server-linux-amd64` a soupis komponent
`yggaro-server-linux-amd64.cdx.json`. Při chybě příkazu nebo chybějícím či jiném názvu souboru stáhněte sadu znovu
a binárku nespouštějte.

Vydání 1.0.9 není digitálně podepsané. Otisky odhalí poškozené nebo neúplné stažení; nedokládají, kdo soubory zveřejnil.

Zdrojový kód aplikace v tomto repozitáři zveřejněný není, takže binárku z těchto souborů znovu sestavit a porovnat nemůžete. Spolehnout se můžete na zveřejněný kontrolní součet binárky.

Instalační kit má vlastní soupis otisků, viz [instalační návod](install.cs.md).
