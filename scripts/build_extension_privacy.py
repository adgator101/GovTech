#!/usr/bin/env python3
"""Builds extension/privacy/index.html: the privacy policy of the GovTech Nepal: Government Directory browser extension.
Header, icons and footer are taken from the landing page so the look stays the same. No dependencies."""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ISSUES = "https://github.com/nirajbhusal/GovTech/issues"

src = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
sprite = re.search(r'<svg xmlns="http://www.w3.org/2000/svg" style="position:absolute.*?</svg>', src, re.S).group(0)
header = re.search(r'<header class="top">.*?</header>', src, re.S).group(0)
footer = re.search(r'<footer class="foot">.*?</footer>', src, re.S).group(0)


def up(html):
    """Point the landing page's own links two folders up."""
    html = html.replace('href="./"', 'href="../../"')
    return html.replace('href="directory/', 'href="../../directory/')


BODY = f"""
<main>
<section class="policy"><div class="wrap">
  <p class="eyebrow">Browser extension <span lang="ne">ब्राउजर एक्सटेन्सन</span></p>
  <h1>Privacy policy</h1>
  <p class="lead">GovTech Nepal: Government Directory, version 1.0.0. Dated 28 December 2026.</p>

  <div class="card key">
    <h2>In short</h2>
    <p>The extension does not collect, send, share or sell any personal data. Everything it does happens inside your browser.</p>
  </div>

  <div class="grid">
    <div class="card">
      <h2>What the extension does</h2>
      <p>It helps you find Nepal's government websites and related public pages. You search from its popup, or by typing <b>np</b> and a space in the address bar. The list it searches is packed inside the extension, so your search runs on your own device and what you type is not sent anywhere.</p>
    </div>
    <div class="card">
      <h2>Permissions</h2>
      <p>It asks for no Chrome permissions and no access to any website. It cannot read the pages you visit, your browsing history, your bookmarks or your files. When you pick a result, it opens that address in a tab.</p>
    </div>
    <div class="card">
      <h2>What stays on your device</h2>
      <p>One setting: the language you choose, English or Nepali, is saved in the extension's own storage in your browser so the popup opens in the same language next time. The first time, it looks at your browser's language to choose which one to show. Removing the extension removes this setting.</p>
    </div>
    <div class="card">
      <h2>What it does not have</h2>
      <p>No account or sign-in, no analytics, no advertising, no tracking and no cookies. It loads no code from the internet and contacts no server of ours or of anyone else. Its data, fonts and icons all come from inside the extension.</p>
    </div>
    <div class="card">
      <h2>Sites you open from it</h2>
      <p>A result takes you to another website, such as a government office's site or the GovTech Nepal site. Those sites are run by others and handle your visit under their own rules. Installing from the Chrome Web Store is handled by Google under its own policy.</p>
    </div>
    <div class="card">
      <h2>Who makes it</h2>
      <p>GovTech Nepal is an independent, open-source community project. It is not a government office and is not affiliated with the Government of Nepal.</p>
    </div>
  </div>

  <div class="card">
    <h2>Questions</h2>
    <p>Ask a question or report a problem by opening an issue on <a href="{ISSUES}" rel="noopener" target="_blank">GovTech Nepal's GitHub</a>. This policy describes version 1.0.0 of the extension.</p>
  </div>
</div></section>
</main>
"""

CSS = """
.policy{padding:2.6rem 0 3rem}
.policy .eyebrow{color:var(--link);font-weight:600;letter-spacing:.04em;text-transform:uppercase;font-size:.85rem;margin:0 0 .4rem}
.policy .eyebrow span{text-transform:none;letter-spacing:0;color:var(--muted);margin-left:.4rem}
.policy h1{font-family:Khand,Mukta,sans-serif;font-size:clamp(2rem,5vw,2.8rem);line-height:1.1;margin:0 0 .5rem;color:var(--text)}
.policy .lead{color:var(--muted);margin:0 0 1.4rem;max-width:70ch}
.policy .card{border:1px solid var(--line);border-radius:14px;padding:1rem 1.15rem;background:var(--surface);margin:0 0 .9rem}
.policy .card h2{font-size:1.08rem;margin:0 0 .35rem;color:var(--text)}
.policy .card p{margin:0;line-height:1.6;max-width:75ch}
.policy .card.key{border-left:4px solid var(--primary)}
.policy .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:.9rem;margin:0 0 .9rem}
.policy .grid .card{margin:0}
.policy a{color:var(--link)}
"""

page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Privacy policy · GovTech Nepal: Government Directory extension</title>
<meta name="description" content="Privacy policy of the GovTech Nepal: Government Directory browser extension. It collects no personal data and works inside your browser.">
<meta name="theme-color" content="#0B1530">
<link rel="icon" href="../../directory/assets/mark.svg" type="image/svg+xml">
<link rel="stylesheet" href="../../directory/directory.css">
<link rel="stylesheet" href="../../landing.css">
<style>{CSS}</style>
<script>try{{var t=localStorage.getItem('gtn-theme');if(t)document.documentElement.setAttribute('data-theme',t)}}catch(e){{}}</script>
</head>
<body class="landing">
{sprite}
{up(header).replace('<a class="skip"', '<a class="skip"')}
{BODY}
{up(footer)}
<script src="../../landing.js" defer></script>
</body>
</html>
"""
out = os.path.join(ROOT, "extension", "privacy", "index.html")
os.makedirs(os.path.dirname(out), exist_ok=True)
open(out, "w", encoding="utf-8").write(page)
print("wrote", out, len(page), "bytes")
