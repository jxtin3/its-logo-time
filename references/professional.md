# Professional and client work

Contents: 1 Process · 2 Agreement and pricing · 3 Logo system · 4 Guidelines · 5 Files · 6 Rights and trademarks

## 1. Process

| Stage | You do | Client gives | Finish with |
|---|---|---|---|
| Discover | Questionnaire, competitor board | Answers, examples they like and dislike, and why | A one-page brief they approve |
| Explore | 10 or more ideas, 3 developed in black | Reaction to ideas, not to colour | One chosen direction, in writing |
| Refine | Shape, spacing, colour, small version | One combined list of changes | Final approval, in writing |
| Deliver | Package, guidelines, rights note | Final payment | Files, and a short walkthrough |

Useful questions: What should people say about you after one visit? Who do you lose customers to? Where will the
logo be seen in the next three months? What must it never look like? Who makes the final decision? The last one
prevents most endless revisions.

Present in context (sign, phone, cup, shirt), with the reason before the picture. Show at most three
directions, never one you would hate to finish. Ask for problems ("it looks slow"), not solutions ("make it
red").

## 2. Agreement and pricing

Agree in writing before drawing: what is included (concepts, revision rounds, file types), dates, price and
payment steps, what counts as extra, who owns what and when, whether you may show it in your portfolio, and what
happens if the project stops. A deposit before starting is normal.

Price by scope, not by hours seen. Three packages make choosing easy:

| | Starter | Standard | Complete |
|---|---|---|---|
| Concepts | 1 | 3 | 3 |
| Revision rounds | 1 | 2 | 3 |
| Files | PNG, SVG | Full package | Full package |
| Extras | none | Dark, one-colour, icons | Guidelines, social kit, stationery |

For amounts, look at current local and platform prices together with the person. Do not invent a "standard
rate". Explain what moves a price: size of the business, number of uses, risk, speed, experience. On a
marketplace, promise only what the listing states, and tell the buyer truthfully which tools, fonts or stock
parts you used. Some platforms have rules on AI use, so check the current ones.

This is general information. Contracts and taxes need a local professional.

## 3. Logo system

- **Primary lockup**, plus **stacked** for square spaces, **symbol**, **wordmark**, and a **small version**.
- **Clear space**: tie it to a part of the logo, such as the height of the "o" on every side.
- **Minimum sizes**: from `check_logo.py`, with a margin. State them for screen (px) and print (mm).
  In print, keep positive lines at or above 0.25 mm and reversed lines at or above 0.35 mm, or ask the printer.
- **Versions**: colour, on dark, black, white.
- **Sub-brands**: one fixed pattern (symbol plus name in the lighter weight), not a new logo each time.
- **Motion**, if needed: one short movement that explains the idea, ending on the normal logo.

## 4. Guidelines

One page is enough for a small business. Larger brands need 8 to 20 pages. Order: idea in one sentence, the
versions and when to use each, clear space and minimum size, colours (HEX, RGB, CMYK, and Pantone if matched),
typefaces with licences, correct and incorrect use (4 to 6 small pictures), examples in use, contact.

Make it in whatever document, slide or design tool is available, with the real files placed in it. Show wrong
uses, since people follow pictures and skip paragraphs.

## 5. Files

`build_package.py` makes this set and blocks masters with live text, fake holes or fusing colours.

| Use | File |
|---|---|
| Website, app, design tools | SVG |
| Printer, signs, embroidery | PDF, vector |
| Office, email, social | PNG, transparent |
| Browser tab | `favicon.svg` and `favicon.ico` |
| iPhone home screen | `apple-touch-icon.png`, 180 px, no transparency |
| Android and web app | 192 and 512 px, plus maskable 512 px |
| Avatar | 1024 px square, safe inside a circle |

Maskable icons keep everything important inside a centred circle with a radius of 40 % of the icon width,
because phones crop the outside (source: web.dev/articles/maskable-icon). Platform sizes change, so check the
platform's current page before an upload.

```html
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
```

The PDFs are RGB. For colour-critical print, convert in a print application with the printer's colour profile and
check a proof. Browser and web-form uploads of SVG from strangers can carry scripts. Serve them with care, and
reject those that `check_logo.py` marks as active content.

## 6. Rights and trademarks

Facts below were checked in December 2026. Rules change and differ by country, so check again for real cases and
send legal questions to a trademark lawyer. Never tell a client that a logo is "copyright free", "unique" or
"guaranteed registrable".

**Search before approval.** (1) Reverse image search of the symbol. (2) Web and app-store search of the name.
(3) The national trademark database and WIPO's Global Brand Database, for the same or similar signs in the same
or related business classes. In the Philippines that is IPOPHL (ipophil.gov.ph), which links both. The
Philippines gives rights to the first to file, so registering early matters. A clean search lowers the risk and
does not remove it.

**Fonts.** Google's own FAQ says its fonts may be used in any logo. Commercial fonts usually allow logos under a
desktop licence, but read it: some forbid changing letters or want an extra licence. Do not pass font files to
the client unless the licence allows it. Free-for-personal-use fonts are not allowed in client work.

**Canva and stock.** Canva's help pages say its logo templates and stock graphics are licensed non-exclusively, so
a logo made with them cannot be registered as a trademark. Basic shapes, lines and its fonts are fine. Icon
sites and marketplaces have similar limits. Draw the symbol yourself, then upload the SVG to Canva for use.

**AI.** The US Copyright Office (report of January 2025) holds that prompts alone do not make the user the author,
so a purely generated image may have no copyright protection there. Human drawing, selection and arrangement can
be protected. Other countries differ. Trademark protection is separate and rests on use or registration, not on
authorship. Keep sketches and working files, and be open with the client about how the logo was made.

**Handover note.** On final payment, transfer the rights to the chosen design in writing. State what stays with you
(unused concepts, portfolio use) and what cannot be transferred (fonts, stock, platform templates).
