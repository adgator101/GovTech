# Nepal Government Directory

An open directory of Nepal government offices by GovTech Nepal: websites, phone numbers, spokespersons, information officers, complaint channels, WhatsApp or Viber lines and social media, for federal bodies, commissions, authorities, provinces, districts and local levels.

GovTech Nepal is an independent community project. This is not a Government of Nepal website.

## What is in it (checked 28 Dec 2026)

| Level | Listed | Read live | From an official list | Not confirmed |
|---|---|---|---|---|
| Federal government | 25 | 7 | 0 | 18 |
| Commissions and constitutional bodies | 18 | 7 | 0 | 11 |
| Authorities, regulators and services | 23 | 16 | 0 | 7 |
| Provincial governments | 59 | 27 | 17 | 15 |
| District offices | 108 | 77 | 31 | 0 |
| Local governments | 275 | 14 | 258 | 3 |
| **Total** | **508** | **148** | **306** | **54** |

- **Read live**: the office's own site opened on the read date and the contacts were copied from it.
- **From an official list**: the address is the one an official page links (the province portal for provincial ministries, a district office's own site for the coordination committee, area offices and local levels of that district). The office's own site has not been read yet.
- **Not confirmed**: the site did not open from our reader. The address comes from a web search and no contact is shown.

## The rule

Every contact is copied from the office's own website as the office writes it. Nothing is filled in from memory or from other directories. If it could not be read, it is left empty and marked.

Ministry names follow the national portal, nepal.gov.np, as read on 28 Dec 2026. Names in Nepali are as each office writes them. An English name is the site's own where it shows one; otherwise it is an unofficial translation (`name_en_source: "translation"`, a star on the page).

## Files

- `index.html`, `directory.css`, `directory.js`: the page. Every office is written into the HTML, so it reads without JavaScript; the script adds search, filters and the phone list view.
- `data/directory.json`: the source of truth the page is built from.
- `data/offices.csv`, `data/people.csv`, `data/phones.csv`: the same data as tables. `phones.csv` is the telephone directory.
- `data/research/*.json`, `data/research/dao/*.jsonl`, `data/research/prov/*.jsonl`: what was read from each site, with the exact text each value came from. `spotcheck.json` is a second, independent read of 12 offices; all 12 matched.
- `scripts/merge.py`: builds `data/` from `data/research/`.
- `scripts/build.py`: builds `index.html` from `data/directory.json`.
- `scripts/METHOD.md`: how each office was read.

```
python3 scripts/merge.py
python3 scripts/build.py
python3 -m http.server 8000   # then open http://localhost:8000
```

## Not in yet

- Contacts of the 54 offices whose sites did not open from our reader, most federal ministries among them. They open from inside Nepal.
- About 478 of the 753 local levels. No full official list opened, so the directory has the larger cities and the local levels that district offices link on their own sites (275 in all), most of them without contacts yet. Some district offices link none.
- Contacts of the provincial ministries whose own sites did not open (Koshi and Bagmati), and the ministries of Madhesh, Karnali and Sudurpashchim, which are not listed yet.
- Departments and offices under each ministry.

## Corrections

Officers change often. If a name or number is out of date, open an issue or a pull request with the page on the office's own site that shows the current one.

Fonts: Mukta and Khand, SIL Open Font License (see `assets/fonts`).
