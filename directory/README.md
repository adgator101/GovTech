# Nepal Government Directory

An open directory of Nepal government offices by GovTech Nepal: websites, phone numbers, spokespersons, information officers, complaint channels, WhatsApp or Viber lines and social media, for federal bodies, commissions, authorities, provinces, districts and local levels.

GovTech Nepal is an independent community project. This is not a Government of Nepal website.

## What is in it (checked 28 Dec 2026)

| Level | Listed | Read live | From an official list | Not confirmed |
|---|---|---|---|---|
| Federal government | 25 | 23 | 0 | 2 |
| Departments and offices linked by ministries | 74 | 0 | 74 | 0 |
| Commissions and constitutional bodies | 18 | 16 | 0 | 2 |
| Authorities, regulators and services | 23 | 23 | 0 | 0 |
| Provincial governments | 73 | 67 | 5 | 1 |
| District offices | 164 | 77 | 87 | 0 |
| Local governments | 723 | 14 | 709 | 0 |
| **Total** | **1100** | **220** | **875** | **5** |

- **Read live**: the office's own site opened on the read date and the contacts were copied from it.
- **From an official list**: the address, and for many local levels a phone and email, come from an official page that opened: the province portal for provincial ministries, a district office's or district coordination committee's site for that district's offices and local levels, Bagmati Province's list of its local levels, and a ministry's own link list for departments. The office's own site has not been read yet.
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

- Contacts of 5 offices whose sites did not open even from inside Nepal: Office of the Vice President; Ministry of Women, Children, Gender and Sexual Minorities and Social Security; Tharu Commission; Muslim Commission; Office of the Province Head, Karnali Province.
- 30 of the 753 local levels are missing. Of the 723 listed, 709 have a phone or email, taken from Bagmati Province's own list or from the district coordination committee's list for the district. The federal list of all local levels did not open.
- Contacts of 5 provincial ministries whose sites were not read. Karnali's ministries are not listed, because the province's site links none.
- Contacts of the departments and offices that ministries link. They are listed with their websites only, and a link on a ministry's site does not always mean the office works under that ministry.

## Corrections

Officers change often. If a name or number is out of date, open an issue or a pull request with the page on the office's own site that shows the current one.

Fonts: Mukta and Khand, SIL Open Font License (see `assets/fonts`).
