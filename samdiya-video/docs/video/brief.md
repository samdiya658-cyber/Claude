# SAMDIYA store film: brief

## Inputs
- Format: 9:16 vertical, 1080x1920, 30 fps, ~30 s (owner).
- Logo: owner's PNG, converted to transparent `public/img/logo-{full,icon,word}.png`.
- Brand: from samdiya.com computed styles. Playfair Display (headings), Inter (UI), ink #1E1E1E, brown #8C6D53, paper #F5F0EA, sale red #E53935 (offer scene only).
- Photos: product room shots from the store's Shopify CDN. UI: mobile product page captured 2026-12-24 (Blue Bear kids wardrobe).
- Soundtrack: synthesized by Claude (`music/compose.py`), 120 BPM pop groove, C-G-Am-F. Beat grid rated "good".
- No voiceover.

## Visual argument
SAMDIYA turns every room into an ordered one, and buying it is one tap.

## Script (on-screen words)
1. Hook (0-3.5 s): "A place for everything." over a tidy entryway.
2. Logo (3.5-6.5 s): SAMDIYA, Organize · Simplify · Elevate (wipes in on the music's lift).
3. Categories (6.5-12.5 s): Shoe racks / Wardrobes / Kids' storage / Kitchen.
4. Product (12.5-18.5 s): the real mobile product page scrolls; "Add to Cart" is tapped; cart shows 1.
5. Offer (18.5-22.5 s): "Buy 1 Get 2 FREE".
6. Trust (22.5-26.5 s): Free delivery · Cash on delivery · 7-day returns · Ships in 24-48 h.
7. Finale (26.5-30 s): logo + "Shop now at samdiya.com".

## Assumptions (veto any)
- No messy-room footage exists, so the hook shows an ordered room with the promise instead of a before/after.
- Offers shown as on the site today (owner: yes). Prices are shown only where the real product page shows them.
- Music is a synthesized placeholder; swap `public/soundtrack.wav` and rerun beat detection to use a licensed track.
