# Nepal Government Directory

An open directory of Nepal government offices by GovTech Nepal: websites, phone numbers, spokespersons, information officers, complaint channels, WhatsApp or Viber lines and social media, for federal bodies, commissions, authorities, provinces, districts and local levels.

GovTech Nepal is an independent community project. This is not a Government of Nepal website.

## What is in it (checked 28 Dec 2026)

| Level | Listed | Read live | From an official list | Not confirmed |
|---|---|---|---|---|
| Federal government | 25 | 25 | 0 | 0 |
| Departments, offices and missions abroad | 176 | 60 | 116 | 0 |
| Commissions and constitutional bodies | 18 | 17 | 0 | 1 |
| Authorities, regulators and services | 23 | 23 | 0 | 0 |
| Provincial governments | 80 | 77 | 0 | 3 |
| District offices | 229 | 77 | 152 | 0 |
| Local governments | 753 | 14 | 739 | 0 |
| **Total** | **1304** | **293** | **1007** | **4** |

- **Read live**: the office's own site opened on the read date and the contacts were copied from it.
- **From an official list**: the address, and for many local levels a phone and email, come from an official page that opened: the province portal for provincial ministries, a district office's or district coordination committee's site for that district's offices and local levels, the Bagmati and Koshi lists of local levels, and a ministry's own list or links for departments. The office's own site has not been read yet.
- **Not confirmed**: the site did not open. The address comes from a web search and no contact is shown.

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

- Contacts of 4 offices whose sites did not open: Muslim Commission; Office of the Province Head, Karnali Province; Ministry of Industry, Tourism, Forest and Environment, Karnali Province; Ministry of Internal Affairs and Law, Karnali Province.
- Websites and contacts of 28 local levels in Kapilvastu, Arghakhanchi and Bajhang, listed by name from the district office's page. All 753 local levels are listed, 718 with a phone or email.
- Contacts of 116 departments, offices and missions abroad whose own sites were not read or did not open. They are listed with their websites.
- Bodies that a ministry names without a website, such as land revenue offices and child correction homes, and the offices under ministries whose sites show no list of their bodies.
- Karnali's province portal did not open, so the seven Karnali ministries found by search may not be the full set. Contacts of 2 provincial ministries are missing.

## Corrections

Officers change often. If a name or number is out of date, open an issue or a pull request with the page on the office's own site that shows the current one.

Fonts: Mukta and Khand, SIL Open Font License (see `assets/fonts`).
