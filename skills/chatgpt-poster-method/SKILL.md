---
name: chatgpt-poster-method
description: Structured mega-prompt method for AI image posters: role and format first, faithful reference-photo rules, exact-text discipline, then small follow-up fixes.
---

# ChatGPT-style Poster Method (learned from GitHub, 2026-11-05)

Sources: GALHAKPRO988/Ultimate-Ad-Prompts (PROMPT_MASTER + food-restaurant template, 16 sections),
exponentlabshq/gpt-prompt-director (GPT-Image-2 playbook), flaqai/awesome-chatgpt-images-2-5-prompts,
freestylefly/awesome-gpt-image-2, Superprompt for Images 2.0 (gist).

## Why ChatGPT posters look good — the "brain"
It is NOT a 3-line vague prompt. It is a structured, constraint-heavy mega-prompt:
1. ROLE FIRST + FORMAT/MEDIUM FIRST: "You are a world-class advertising art director..." + asset type, goal, aspect ratio up front.
2. REFERENCE PHOTO RULES (most important): product 100% faithful to photo — exact shape/color/texture.
   Never redesign/recolor/invent parts, logos, certifications. MAY cut out, clean, relight, rescale, place in new scene with real contact shadows.
3. EXACT TEXT section: every word to render, quoted, headline <= 6 words, spell character-by-character.
   "Do not add any other words, fake prices, dates or gibberish. If a field is empty, do not invent a replacement."
   -> This is what prevents invented claims (250g, ingredient lists) in earlier attempts.
4. Then separate blocks: style/concept, background, props (0-3 only), lighting, camera (angle + lens + DOF),
   palette, typography (max 2 typefaces, high contrast, calm area behind text), composition (product 40-60% of frame,
   hierarchy headline > offer > CTA > contact, ~6% safe margins, eye path product -> headline -> CTA), mood (3-5 adjectives),
   technical specs (no borders/frames/watermarks/mockups).
5. NEGATIVE INSTRUCTIONS: explicit avoid-list (modified product, garbled text, extra text, clutter, low-contrast text, AI artifacts...).
6. Iterate with SMALL follow-ups, never rewrite whole brief: FIX THE TEXT / PROTECT THE PRODUCT / MORE LEGIBILITY / CLEANER LAYOUT / NEW FORMAT.

## Rules for Mark's posters
- Always attach his original photo as reference; product must stay identical.
- Only render text explicitly listed. No invented weight, price, ingredients, health claims.
- Keep copy short; verify spelling + actual pixel dimensions after generation.

## Mark's house style (chosen 2026-11-05 over minimalist/arch/sticker variants)
Warm friendly hand-lettered Vietnamese bakery ad, based on the two ChatGPT posters Mark made and preferred:
- Tagline script: "Ngon lành từ nguyên liệu tự nhiên!"
- Benefit icons row (circles, green icons): Thơm ngon tự nhiên / Bổ dưỡng giàu năng lượng / Sạch sẽ an toàn / Ít đường tốt cho sức khỏe (variant 2: Không chất bảo quản)
- Slogan script bottom: "Ăn ngon — Dáng khỏe — Sống xanh!" + inset circle of a slice (optional)
