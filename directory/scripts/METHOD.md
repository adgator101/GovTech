# How each office was read

The directory is for people who will phone and write to these contacts, so accuracy comes before coverage.

1. The office's official website address was found by web search, preferring the office's own domain, or taken from a link on an official page that opened.
2. The home page was opened live in a browser on the read date. If the home page lacked contacts, one more page was read (Contact, RTI or staff).
3. These were copied exactly as written, Devanagari kept as Devanagari and digits kept as written:
   - names in Nepali and in English, only as the site writes them
   - address, phone numbers with their labels, fax, toll-free numbers, email addresses
   - spokesperson, assistant spokesperson, information officer, complaints or nodal officer: role as written, name, post, phone, email
   - complaint links, hotlines and emails; WhatsApp or Viber numbers
   - social media links exactly as the page links them
   - the newest date on the page, to show the site is current
4. Every person and every number keeps an `evidence` string in `data/research/*.json`: the short text from the page it came from.
5. Nothing was taken from memory, cached copies, archives or third-party directories. What a page did not show was left empty.
6. A site that did not open was tried once more at the end, then recorded with its error and no contacts. A site showing a human check was left alone.
7. A second, independent read of 12 offices compared every number, name and link with the live pages (`data/research/spotcheck.json`).

8. District Administration Offices were read on their own staff page (`/members` on each office's site under moha.gov.np): the footer contact block, the follow links, and from the staff table only the Chief District Officer and the rows the office itself marks as information officer, spokesperson or complaints officer. Other staff are left out.
9. The links each district office lists on its own site (coordination committee, area administration offices, municipalities and rural municipalities) are listed with their addresses as "from an official list". Those sites themselves were not opened.
10. Provincial ministries were read on their own home page where it opened; otherwise the contact the province portal shows is kept and the entry stays "from an official list".

Elected heads (mayors, deputy mayors) are left out on purpose. The directory lists focal persons: spokesperson, information officer, complaints officer, chief administrative officer and other named contact persons.
