# Changelog — Yggaro Lite

## [1.0.9]

**Bezpečnostní oprava / Security fix.** Zablokování nebo smazání účtu hned a trvale zruší jeho přihlášení, přístupy AI asistentů, párování a dřív vydané odkazy na soubory. Do verze 1.0.8 včetně je odblokování obnovilo. Blocking or deleting an account now immediately and permanently revokes its sign-ins, AI assistant access, pairing and previously issued file links. Up to and including 1.0.8, unblocking brought them back.

**Po aktualizaci / After updating.** Lidem, které jste dřív zablokovali a zase odblokovali, zrušíte přístup tím, že je znovu zablokujete a odblokujete. To remove the access of people you blocked and unblocked before, block and unblock them again.

**Deník zakázky / Order journal.** Uložený zápis změní nebo smaže jen projektový vedoucí zakázky nebo administrátor; autora a čas nového zápisu určuje server. A saved journal entry can be changed or deleted only by the order's project lead or an administrator; the server sets the author and time of a new entry.

[Poznámky k vydání česky](docs/releases/1.0.9.cs.md) · [Release notes in English](docs/releases/1.0.9.en.md)

## [1.0.8]

**Bezpečnostní oprava / Security fix.** Pozorovatelé a účty bez platné aplikační role mají sdílená data jen ke čtení. Doporučujeme aktualizovat na 1.0.8. Observers and accounts without a valid application role have read-only access to shared data. We recommend updating to 1.0.8.

**Souběžná práce na jedné zakázce / Concurrent editing.** Ve verzi 1.0.7 mohl zápis zmizet bez upozornění. Dva lidé na jedné zakázce si teď zápisy navzájem nemažou; když oba změní tutéž položku v seznamu, program se zeptá, čí verzi uložit. In version 1.0.7, an entry could disappear without any notice. Two people working on one order no longer erase each other’s entries; when both change the same list item, the program asks whose version to save.

**Práva po výpadku / Permissions after an outage.** Když se uložení práva nepovede, okno už neukazuje novou volbu jako platnou a počká na skutečný stav ze serveru. When saving a permission fails, the window no longer shows the new choice as valid and waits for the actual state from the server.

**Členové týmu / Team membership.** Verze do 1.0.7 včetně mohly při změně obchodníka odebrat z týmu členy s chybějícími nebo neplatnými údaji o rolích. Zkontrolujte týmy u zakázek, kde se obchodník někdy měnil. In versions up to and including 1.0.7, changing the salesperson could remove team members with missing or invalid role data. Check team membership on orders where the salesperson has ever changed.

**Kategorie rizik a ukládání zakázek / Risk categories and order saves.** Starší kategorie rizik se po aktualizaci zachovají a rizika zůstanou upravitelná. Po odmítnutí automatického uložení stránka zůstane použitelná. The update preserves older risk categories and keeps risks editable. The page remains usable if the server rejects an automatic save.

**Starší dokumenty / Older documents.** Nová validace může odmítnout uložení staršího dokumentu s neplatným identifikátorem nebo odkazem. New validation can reject saves of older documents with invalid identifiers or references. Příkaz `-eid-report` a návratové kódy jsou v poznámkách. See the release notes for the `-eid-report` command and exit codes.

**Známá omezení / Known limitations.** `mcp.dependency.write` zůstává rezervovaným oprávněním bez samostatného nástroje. Odvolání přístupu konkrétního AI klienta přes OAuth může v některých případech selhat a klient pak přístup neztratí. Superadministrátor může odvolat celý mandát klienta. `mcp.dependency.write` remains a reserved permission without a dedicated tool. Revoking a specific AI client's access through OAuth can still fail in some cases, and the client then keeps its access. A super administrator can revoke the client's entire mandate.

[Poznámky k vydání česky](docs/releases/1.0.8.cs.md) · [Release notes in English](docs/releases/1.0.8.en.md)

## [1.0.7]

Verze 1.0.6 nebyla zveřejněna. Dvě známé meze z 1.0.5 trvají i v 1.0.7: `mcp.dependency.write` zůstává rezervovaná schopnost bez nástroje a z nabídky ji odstraníme v příštím vydání. Odvolání OAuth rodiny, u které nezůstal žádný záznam přístupového tokenu, může dál selhat. Obejití (odvolat celý mandát) platí a oprava přijde v dalším vydání.

## What is fixed

**Tooltips in the Gantt and EVM views (security fix).** When you hover over a task or milestone in the Gantt view, or over a milestone in the EVM view, a tooltip shows its name. In versions 1.0.0 to 1.0.5 that name was inserted into the page as HTML. Anyone allowed to create or edit a task or milestone could therefore store a name that, on hover, ran a script in another signed-in user's browser, for example an administrator's. From 1.0.7 the tooltips are shown as plain text. The sprint chart tooltip is now shown the same way. Details are in the security advisory.

**Permission checks on some API commands (security fix).** A signed-in participant of an order (a team member or the salesperson) could, by calling the application's API directly (not through the screens), change the plan and decisions beyond what the ordinary edit in the application allows. From 1.0.7 those commands use the same check as the ordinary edit. Details are in the security advisory on permission checks.

**Simultaneous document saves.** When two people save the same document in the built-in editor at nearly the same moment, the second save is now marked as a conflict and the editor shows a notice. The content of both saves stays in the document's version history. Up to and including 1.0.5, such an overlap did not raise a conflict notice.

**Go 1.26.10.** This version is built with Go 1.26.10, which fixes a certificate verification issue.

Version 1.0.7 adds no new features. Version 1.0.6 was not released; its content (simultaneous document saves and Go 1.26.10) is part of 1.0.7. The fixes announced for 1.0.6 in the 1.0.5 notes are not included in 1.0.7; both limitations still apply.

The vulnerability scan of the Linux/amd64 binary with SHA256 b80182a6a979528032f0032acf24e134c6aa809d87a7a2dd04c257f42a544d10, using database snapshot SHA256 aee41ae02c73374a007fd4d032c10efc05366590c1461d4e157ec6cea205628c, reported three advisories in dependency modules. The packages affected by these advisories are not imported by this server and are not present in this binary. This assessment applies only to those exact binary and database bytes.

## Recommendation

Update to 1.0.7. Until you do, let only people you trust create and edit tasks and milestones, and limit who is a team member or the salesperson on an order.

The distribution is unsigned, for Linux/amd64.

## [1.0.5]

* **Bezpečnostní aktualizace.** Go 1.26.9 a `golang.org/x/net` v0.60.0 přinášejí opravy HTTP/2; související moduly a přehled knihoven odpovídají vydání.
* **Přehled a odvolání přístupů.** Administrátor může zobrazit a jednotlivě odvolat relace, MCP mandáty a rodiny OAuth tokenů, včetně vlastního přístupu. Zapnutí povinného dvoufaktorového ověřování samo dosavadní přístupy neukončuje.
* **Audit dvoufaktorového ověřování.** Zapnutí a změna se zaznamenávají jako samostatné události. Při selhání zápisu změna proběhne a odpověď upozorní na chybějící záznam; e-mailové oznámení zatím není dostupné.
* **Nastavení bezpečnosti a objednávky.** Bezpečnostní nastavení se uplatní už při prvním uložení. Změny polí nové objednávky se přijímají až po jejím vytvoření, což odstraňuje souběh vedoucí k částečné objednávce. Patička serverové edice popisuje uložení dat na této instanci.
* **Známá mez MCP.** `mcp.dependency.write` je v 1.0.5 rezervovaná schopnost bez nástroje. `create_risk(kind=dependency)` vyžaduje `mcp.risk.write`; samotný dependency mandát nestačí. V době vydání 1.0.5 byla oprava plánována pro 1.0.6, ta ale nevyšla. Skutečný stav popisuje oddíl 1.0.7 výše. Sada MCP nástrojů je stejná jako v 1.0.3.
* **GO-2026-5932.** Databáze zranitelností uvádí nepodporovaný balíček `golang.org/x/crypto/openpgp`, nikoli konkrétní zneužitelnou chybu; opravená verze neexistuje. Binární sken jej stále hlásí na úrovni modulu. V přesném vydaném sestavení nejsou tento balíček ani jeho funkce součástí závislostí či spustitelného souboru; nesouvisející DNS typ OPENPGPKEY v DNS knihovně existuje. Nebyla nalezena cesta volání z HTTP ani MCP. Nejde o tvrzení, že software nemá zranitelnosti.

Podrobnosti, piny, známé meze a rozsah vyzkoušených instalací a upgradů jsou v [poznámkách k vydání](docs/release-notes/1.0.5.cs.md). Vydání není kryptograficky podepsané; kontrolní součty ověřují shodu bajtů, nikoli původ.

## [1.0.4]

Opravná verze používaná pouze na hostovaných instancích; veřejně nebyla vydána. Pro existující instalace postupujte podle [návodu k upgradu](docs/upgrade.cs.md).

## [1.0.3] — 26. 9. 2026

**Úplný export funguje i na instancích, kde se používají diskuse, a nově
obsahuje bezpečnostní log.**

* **Export s diskusemi.** Ve verzích 1.0.0 až 1.0.2 selhal export dat, jakmile
  na instanci někdo otevřel diskusní vlákno: aplikace si ukládá osobní stav
  přečtení a export tento druh dat neměl zařazený. Z administrace
  (`POST /api/admin/export`) export nešel stáhnout vůbec (HTTP 500 „export je
  nekompletní“); příkazová řádka (`-export`) skončila chybovým kódem a balík byl
  označený jako neúplný (bez stavu přečtení). Stav přečtení diskusí všech
  uživatelů se nově exportuje (`data/readmark.json`) a export je úplný
  (`manifest.json` → `complete: true`).
* **Bezpečnostní log v exportu.** Balík nově obsahuje celý bezpečnostní log
  instance (`data/_security_log.json`): přihlášení včetně neúspěšných pokusů
  s IP adresou, změny práv a hesel, exporty, přístupy integrací. Záznamy jsou
  řetězené otiskem (SHA-256), README v balíku popisuje, jak si řetěz přepočítat,
  a `manifest.json` → `security_log` uvádí počet záznamů a zda je řetěz neporušený.
  Log obsahuje celou historii i IP adresy lidí, kteří uživateli nejsou. Úplný export proto nově vyžaduje i právo číst bezpečnostní
  log (`audit.view`). Řetěz odhalí změnu, vložení či vyjmutí záznamu uprostřed;
  useknutí posledních záznamů ani přepočítání celého logu neodhalí.
* **Heslo omylem napsané do pole e-mail se už do logu nezapíše.** Neúspěšné
  přihlášení k neexistujícímu účtu (a neúspěšná obnova hesla) zapisovalo
  doslova, co kdo napsal do pole „e-mail“. Nově se zapíše jen délka zadaného
  textu; každý záznam má omezenou délku. Starší záznamy se nemění — export
  vyjmenuje ty, kde text e-mailem není (`security_log.typed_text_seqs`).
* **Limit pokusů o přihlášení nejde obejít jiným zápisem téhož e-mailu** (např.
  „ſ“ místo „s“) — adresa se pro limit sjednotí stejně jako při hledání účtu,
  pro existující i neexistující účet stejně. Chyba existovala od 1.0.0.
* **Zápis do bezpečnostního logu ze dvou procesů najednou** (server a příkazová
  řádka) už řetěz otisků nerozdvojí.
* **Export z příkazové řádky serveru se zapíše do bezpečnostního logu instance.**
  Zapíše se i export odepřený kvůli chybějícímu právu.
* **Adresa webhooku se už nezapisuje do chyb.** Když se nepovedlo spojení
  s webhookem Teams nebo Discordu, text chyby nesl celou adresu webhooku včetně
  podpisu či tokenu — v odpovědi administraci i v bezpečnostním logu. Nově
  zůstává jen jméno serveru. Starší záznamy v logu se nemění (řetěz otisků se
  nepřepisuje) a s logem jdou i do exportu. Export je vyjmenuje
  (`security_log.url_secret_seqs`; Teams Workflows, starší konektor Office 365
  i Discord) a README i příkazová řádka řeknou nahlas,
  že je třeba webhook vyměnit.
* **Chyby cizích služeb jdou do bezpečnostního logu zkrácené.** U odmítnutých
  volání MCP nástrojů, u SharePointu (Microsoft Graph) a u notifikací se do logu
  zapisuje druh chyby a jméno serveru, ne celé adresy ani tělo odpovědi
  přihlašovací služby.
* Nový test prochází zdrojový kód serveru i webového rozhraní a selže, když v něm
  přibude přímo zapsaný název druhu dat, který není vědomě zařazený do exportu.
  Název předaný přes konstantu nebo zapsaný ve dvojitých uvozovkách v rozhraní
  nepozná — návrat téže chyby ztěžuje, nevylučuje.

**Co to znamená při aktualizaci:** data ani konfigurace se nemění, stačí vyměnit
binárku. Návrat na 1.0.2 je opět jen výměnou binárky. Postup: [upgrade](docs/upgrade.md).

## [1.0.2] — 25. 9. 2026

**Serverová edice odmítne nebezpečnou konfiguraci, místo aby ji potichu přijala.**
Obojí dokumentace od 1.0.0 označovala za povinné, kód to ale nevynucoval:

* **První správce jen s tokenem.** S prázdným `YGGARO_BOOTSTRAP_TOKEN` mohl prvního
  superadministrátora založit kdokoli, kdo se na adresu instance trefil dřív než
  provozovatel. Nově server bootstrap bez tokenu vždy odmítne (403) a první
  spuštění s prázdnou databází bez tokenu nenastartuje. Už založená instance
  token nepotřebuje.
* **Klíč k databázi jen z passphrase.** Bez `YGGARO_DB_PASSPHRASE` server
  nastartoval a klíč si uložil do souboru na stejném stroji jako data. Nově bez
  passphrase nenastartuje, a to dřív, než by na disk cokoli zapsal.
* **`-no-encrypt` jen lokálně.** S veřejnou doménou nebo adresou mimo loopback ho
  server odmítne.
* Odmítnutí kvůli konfiguraci končí kódem **78** s čitelnou zprávou; jednotka
  v návodu má `RestartPreventExitStatus=78`, takže systemd restart netočí dokola.

**Co to znamená při aktualizaci:** instalace podle návodu (passphrase i token
v `/etc/yggaro-server.env`) se nemění. Instalace, která vznikla **bez
passphrase**, po aktualizaci nenastartuje, dokud to provozovatel výslovně
nepotvrdí proměnnou `YGGARO_ALLOW_LOCAL_KEY=1`. Passphrase jí nepřidávejte: data
jsou zašifrovaná souborovým klíčem a s passphrase by se neotevřela. Návrat na
1.0.1 je výměnou binárky, formát dat se nemění. Postup: [upgrade](docs/upgrade.md).

**Služba běží bez roota.** Návod instaluje server pod vlastním účtem `yggaro`
jen s oprávněním navázat porty 80 a 443 a s omezeným přístupem k souborovému
systému. Údržbové příkazy se spouštějí pod týmž účtem. Návod k přechodu
existující instalace začíná zálohou a zkouškou obnovy, bez nich nepokračuje.

**Údržbové příkazy nad neexistující instancí nic nezaloží.** Překlep v `-data` u
zálohy dřív skončil úspěchem a zálohou prázdné databáze, kterou si příkaz sám
založil. Nově `-backup`, `-verify-restore`, `-export`, `-reset-password`,
`-mcp-token` a správa OAuth klientů nejdřív bez zápisu ověří, že v `-data` leží
založená instance, jinak skončí chybou. `-verify-restore` je jen pro čtení
a dešifruje **všechny** uložené hodnoty, ne vzorek; přílohy neověřuje a říká to.

**Vynucené dvoufázové ověření platí i pro připojení aplikací.** Když organizace
vyžaduje 2FA a uživatel ho ještě nemá nastavené, smí po přihlášení heslem jen
dokončit jeho nastavení. Obrazovka souhlasu vestavěného OAuth serveru to
nekontrolovala: uživatel s vydaným MCP mandátem tak mohl připojit aplikaci (např.
externí AI klient) a přes MCP číst data dřív, než 2FA dokončil. Nově dostane vysvětlení ve
svém jazyce a souhlas nejde udělit ani přímým odesláním formuláře. Dřív vydané
tokeny tahle změna neruší.

**Vydání nese licenci produktu.** `LICENSE` a `NOTICE` jsou přílohou vydání
pokrytou `SHA256SUMS`. `-third-party-notices` tiskne aktuální oznámení třetích
stran (1.0.1 tiskla text z 1.0.0); vydání se nepostaví, když se text v binárce
liší od přílohy.

**Kreslicí plocha a editor dokumentů mají zase své styly.** Zpřísněná
Content-Security-Policy blokovala styly, které si Excalidraw a editor vkládají
samy; nově je dostávají s jednorázovým nonce stránky. Politika se neoslabuje.

**Integrace.** Microsoft Teams: upozornění smí jít i na adresy Power Platform
(`*.environment.api.powerplatform.com`), jen tato úzká doména. Discord: slash
příkaz a modal dostávají platné potvrzení viditelné jen autorovi a nepodporované
typy interakcí se odmítají s HTTP 400. Záznam o přijaté zprávě z chatu nese
instalaci a ID zprávy; starší záznamy se zpětně nedoplňují.

**SSO: dokumentace odlišuje, co je ověřené.** Příručka v aplikaci rozlišuje seznam
povolených skupin v aplikaci (ověřeno proti skutečnému tenantu Microsoft 365),
členství přímo v Entra ID (neověřeno) a už otevřenou relaci (odebrání ze skupiny
ji neukončí).

## [1.0.1] — 22. 9. 2026

**Opravné vydání. Kdo provozuje 1.0.0 s ukázkovými daty, měl by aktualizovat.**

**Ukázková data už nerozdávají veřejně známé heslo.** Instalační průvodce
nastavoval všem ukázkovým uživatelům pevné heslo, které bylo čitelné v každé
stažené binárce. Nově se heslo generuje náhodně a ukáže se jednou, stejně jako
obnovovací kódy.

**Co s tím, když už 1.0.0 provozujete s ukázkovými daty:** aktualizace hesla
nezmění. Ve správě uživatelů ukázkové účty zrušte, nebo jim nastavte nová hesla.

**Seznam otisků pokrývá celou sadu příloh.** `SHA256SUMS` nově vzniká ze všech
konečných souborů vydání a vydání se nepostaví, když soubor zůstane mimo něj.

**Oba balíky JavaScriptu mají doložený původ.** Editor a kreslicí plocha se staví
ze zdroje s uzamčenými verzemi a licenční seznam se generuje z lockfile.

## [1.0.0] — 22. 9. 2026

První veřejné vydání serverové edice: zakázky, úkoly, rizika, rozhodnutí, dokumenty s historií verzí, diskuse a export instance. Dokumenty lze upravovat ve vestavěném editoru; dokumenty zakázky lze za příslušných práv otevřít a uložit ve Wordu přes WebDAV a exportovat do DOCX ze zákaznické šablony. Export MS Project XML není dostupný; dřívější tvrzení v tomto changelogu bylo chybné.

Volitelné napojení vlastního AI klienta přes MCP zahrnuje čtení obsahu místních příloh a souborů SharePointu. Počet a rozsah nástrojů se řídí [aktuálním katalogem](docs/mcp-tools.md), nikoli dřívějšími počty v předběžných poznámkách. MCP je ve výchozím stavu vypnuté. Rozhraní a vestavěný manuál mají šest jazyků.

Předběžné vývojové poznámky z doby před veřejným vydáním zde nejsou součástí popisu podporovaného produktu. Historie veřejných verzí 1.0.1 až 1.0.5 je zachována výše.
