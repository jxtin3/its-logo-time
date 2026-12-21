# Type and colour (intermediate to advanced)

## Choosing a typeface

Decide what the letters must do, then look. Do not scroll fonts hoping for an idea.

| Want | Look for | Open fonts to try (Google Fonts) |
|---|---|---|
| Plain, modern, confident | Geometric or neutral sans | Sora, Outfit, Manrope, Figtree, Albert Sans |
| Technical, precise | Squared or mono details | Space Grotesk, IBM Plex Sans, JetBrains Mono, Chakra Petch |
| Friendly, food, kids | Rounded, heavy | Baloo 2, Nunito, Fredoka, Quicksand |
| Loud, street, sport | Condensed or very heavy | Anton, Archivo Black, Bebas Neue, Big Shoulders Display |
| Premium, editorial | High-contrast serif | Cormorant Garamond, Playfair Display, Bodoni Moda, DM Serif Display |
| Warm, crafted | Soft or old-style serif | Fraunces, Lora, Young Serif, Gloock |
| Heritage, badge | Slab or engraved | Roboto Slab, Zilla Slab, Rokkitt, Cinzel |
| Personal | Script, used sparingly | Caveat, Pacifico, Sacramento |

Try three to five with the real name, stacked:
`outline_text.py "Name" --font a.ttf --font b.ttf --font c.ttf -o options.svg`

Judge the letters this name actually has. A font with a beautiful g is wasted on "Matilda". Check pairs that
confuse people: I and l, rn and m, cl and d, 0 and O. Check accents and ñ early. Avoid fonts whose look
belongs to one famous brand or one decade, unless that is the point.

## Making it a wordmark and not just typing

1. **Case**: lowercase feels open, capitals feel formal and need extra tracking (+20 to +100).
2. **Weight**: bold to black for signs and avatars, medium for calm brands. Thin strokes vanish when small.
3. **Tracking**: big bold lowercase usually wants -10 to -30. Small text wants 0 or more.
4. **Kerning**: the space between letters should look like equal amounts of sand. Round next to round sits
   closest, straight next to straight widest. Watch AV, To, Ty, We, LT, Ka, r followed by a round letter.
   Check it upside down or blurred so you see spaces and not words. Fix with `kern={"To": -40}`.
5. **One owned detail**: a cut angle, joined pair, missing crossbar or shaped dot. Just one, and repeat it
   only if it repeats naturally.

Two-word names: use weight or colour to separate them if there is no space, or stack them flush left.
Slogans: separate file, at least 40 % of the name's height if it must appear, never in the small version.

## Choosing colour

Order of reasons: different from competitors, legible, suits the tone, liked by the owner.

| Hue | Common reading | Crowded in |
|---|---|---|
| Red | Energy, appetite, urgency | Food, retail, video |
| Orange | Friendly, active, low cost | Delivery, DIY |
| Yellow | Optimism, attention | Fast food, tools. Weak on white |
| Green | Nature, money, health | Eco, finance, pharmacy |
| Blue | Trust, calm, order | Banks, tech, health. The most crowded |
| Purple | Imagination, luxury | Beauty, streaming, "AI" gradients |
| Pink | Playful, bold, caring | Beauty, sweets |
| Brown, cream | Craft, warmth | Coffee, bakery |
| Black, white | Confident, formal | Fashion, luxury |

Meanings change with culture and context, so treat them as tendencies and ask about local ones.

**Recipe**: one main colour, a dark neutral tinted with it in place of pure black, a light tint for
backgrounds, and at most one accent opposite in warmth. Use about 60 % neutral, 30 % main and 10 % accent in
layouts. Inside the logo itself use one colour, or two if the second one marks the idea.

**Checks**
- Contrast: aim for at least 3:1 against the background, and 4.5:1 if letters are small. Accessibility
  rules (WCAG) exempt logos, but customers with weak eyesight or a phone in sunlight are not exempt.
  `check_logo.py` prints the numbers.
- Greyscale: two colours with the same lightness turn into one grey. The proof sheet shows this.
- Dark mode: dark blue, brown and purple disappear on black. Choose an on-dark colour and pass it with
  `--on-dark "#OLD=#NEW"`.
- Print: very bright screen colours (neon green, electric blue, hot pink) cannot be matched with normal ink.
  Say so before the client falls in love with them. Pantone or spot ink helps for signage and packaging.

**Gradients**: allowed as an extra version for screens. The flat version is the master, because stamps,
embroidery, engraving and one-colour print cannot hold a gradient.
