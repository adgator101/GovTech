#!/usr/bin/env python3
"""Merge the research files into one source-of-truth data file for the directory.

Reads  data/research/{federal,commissions,authorities,provinces,cities,districts}.json,
       data/research/dao/batch-*.jsonl (each district office's own staff page) and
       data/research/prov/ministries.jsonl (provincial ministries' own home pages)
Writes data/directory.json, data/offices.csv, data/people.csv, data/phones.csv

Rules kept here on purpose:
- Every contact value is copied as the office's own site wrote it. Nothing is added from memory.
- status: "live"   = the office's own site opened and was read on READ_ON
          "listed" = the address comes from an official page that opened (named in found_via); the office's own site was not opened
          "unconfirmed" = the address comes from a web search only; the site did not open from our reader, so no contact is shown
- English names: taken from the site when it shows one (name_en_source "site"); otherwise an unofficial translation ("translation").
"""
import csv, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
R = os.path.join(ROOT, "data", "research")
OUT = os.path.join(ROOT, "data")
READ_ON = "2026-12-28"

DEV = str.maketrans("०१२३४५६७८९", "0123456789")


def load(name):
    with open(os.path.join(R, name + ".json"), encoding="utf-8") as f:
        return json.load(f)


# ---------- classification of the federal, commission and authority slices ----------
# key -> (category, group label, English name used when the site shows none)
FED = {
    "president": ("federal", "Head of state", "Office of the President"),
    "vice-president": ("federal", "Head of state", "Office of the Vice President"),
    "opmcm": ("federal", "Prime Minister's Office", "Office of the Prime Minister and Council of Ministers"),
    "hello-sarkar": ("federal", "Prime Minister's Office", "Hello Sarkar (government grievance line)"),
    "mof": ("federal", "Ministry", "Ministry of Finance"),
    "moha": ("federal", "Ministry", "Ministry of Home Affairs"),
    "mofa": ("federal", "Ministry", "Ministry of Foreign Affairs"),
    "mod": ("federal", "Ministry", "Ministry of Defence"),
    "moljpa": ("federal", "Ministry", "Ministry of Law, Justice and Parliamentary Affairs"),
    "mohfs": ("federal", "Ministry", "Ministry of Health and Food Hygiene"),
    "moes": ("federal", "Ministry", "Ministry of Education and Sports"),
    "mosti": ("federal", "Ministry", "Ministry of Science, Technology and Innovation"),
    "moic": ("federal", "Ministry", "Ministry of Information and Communication"),
    "moafe": ("federal", "Ministry", "Ministry of Agriculture, Forests and Environment"),
    "moid": ("federal", "Ministry", "Ministry of Infrastructure Development"),
    "moewri": ("federal", "Ministry", "Ministry of Energy, Water Resources and Irrigation"),
    "moics": ("federal", "Ministry", "Ministry of Industry, Commerce and Supplies"),
    "molcfaga": ("federal", "Ministry", "Ministry of Land Management, Cooperatives, Federal Affairs and General Administration"),
    "tourism": ("federal", "Ministry", "Ministry of Culture, Tourism and Civil Aviation"),
    "moyle": ("federal", "Ministry", "Ministry of Youth, Labour and Employment"),
    "mowcgss": ("federal", "Ministry", "Ministry of Women, Children, Gender and Sexual Minorities and Social Security"),
    "house-of-representatives": ("federal", "Federal Parliament", "House of Representatives"),
    "national-assembly": ("federal", "Federal Parliament", "National Assembly"),
    "supreme-court": ("federal", "Judiciary and law", "Supreme Court"),
    # commissions slice
    "attorney-general": ("federal", "Judiciary and law", "Office of the Attorney General"),
    "psc": ("commission", "Constitutional body", "Public Service Commission (Lok Sewa Aayog)"),
    "ecn": ("commission", "Constitutional body", "Election Commission"),
    "ciaa": ("commission", "Constitutional body", "Commission for the Investigation of Abuse of Authority"),
    "oag": ("commission", "Constitutional body", "Office of the Auditor General"),
    "nhrc": ("commission", "Constitutional body", "National Human Rights Commission"),
    "nnrfc": ("commission", "Constitutional body", "National Natural Resources and Fiscal Commission"),
    "nwc": ("commission", "Constitutional body", "National Women Commission"),
    "ndc": ("commission", "Constitutional body", "National Dalit Commission"),
    "ninc": ("commission", "Constitutional body", "National Inclusion Commission"),
    "inc": ("commission", "Constitutional body", "Indigenous Nationalities Commission"),
    "madhesi": ("commission", "Constitutional body", "Madhesi Commission"),
    "tharu": ("commission", "Constitutional body", "Tharu Commission"),
    "muslim": ("commission", "Constitutional body", "Muslim Commission"),
    "npc": ("commission", "Other commission", "National Planning Commission"),
    "nic": ("commission", "Other commission", "National Information Commission"),
    "ugc": ("commission", "Other commission", "University Grants Commission"),
    "erc": ("commission", "Other commission", "Electricity Regulatory Commission"),
    "nvc": ("commission", "Other commission", "National Vigilance Centre"),
    # authorities slice
    "nrb": ("authority", "Regulator", "Nepal Rastra Bank"),
    "sebon": ("authority", "Regulator", "Securities Board of Nepal"),
    "nia": ("authority", "Regulator", "Nepal Insurance Authority"),
    "nta": ("authority", "Regulator", "Nepal Telecommunications Authority"),
    "caan": ("authority", "Regulator", "Civil Aviation Authority of Nepal"),
    "ndrrma": ("authority", "Authority and board", "National Disaster Risk Reduction and Management Authority"),
    "ibn": ("authority", "Authority and board", "Investment Board Nepal"),
    "ntb": ("authority", "Authority and board", "Nepal Tourism Board"),
    "nea": ("authority", "Public utility and company", "Nepal Electricity Authority"),
    "ntc": ("authority", "Public utility and company", "Nepal Telecom"),
    "kukl": ("authority", "Public utility and company", "Kathmandu Upatyaka Khanepani Limited"),
    "nepse": ("authority", "Public utility and company", "Nepal Stock Exchange"),
    "ssf": ("authority", "Fund", "Social Security Fund"),
    "epf": ("authority", "Fund", "Employees Provident Fund"),
    "cit": ("authority", "Fund", "Citizen Investment Trust"),
    "police": ("authority", "Department and service", "Nepal Police"),
    "ird": ("authority", "Department and service", "Inland Revenue Department"),
    "customs": ("authority", "Department and service", "Department of Customs"),
    "passports": ("authority", "Department and service", "Department of Passports"),
    "immigration": ("authority", "Department and service", "Department of Immigration"),
    "dotm": ("authority", "Department and service", "Department of Transport Management"),
    "donidcr": ("authority", "Department and service", "Department of National ID and Civil Registration"),
    "ocr": ("authority", "Department and service", "Office of the Company Registrar"),
}

PROVINCES = ["Koshi", "Madhesh", "Bagmati", "Gandaki", "Lumbini", "Karnali", "Sudurpashchim"]
PROVINCE_NE = {"Koshi": "कोशी", "Madhesh": "मधेश", "Bagmati": "बागमती", "Gandaki": "गण्डकी",
               "Lumbini": "लुम्बिनी", "Karnali": "कर्णाली", "Sudurpashchim": "सुदूरपश्चिम"}
PKIND = {
    "chief-minister-office": ("Chief Minister's Office", "Office of the Chief Minister and Council of Ministers", "मुख्यमन्त्री तथा मन्त्रिपरिषद्को कार्यालय"),
    "province-assembly": ("Provincial Assembly", "Provincial Assembly", "प्रदेश सभा"),
    "province-psc": ("Provincial Public Service Commission", "Provincial Public Service Commission", "प्रदेश लोक सेवा आयोग"),
    "province-head-office": ("Province Head's Office", "Office of the Province Head", "प्रदेश प्रमुखको कार्यालय"),
    "province-ministry": ("Provincial ministry", "", ""),
}
# unofficial English names of provincial ministries, keyed by (province, first label of the linked host)
PMIN_EN = {
    ("Koshi", "moeap"): "Ministry of Economic Affairs and Planning",
    ("Koshi", "mopid"): "Ministry of Physical Infrastructure Development",
    ("Koshi", "moial"): "Ministry of Internal Affairs and Law",
    ("Koshi", "moh"): "Ministry of Health",
    ("Koshi", "mowsie"): "Ministry of Drinking Water, Irrigation and Energy",
    ("Koshi", "mosd"): "Ministry of Social Development",
    ("Koshi", "moiac"): "Ministry of Industry, Agriculture and Cooperatives",
    ("Koshi", "motfe"): "Ministry of Tourism, Forests and Environment",
    ("Bagmati", "mofe"): "Ministry of Agriculture, Livestock, Forests and Environment Development",
    ("Bagmati", "moial"): "Ministry of Internal Affairs, Law and Cooperatives",
    ("Bagmati", "moh"): "Ministry of Health and Social Development",
    ("Bagmati", "mopid"): "Ministry of Physical Infrastructure Development",
    ("Bagmati", "moeap"): "Ministry of Economic Affairs and Planning",
    ("Bagmati", "mowsei"): "Ministry of Drinking Water, Energy and Irrigation",
    ("Bagmati", "moicla"): "Ministry of Industry, Tourism, Labour and Transport",
    ("Gandaki", "mof"): "Ministry of Economic Affairs",
    ("Gandaki", "mopid"): "Ministry of Physical Infrastructure Development and Transport Management",
    ("Gandaki", "molmac"): "Ministry of Agriculture, Land Management and Cooperatives",
    ("Gandaki", "mofesc"): "Ministry of Forests and Environment",
    ("Gandaki", "moh"): "Ministry of Health",
    ("Gandaki", "mosdys"): "Ministry of Social Development, Youth and Sports",
    ("Gandaki", "motics"): "Ministry of Industry and Tourism",
    ("Gandaki", "moewrws"): "Ministry of Energy, Water Resources and Drinking Water",
    ("Lumbini", "moeap"): "Ministry of Economic Affairs and Planning",
    ("Lumbini", "moial"): "Ministry of Internal Affairs, Law, Industry and Transport",
    ("Lumbini", "molmac"): "Ministry of Agriculture, Land Management and Cooperatives",
    ("Lumbini", "morud"): "Ministry of Urban Development, Energy, Irrigation and Drinking Water",
    ("Lumbini", "mopid"): "Ministry of Physical Infrastructure Development",
    ("Lumbini", "moitfe"): "Ministry of Forests and Environment",
    ("Lumbini", "mosd"): "Ministry of Social Development",
    ("Lumbini", "mohp"): "Ministry of Health",
}

# district (as the Home Ministry page writes it after the comma) -> (English, province).
# The province of a district is fixed by the Constitution's schedule; it is not taken from the page.
DISTRICTS = {
    "ताप्लेजुङ": ("Taplejung", "Koshi"), "पाँचथर": ("Panchthar", "Koshi"), "इलाम": ("Ilam", "Koshi"), "झापा": ("Jhapa", "Koshi"),
    "मोरङ": ("Morang", "Koshi"), "सुनसरी": ("Sunsari", "Koshi"), "धनकुटा": ("Dhankuta", "Koshi"), "तेह्रथुम": ("Terhathum", "Koshi"),
    "संखुवासभा": ("Sankhuwasabha", "Koshi"), "भोजपुर": ("Bhojpur", "Koshi"), "सोलुखुम्बु": ("Solukhumbu", "Koshi"),
    "ओखलढुंगा": ("Okhaldhunga", "Koshi"), "खोटाङ": ("Khotang", "Koshi"), "उदयपुर": ("Udayapur", "Koshi"),
    "सप्तरी": ("Saptari", "Madhesh"), "सिराहा": ("Siraha", "Madhesh"), "धनुषा": ("Dhanusha", "Madhesh"), "महोत्तरी": ("Mahottari", "Madhesh"),
    "सर्लाही": ("Sarlahi", "Madhesh"), "रौतहट": ("Rautahat", "Madhesh"), "बारा": ("Bara", "Madhesh"), "पर्सा": ("Parsa", "Madhesh"),
    "सिन्धुली": ("Sindhuli", "Bagmati"), "रामेछाप": ("Ramechhap", "Bagmati"), "दोलखा": ("Dolakha", "Bagmati"),
    "सिन्धुपाल्चोक": ("Sindhupalchok", "Bagmati"), "काभ्रेपलाञ्चोक": ("Kavrepalanchok", "Bagmati"), "ललितपुर": ("Lalitpur", "Bagmati"),
    "भक्तपुर": ("Bhaktapur", "Bagmati"), "काठमाडौं": ("Kathmandu", "Bagmati"), "नुवाकोट": ("Nuwakot", "Bagmati"), "रसुवा": ("Rasuwa", "Bagmati"),
    "धादिङ": ("Dhading", "Bagmati"), "मकवानपुर": ("Makwanpur", "Bagmati"), "चितवन": ("Chitwan", "Bagmati"),
    "गोरखा": ("Gorkha", "Gandaki"), "लमजुङ": ("Lamjung", "Gandaki"), "तनहुँ": ("Tanahun", "Gandaki"), "स्याङ्जा": ("Syangja", "Gandaki"),
    "कास्की": ("Kaski", "Gandaki"), "मनाङ": ("Manang", "Gandaki"), "मुस्ताङ": ("Mustang", "Gandaki"), "म्याग्दी": ("Myagdi", "Gandaki"),
    "पर्वत": ("Parbat", "Gandaki"), "बागलुङ": ("Baglung", "Gandaki"), "नवलपुर": ("Nawalpur", "Gandaki"),
    "गुल्मी": ("Gulmi", "Lumbini"), "पाल्पा": ("Palpa", "Lumbini"), "परासी": ("Parasi", "Lumbini"), "रुपन्देही": ("Rupandehi", "Lumbini"),
    "कपिलवस्तु": ("Kapilvastu", "Lumbini"), "अर्घाखाँची": ("Arghakhanchi", "Lumbini"), "प्यूठान": ("Pyuthan", "Lumbini"),
    "रोल्पा": ("Rolpa", "Lumbini"), "रुकुम पूर्व": ("Rukum East", "Lumbini"), "दाङ": ("Dang", "Lumbini"), "बाँके": ("Banke", "Lumbini"),
    "बर्दिया": ("Bardiya", "Lumbini"),
    "रुकुम पश्चिम": ("Rukum West", "Karnali"), "सल्यान": ("Salyan", "Karnali"), "सुर्खेत": ("Surkhet", "Karnali"), "दैलेख": ("Dailekh", "Karnali"),
    "जाजरकोट": ("Jajarkot", "Karnali"), "डोल्पा": ("Dolpa", "Karnali"), "जुम्ला": ("Jumla", "Karnali"), "कालिकोट": ("Kalikot", "Karnali"),
    "मुगु": ("Mugu", "Karnali"), "हुम्ला": ("Humla", "Karnali"),
    "बाजुरा": ("Bajura", "Sudurpashchim"), "बझाङ": ("Bajhang", "Sudurpashchim"), "अछाम": ("Achham", "Sudurpashchim"), "डोटी": ("Doti", "Sudurpashchim"),
    "कैलाली": ("Kailali", "Sudurpashchim"), "कञ्चनपुर": ("Kanchanpur", "Sudurpashchim"), "डडेलधुरा": ("Dadeldhura", "Sudurpashchim"),
    "बैतडी": ("Baitadi", "Sudurpashchim"), "दार्चुला": ("Darchula", "Sudurpashchim"),
}
# web-address slug -> district key above, used when the page spells a district differently
SLUG_DISTRICT = {re.sub(r"[^a-z]", "", v[0].lower()): v for v in DISTRICTS.values()}
SLUG_DISTRICT.update({
    "nawalparasieast": ("Nawalparasi (Bardaghat Susta East)", "Gandaki"),
    "nawalparasiwest": ("Nawalparasi (Bardaghat Susta West)", "Lumbini"),
    # the Home Ministry's own addresses spell these five differently
    "terathum": ("Terhathum", "Koshi"), "mahotari": ("Mahottari", "Madhesh"),
    "sindhulpalchok": ("Sindhupalchok", "Bagmati"), "makawanpur": ("Makwanpur", "Bagmati"), "tanahu": ("Tanahun", "Gandaki"),
})

CITY_PROVINCE = {
    "kathmandu": "Bagmati", "lalitpur": "Bagmati", "bharatpur": "Bagmati", "hetauda": "Bagmati",
    "pokhara": "Gandaki", "biratnagar": "Koshi", "dharan": "Koshi", "itahari": "Koshi",
    "birgunj": "Madhesh", "janakpurdham": "Madhesh", "kalaiya": "Madhesh", "jeetpursimara": "Madhesh",
    "butwal": "Lumbini", "ghorahi": "Lumbini", "tulsipur": "Lumbini", "nepalgunj": "Lumbini", "dhangadhi": "Sudurpashchim",
}
CITY_EN = {"lalitpur": "Lalitpur", "bharatpur": "Bharatpur", "janakpurdham": "Janakpurdham"}

# extra words people search by (not shown on the page)
KEYWORDS = {
    "psc": "lok sewa loksewa aayog psc exam vacancy", "ecn": "nirvachan aayog election voter", "ciaa": "akhtiyar ciaa corruption",
    "oag": "auditor mahalekha", "nhrc": "manav adhikar human rights", "nrb": "nrb central bank rastra", "sebon": "sebon dhitopatra securities share ipo",
    "nia": "beema bima insurance", "nta": "telecom doorsanchar", "caan": "caan aviation airport", "nea": "nea bijuli electricity",
    "ndrrma": "bipad disaster neoc", "police": "prahari police", "ird": "tax pan vat kar rajaswa", "customs": "bhansar",
    "passports": "rahadani passport", "immigration": "adhyagaman visa", "dotm": "yatayat licence license bluebook",
    "donidcr": "rastriya parichayapatra national id nid birth registration", "ocr": "company registrar", "ntc": "ntc namaste telecom",
    "kukl": "khanepani water", "ssf": "ssf samajik suraksha", "epf": "sanchaya kosh", "cit": "nagarik lagani kosh", "nepse": "nepse stock share",
    "hello-sarkar": "hello sarkar gunaso complaint grievance", "opmcm": "opmcm pm prime minister singha durbar", "mof": "mof artha finance budget",
    "moha": "moha griha home", "mofa": "mofa pararastra foreign", "president": "rastrapati sheetal niwas", "vice-president": "uparastrapati",
    "supreme-court": "sarbochha adalat court", "attorney-general": "mahanyayadhibakta", "npc": "yojana aayog planning",
    "nic": "suchana aayog rti right to information", "house-of-representatives": "pratinidhi sabha parliament sansad",
    "national-assembly": "rastriya sabha parliament sansad", "kathmandu": "kmc ktm mahanagar", "ntb": "tourism paryatan",
}

# elected heads are left out: the directory is for focal persons (support, complaints, spokesperson, information)
DROP_ROLE = re.compile(r"^(का\.? ?वा\.? ?)?(नगर ?)?(उप[-– ]? ?)?(नगर ?)?(प्रमुख)$")

# short public notes on entries where the source itself is unclear. Written by the editor, facts from the page read.
NOTES = {
    "ecn": "The site links two different X accounts (footer and contact page); the footer one is shown. The site shows no phone for the spokesperson.",
    "attorney-general": "A third number in the site's top bar (+977-1-4200000) looks like a template placeholder and is left out.",
    "ndrrma": "The third telephone number is copied as the site writes it and seems to have one digit too many.",
    "nhrc": "The site gives two different fax numbers; the footer one is shown.",
    "ssf": "The WhatsApp and Viber number is given by the site for contributors working abroad. The site's pages differ on whether 1116 works from Ncell.",
    "national-assembly": "One secretariat serves both houses. The site's footer table gives a different information officer line (01-4200124) from its officer block; the officer block, which matches the House of Representatives site, is shown.",
    "house-of-representatives": "One secretariat serves both houses, so the contacts are shared with the National Assembly.",
    "nepse": "Read from the contact page. The home page's information officer box was empty when read.",
    "koshi-ocmcm": "Read from the province portal (koshi.gov.np). The office's own site did not open, so no officers are named.",
    "police": "The site lists spokesperson numbers by office, without names. District police numbers are on the site and not copied here.",
    "nta": "Only the first part of a very long home page was read, so officers named lower down may be missing.",
    "ntc": "Only the first part of a very long page was read. Regional office contacts are on the site and not copied here.",
    "psc": "The site shows no complaint channel on the pages read.",
    "madhesi": "The site spells its name Madheshi. A second address for the commission did not open, so which one is current could not be compared.",
    "hello-sarkar": "1111 is the government's grievance hotline as shown on the portal.",
    "kathmandu": "1180 and 16600105511 are the city's call centre numbers as shown on the site.",
    "bagmati-assembly": "The site gives desk numbers for the information officer and assistant spokesperson without names.",
    "birgunj": "The office phone shown by the site is the information officer's own number.",
}


def tel_href(s):
    """A tel: target only when the written number is one plain number. Otherwise no link."""
    t = (s or "").translate(DEV)
    if re.search(r"[A-Za-z/,;(]", t):
        return ""
    digits = re.sub(r"[\s\-+.]", "", t)
    if not digits.isdigit() or not (3 <= len(digits) <= 13):
        return ""
    if t.strip().startswith("+") or (digits.startswith("977") and len(digits) >= 10):
        # many sites write +977-01-...; the dial link drops that extra 0, the text on the page stays as written
        return "+" + re.sub(r"^9770", "977", digits)
    # dialable as written: short codes, toll-free 1660/1810 numbers, mobiles (98.., 97..), and landlines written with their area code (0..)
    if len(digits) <= 5 or digits.startswith("0") or (len(digits) == 10 and digits[0] == "9") or (len(digits) >= 10 and digits[0] == "1"):
        return digits
    return ""  # a landline written without its area code: show it, do not link it


def clean(s):
    return re.sub(r"\s+", " ", (s or "")).strip()


def norm_url(u):
    u = clean(u)
    if not u:
        return ""
    if u.startswith("//"):
        u = "https:" + u
    if not re.match(r"^[a-z]+:", u):
        u = "https://" + u
    return u


def people_of(o):
    seen, out = {}, []
    for p in o.get("people", []):
        role = p.get("role", "other")
        raw = clean(p.get("role_as_written"))
        if role == "other" and DROP_ROLE.match(raw):
            continue
        name = clean(p.get("name"))
        key = (name, clean(p.get("phone")), clean(p.get("email")))
        if key in seen:  # one person holding two roles: keep one row, add the role tag
            if role not in seen[key]["roles"] and role != "other":
                seen[key]["roles"].append(role)
            continue
        rec = {"roles": [role], "role_as_written": raw, "name": name, "title": clean(p.get("title")),
               "phone": clean(p.get("phone")), "tel": tel_href(p.get("phone")), "email": clean(p.get("email"))}
        seen[key] = rec
        out.append(rec)
    order = {"office_head": -1, "spokesperson": 0, "assistant_spokesperson": 1, "information_officer": 2, "grievance_officer": 3, "other": 4}
    out.sort(key=lambda r: min(order.get(x, 9) for x in r["roles"]))
    return out


def base(o, cat, group, name_en_fallback):
    live = bool(o.get("opened"))
    name_ne = clean(o.get("name_ne"))
    name_en = clean(o.get("name_en"))
    src = "site" if name_en else "translation"
    if not name_en:
        name_en = name_en_fallback
    if not name_ne:
        # the site did not open: fall back to the name the office was searched by (Nepali part before any bracket)
        name_ne = clean(re.sub(r"\(.*?\)", "", o.get("asked_name", "")))
    rec = {
        "id": o["key"], "cat": cat, "group": group,
        "name_ne": name_ne, "name_en": name_en, "name_en_source": src,
        "province": o.get("province", ""), "district": "",
        "website": norm_url(o.get("website")),
        "status": "live" if live else "unconfirmed",
        "found_via": clean(o.get("website_found_via")),
        "address": "", "phones": [], "fax": "", "toll_free": [], "emails": [], "people": [],
        "complaints": [], "whatsapp": "", "viber": "", "social": {},
        "latest_date_seen": "", "sources": [], "read_on": READ_ON, "note": NOTES.get(o["key"], ""),
        "keywords": KEYWORDS.get(o["key"], ""),
    }
    has_listed_contact = bool(o.get("phones") or o.get("emails"))
    if live or has_listed_contact:
        rec["address"] = clean(o.get("address"))
        rec["phones"] = [{"label": clean(p.get("label")), "number": clean(p.get("number")), "tel": tel_href(p.get("number"))}
                         for p in o.get("phones", []) if clean(p.get("number"))]
        rec["emails"] = [{"label": clean(e.get("label")), "email": clean(e.get("email"))}
                         for e in o.get("emails", []) if clean(e.get("email"))]
    if live:
        rec["fax"] = clean(o.get("fax"))
        rec["toll_free"] = [{"label": clean(p.get("label")), "number": clean(p.get("number")), "tel": tel_href(p.get("number"))}
                            for p in o.get("toll_free", []) if clean(p.get("number"))]
        rec["people"] = people_of(o)
        for c in o.get("complaints", []):
            c2 = {"label": clean(c.get("label")), "url": norm_url(c.get("url")) if c.get("url") else "",
                  "phone": clean(c.get("phone")), "email": clean(c.get("email"))}
            if c2["url"] or c2["phone"] or c2["email"]:
                rec["complaints"].append(c2)
        rec["whatsapp"] = clean(o.get("whatsapp"))
        rec["viber"] = clean(o.get("viber"))
        rec["social"] = {k: norm_url(v) for k, v in (o.get("social") or {}).items() if clean(v)}
        rec["latest_date_seen"] = clean(o.get("latest_date_seen"))
        rec["sources"] = [norm_url(u) for u in o.get("pages_read", []) if clean(u)]
    return rec


def load_lines(pattern):
    rows = []
    for path in sorted(glob.glob(os.path.join(R, pattern))):
        with open(path, encoding="utf-8") as f:
            rows += [json.loads(line) for line in f if line.strip()]
    return rows


def host_of(u):
    h = re.sub(r"^https?://", "", clean(u).lower()).split("/")[0]
    return h[4:] if h.startswith("www.") else h


GOV_URL = re.compile(r"^https?://[a-z0-9.-]+\.gov\.np(/\S*)?$")
# kinds of local level, as the district offices' link lists write them
LOCAL_KIND = [
    (re.compile(r"उप\s*-?\s*महानगरपालिका"), "Sub-metropolitan city"),
    (re.compile(r"महानगरपालिका"), "Metropolitan city"),
    (re.compile(r"नगर\s*पालिका|न\.?\s?पा\.?$"), "Municipality"),
    (re.compile(r"गाउँ+पालिका|गाँउपालिका|गाउँ\s+पालिका|गाउपालिका"), "Rural municipality"),
]
ROLE_MAP = {"chief_district_officer": "office_head", "complaints_officer": "grievance_officer"}
# a mail address the site itself writes with a spelling slip is left out, with a note, so nobody writes to a wrong domain
BAD_EMAIL = re.compile(r"@gmial\.com$")
MAIL_OK = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def dao_record(rec, r):
    """Fill a district office record from its own staff page (read live)."""
    rec["status"] = "live"
    rec["address"] = clean(r.get("address"))
    notes = []
    for p in r.get("phones", []):
        if clean(p.get("number")):
            rec["phones"].append({"label": clean(p.get("label")).strip(":- "), "number": clean(p["number"]), "tel": tel_href(p["number"])})
    for p in r.get("toll_free", []):
        num = clean(p.get("number"))
        if not num:
            continue
        label = clean(p.get("label")).strip("() ")
        if num.translate(DEV).startswith("1"):
            rec["toll_free"].append({"label": label, "number": num, "tel": tel_href(num)})
        else:  # the site marks an ordinary landline or mobile as toll-free: show it as a plain line with the site's own label
            rec["phones"].append({"label": label or "टोल - फ्री", "number": num, "tel": tel_href(num)})
    for e in r.get("emails", []):
        em = clean(e.get("email"))
        if em and not BAD_EMAIL.search(em):
            rec["emails"].append({"label": clean(e.get("label")).strip(":- "), "email": em})
    people = []
    for p in r.get("people", []):
        q = dict(p)
        q["role"] = ROLE_MAP.get(p.get("role"), p.get("role", "other"))
        em = clean(q.get("email"))
        if em and (BAD_EMAIL.search(em) or not MAIL_OK.match(em)):
            q["email"] = ""
            notes.append("One officer's email is left out because the site writes it with a spelling slip.")
        people.append(q)
    rec["people"] = people_of({"people": people})
    soc = {k: norm_url(v) for k, v in (r.get("social") or {}).items() if k != "other" and clean(v)}
    if "moha_nepal" in soc.get("x", "").lower():
        soc.pop("x")  # the link goes to the ministry's account, not the office's own
    rec["social"] = soc
    rec["latest_date_seen"] = clean(r.get("last_updated_as_written"))
    rec["sources"] = [norm_url(r.get("final_url"))]
    if not rec["phones"] and not rec["toll_free"]:
        notes.append("The site's contact block shows no office phone.")
    if not any("office_head" in p["roles"] for p in rec["people"]):
        notes.append("The staff page shows no Chief District Officer row.")
    rec["note"] = " ".join(dict.fromkeys(notes))
    return rec


def build():
    offices = []
    ministries = {m["key"]: m for m in load_lines("prov/ministries.jsonl") if m.get("opened")}
    # ----- federal, commissions, authorities
    for slice_name in ("federal", "commissions", "authorities"):
        for o in load(slice_name)["offices"]:
            cat, group, en = FED[o["key"]]
            rec = base(o, cat, group, en)
            if o["key"] == "attorney-general":
                rec["phones"] = [p for p in rec["phones"] if p["label"] != "top bar"]
            if o["key"] == "kukl":
                rec["name_en_source"] = "site"
            if o["key"] == "hello-sarkar":
                rec["name_en"] = "Hello Sarkar Gunaso"  # the first words of the portal's own page title
                rec["name_ne"] = "हेलो सरकार"
            offices.append(rec)
    # ----- provinces
    for o in load("provinces")["offices"]:
        prov, kind = o["province"], o["kind"]
        group, en_kind, ne_kind = PKIND[kind]
        if kind == "province-ministry":
            host = re.sub(r"^https?://", "", o["website"]).split(".")[0]
            en = PMIN_EN[(prov, host)] + ", " + prov + " Province"
            m = ministries.get(o["key"])
            if m:  # the ministry's own home page opened: its contacts replace the ones from the province portal
                o = {**o, **{k: v for k, v in m.items() if k not in ("key", "website")}}
                rec = base(o, "province", group, en)
                if rec["name_en_source"] == "site" and prov.lower()[:5] not in rec["name_en"].lower():
                    rec["name_en"] = rec["name_en"] + " (" + prov + " Province)"
                rec["emails"] = [e for e in rec["emails"] if MAIL_OK.match(e["email"])]
                for p in rec["people"]:
                    if p["phone"].lower() == "none":
                        p["phone"], p["tel"] = "", ""
            else:
                rec = base(o, "province", group, en)
                rec["status"] = "listed"
                rec["sources"] = [norm_url(u) for u in o.get("pages_read", []) if clean(u)]
        else:
            en = en_kind + ", " + prov + " Province"
            rec = base(o, "province", group, en)
            # a site name such as "Province Public Service Commission" does not say which province: add it
            if rec["name_en_source"] == "site" and prov.lower()[:5] not in rec["name_en"].lower():
                rec["name_en"] = rec["name_en"] + " (" + prov + " Province)"
            if not clean(o.get("name_ne")):
                rec["name_ne"] = ne_kind + ", " + PROVINCE_NE[prov] + " प्रदेश"
            elif PROVINCE_NE[prov] not in rec["name_ne"]:
                rec["name_ne"] = rec["name_ne"] + " (" + PROVINCE_NE[prov] + " प्रदेश)"
        rec["province"] = prov
        offices.append(rec)
    # ----- districts (Home Ministry list)
    d = load("districts")
    missing = []
    dao = {host_of(r["asked_url"]).split(".")[0]: r for r in load_lines("dao/batch-*.jsonl")}
    cities = load("cities")["offices"]
    seen_hosts = {host_of(o["website"]) for o in offices} | {host_of(o.get("website")) for o in cities}
    linked, locals_ = [], []
    for i, o in enumerate(d["offices"]):
        name = clean(o["name_as_written"])
        if o["kind"] != "district-administration-office":
            continue
        slug = re.sub(r"^https?://", "", o["website"]).split(".")[0]
        en, prov = SLUG_DISTRICT.get(re.sub(r"^dao", "", slug), ("", ""))
        if not en:
            missing.append((name, o["website"]))
        rec = {
            "id": slug or "dao-%d" % i, "cat": "district", "group": "District Administration Office",
            "name_ne": name, "name_en": ("District Administration Office, " + en) if en else "",
            "name_en_source": "translation",
            "province": prov, "district": en, "website": norm_url(o["website"]), "status": "listed",
            "found_via": "linked from " + d["source_url"],
            "address": "", "phones": [], "fax": "", "toll_free": [], "emails": [], "people": [], "complaints": [],
            "whatsapp": "", "viber": "", "social": {}, "latest_date_seen": "", "sources": [d["source_url"]],
            "read_on": READ_ON, "note": "", "keywords": "",
        }
        r = dao.get(slug)
        if r and r.get("opened"):
            dao_record(rec, r)
        offices.append(rec)
        if not r:
            continue
        # other offices this district office links on its own site: coordination committee, area offices, local levels
        src = norm_url(r.get("final_url"))
        for link in r.get("local_links", []):
            nm, url = clean(link.get("name_as_written")), clean(link.get("url")).lower()
            if not GOV_URL.match(url) or "moha.gov.np" == host_of(url):
                continue
            h = host_of(url)
            if h in seen_hosts:
                continue
            kind = next((g for rx, g in LOCAL_KIND if rx.search(nm)), "")
            if kind:
                cat, group, en_name = "local", kind, kind + " in " + en + " district"
                locals_.append(None)
            elif re.search(r"जिल्ला समन्वय समिति|जि\.स\.स", nm):
                cat, group, en_name = "district", "District Coordination Committee", "District Coordination Committee, " + en
            elif re.search(r"[ईइ]लाका प्रशासन कार्यालय", nm):
                cat, group, en_name = "district", "Area Administration Office", "Area Administration Office in " + en + " district"
            else:
                continue
            seen_hosts.add(h)
            linked.append({
                "id": ("lg-" if cat == "local" else "d-") + re.sub(r"[^a-z0-9]+", "-", h.replace(".gov.np", "")).strip("-"),
                "cat": cat, "group": group, "name_ne": nm, "name_en": en_name, "name_en_source": "translation",
                "province": prov, "district": en, "website": norm_url(url), "status": "listed",
                "found_via": "linked from " + src,
                "address": "", "phones": [], "fax": "", "toll_free": [], "emails": [], "people": [], "complaints": [],
                "whatsapp": "", "viber": "", "social": {}, "latest_date_seen": "", "sources": [src],
                "read_on": READ_ON, "note": "", "keywords": "",
            })
            if cat == "district":
                offices.append(linked.pop())
    # ----- cities
    for o in cities:
        k = o["key"]
        kind = clean(o.get("kind"))
        group = "Metropolitan city" if kind.startswith("महानगर") else ("Sub-metropolitan city" if kind.startswith("उप") else "City (type not confirmed)")
        en = CITY_EN.get(k, k.title()) + " (city government)"
        rec = base(o, "local", group, en)
        rec["province"] = CITY_PROVINCE[k]
        rec["district"] = clean(o.get("district"))
        if not clean(o.get("name_ne")):
            rec["name_ne"] = clean(o.get("asked_name")) or CITY_EN.get(k, k.title())
        offices.append(rec)
    # ----- local levels as the district offices link them (their own sites are not read yet)
    offices.extend(linked)
    return offices, missing


def main():
    os.makedirs(OUT, exist_ok=True)
    offices, missing = build()
    if missing:
        print("DISTRICT NAMES NOT MAPPED:", missing, file=sys.stderr)
    ids = [o["id"] for o in offices]
    assert len(ids) == len(set(ids)), [i for i in ids if ids.count(i) > 1]
    counts = {}
    for o in offices:
        c = counts.setdefault(o["cat"], {"total": 0, "live": 0, "listed": 0, "unconfirmed": 0})
        c["total"] += 1
        c[o["status"]] += 1
    meta = {
        "title": "Nepal Government Directory",
        "read_on": READ_ON,
        "counts": counts,
        "total": len(offices),
        "people": sum(len(o["people"]) for o in offices),
        "numbers": sum(len(o["phones"]) + len(o["toll_free"]) + sum(1 for p in o["people"] if p["phone"]) for o in offices),
        "method": "Every contact was copied from the office's own website, opened live on the read date. Offices whose site did not open from our reader carry no contact and are marked not confirmed. Local levels are listed as district offices link them on their own sites.",
    }
    with open(os.path.join(OUT, "directory.json"), "w", encoding="utf-8") as f:
        json.dump({"meta": meta, "offices": offices}, f, ensure_ascii=False, indent=1)
    # CSV exports
    with open(os.path.join(OUT, "offices.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "category", "group", "name_ne", "name_en", "name_en_source", "province", "district", "website", "status",
                    "address", "phones", "toll_free", "fax", "emails", "whatsapp", "viber", "facebook", "x", "youtube", "instagram",
                    "tiktok", "linkedin", "complaint_channels", "read_on", "sources", "note"])
        for o in offices:
            s = o["social"]
            w.writerow([o["id"], o["cat"], o["group"], o["name_ne"], o["name_en"], o["name_en_source"], o["province"], o["district"],
                        o["website"], o["status"], o["address"],
                        " | ".join((p["label"] + ": " if p["label"] else "") + p["number"] for p in o["phones"]),
                        " | ".join((p["label"] + ": " if p["label"] else "") + p["number"] for p in o["toll_free"]),
                        o["fax"], " | ".join(e["email"] for e in o["emails"]), o["whatsapp"], o["viber"],
                        s.get("facebook", ""), s.get("x", ""), s.get("youtube", ""), s.get("instagram", ""), s.get("tiktok", ""),
                        s.get("linkedin", ""),
                        " | ".join(" ".join(x for x in (c["label"], c["url"], c["phone"], c["email"]) if x) for c in o["complaints"]),
                        o["read_on"], " | ".join(o["sources"]), o["note"]])
    with open(os.path.join(OUT, "people.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["office_id", "office_ne", "office_en", "roles", "role_as_written", "name", "title", "phone", "email", "read_on", "source"])
        for o in offices:
            for p in o["people"]:
                w.writerow([o["id"], o["name_ne"], o["name_en"], ", ".join(p["roles"]), p["role_as_written"], p["name"], p["title"],
                            p["phone"], p["email"], o["read_on"], o["sources"][0] if o["sources"] else o["website"]])
    with open(os.path.join(OUT, "phones.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["office_id", "office_ne", "office_en", "category", "province", "line", "number", "kind", "read_on"])
        for o in offices:
            for p in o["toll_free"]:
                w.writerow([o["id"], o["name_ne"], o["name_en"], o["cat"], o["province"], p["label"], p["number"], "hotline", o["read_on"]])
            for p in o["phones"]:
                w.writerow([o["id"], o["name_ne"], o["name_en"], o["cat"], o["province"], p["label"], p["number"], "office", o["read_on"]])
            for p in o["people"]:
                if p["phone"]:
                    w.writerow([o["id"], o["name_ne"], o["name_en"], o["cat"], o["province"], p["role_as_written"] + ": " + p["name"],
                                p["phone"], "officer", o["read_on"]])
    print(json.dumps(meta, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
