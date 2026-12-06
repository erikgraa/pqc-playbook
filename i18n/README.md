# Translations

The page is written in English. `nb.json` holds the Norwegian (Bokmål) version.

## How it works

- The language is picked from `?lang=nb` / `?lang=en`, then the reader's last choice, then the browser language (`nb`, `nn`, `no` → Norwegian). The **EN / NO** button in the nav switches language.
- In Norwegian mode the page loads `i18n/nb.json` and replaces each rendered text block whose English HTML matches a key. It also translates `aria-label`, `title`, `placeholder` and `alt`. Text that JavaScript renders later, such as tabs, the live check or the checklist, is handled the same way.
- `patterns` handles text with numbers in it, such as `5 yrs` → `5 år`.
- Anything without a translation stays in English. Code, commands and config are never translated.
- Dates use the `nb-NO` locale.
- The weekly briefing is generated in English. New items stay English until someone translates them, and a note says so.
- Opened straight from disk (`file://`) the browser can't load `nb.json`, so the page stays in English.

## Updating

1. Change the English text in `index.html` as usual.
2. Find what's missing: serve the repo (`python3 -m http.server 8765`) and run `python3 scripts/i18n/find_missing.py missing.json`.
3. Add each key to `strings` in `nb.json` with its Norwegian HTML. Keep the markup (`<b>`, `<code>`, links) the same as in the key.

## Glossary

| English | Bokmål |
|---|---|
| post‑quantum cryptography | postkvantekryptografi |
| quantum‑safe | kvantesikker |
| PQ migration | kvantemigrasjon / PQC‑migrasjon |
| inventory (crypto) | kartlegging (kryptokartlegging) |
| crypto agility | kryptosmidighet |
| key exchange | nøkkelutveksling |
| key encapsulation | nøkkelinnkapsling |
| harvest now, decrypt later | høst nå, dekrypter senere |
| hardening / playbook | herding / oppskrift |
| relying party | den som validerer (sertifikatet) |
| deprecated / disallowed (NIST) | frarådet / ikke tillatt |
| vendor | leverandør |
| lattice | gitter |
| firmware | fastvare |
| middlebox | mellomboks |
| briefing | (ukes)oppsummering |

## Terminology sources

- [NSM · Kvantemigrasjon](https://nsm.no/fagomrader/digital-sikkerhet/kryptosikkerhet/kvantemigrasjon/): *kvantemigrasjon*, *kvantesikker kryptografi*, *kartlegging*.
- [NSM · Veileder i kvantemigrasjon (PDF)](https://nsm.no/getfile.php/1313362-1697097505/NSM/Filer/Dokumenter/Rapporter/Veileder%20i%20kvanteflytting%20fra%20NSM.pdf): *kryptosmidighet*, *forhastede anskaffelser*, the five steps.
- [Finans Norge · Veikart for en kvantesikker finansnæring (PDF)](https://www.finansnorge.no/siteassets/dokumenter/veikart-og-strategier/veikart-kvantesikker-finansnaring-1.0.pdf): sector usage of *kvantesikker* and *kryptografisk relevante kvantedatamaskiner*.
- [UiO IN2120 · English–Norwegian security terms (PDF)](https://uio.no/studier/emner/matnat/ifi/IN2120/h18/docs/security-terms.pdf): general security vocabulary.
- [UiO Humord](https://data.ub.uio.no/skosmos/humord/nb/): preferred Bokmål subject terms (*kryptografi*, *krypteringsalgoritmer*, *symmetrisk kryptering*).

The translation was drafted with AI assistance and checked against these sources for consistent terminology. If the two versions differ, the English one applies. Please [report wording issues](https://github.com/erikgraa/pqc-playbook/issues/new).
