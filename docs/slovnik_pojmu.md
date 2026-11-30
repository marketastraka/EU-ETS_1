# Slovník pojmů EU ETS (jak je používá tento projekt)

| Pojem | Význam |
|---|---|
| EU ETS1 | Systém obchodování s emisními povolenkami EU pro elektrárny, průmysl a dopravu (ETS2 – budovy a silniční doprava – se tu neřeší) |
| EUTL | EU Transaction Log, registr zařízení, jejich ověřených emisí a přídělů |
| EUA / EUAA | povolenka (general allowance) / letecká povolenka |
| Stacionární zařízení | `ACCOUNT_TYPE` začíná `OPERATOR` a kód činnosti není 10, 50, 60 (letectví a námořní doprava se vyřazují) |
| Klíč zařízení | dvojice (`REGISTRY_CODE`, `INSTALLATION_IDENTIFIER`); samotné ID se napříč státy opakuje |
| Zavřená / nová / pokračující / mimo rozsah | kategorie změny emisí zařízení v daném roce, viz `docs/ETS1_postup_a_kontext.md`, kapitola Metodika |
| „Téměř nula“ | emise zařízení klesly pod 5 % předchozího roku; počítá se jako zavření (práh je parametr) |
| Excluded | zařízení je ze systému vyňato (není to zavření) |
| Činnost (activity) | číselný kód činnosti v registru; slovník v `src/emise/ets_spolecne.py` |
| Aukční výnos státu | hodnoty po státech v reportech EEX jsou výnosy v **EUR**, ne tCO2; objem se dopočítává (viz `aukce/README.md`) |
| MF | Modernizační fond (příjemci: státy s nižším HDP) |
| Přečíslování / sloučení | zařízení dostane nové ID, takže vypadá jako zavřené + nové; řeší se kandidáty na sloučení |
