# The Master Guide to Prompting Nano Banana (Gemini Flash Image)

A consolidated, source-attributed prompting guide for Google's **Nano Banana** family — **Gemini 2.5 Flash Image** ("Nano Banana") and **Nano Banana Pro** (Gemini 3 Pro Image). It merges the official DeepMind guide with four high-quality independent deep-dives, resolves their contradictions, and keeps every practical technique worth keeping.

**Sources (see `sources.md` for URLs):**
- **[S1] Google DeepMind** — canonical official prompt guide.
- **[S2] Leonardo.ai** — practitioner workflows, editing templates, Flash-vs-Pro split.
- **[S3] DataCamp** — technical tutorial, worked prompt examples, API mechanics.
- **[S4] Prompting.systems** — character/identity consistency deep-dive, token discipline.
- **[S5] DigitalApplied** — composition/lighting/camera reference, negatives, common mistakes.

> **Reliability note:** [S3]/[S5] are older (2.5 Flash era) and include some marketing/benchmark numbers that should be treated as historical, not gospel. Model IDs, prices, and hard limits drift — verify against current Google docs before relying on exact figures. The *prompting principles* below are stable; the *numbers* are not.

---

## 1. Model capabilities & limits

Nano Banana's superpower over classic text-to-image models is **conversational, targeted editing** — change one thing without regenerating the whole image — plus **multi-image composition** and **character consistency**. [S3][S1]

**Two models, two prompting styles** [S2]:

| | Nano Banana (Flash) | Nano Banana Pro |
|---|---|---|
| Best at | Fast edits, inpainting, style transfer | Complex composition, text rendering, infographics |
| Prompting style | Iterative, conversational | Structured, detailed, planned |
| Architecture | Rapid pattern-matching | Reasoning engine that plans the scene |
| Text rendering | Basic, error-prone | High-fidelity, multilingual |
| Data grounding | Static training data | Can use live Google Search (Pro only) |

**Core capabilities** [S1][S3]:
- Conversational editing (change lighting, swap objects, reframe — no restart).
- Multi-image composition (blend reference images into one coherent scene).
- Character/subject consistency across generations.
- Text rendering inside images.
- Real-world reasoning (edits that respect how objects and scenes actually work).
- Aspect-ratio and production-spec control.

**Known limits / caveats** [S5][S3]:
- Struggles with *small* faces and long/complex text spelling.
- Character consistency is strong but **not 100% reliable** — drift accumulates over many edits.
- Reference-image count has diminishing returns (see §7).
- Outputs carry an invisible watermark (SynthID); Gemini-app outputs may carry a visible one.
- No NSFW generation.

---

## 2. Prompt anatomy — the golden rule

**Write descriptive sentences, not keyword lists.** Gemini's language understanding is the whole point; narrative prompts beat comma-salad. [S5][S3]

- ❌ `coffee shop, wooden, warm, cozy, vintage`
- ✅ `A cozy vintage coffee shop with exposed wooden beams and warm Edison-bulb lighting.`

**The canonical template** [S5] (adapt/drop parts as needed):

```
[Shot type] + [Subject] + [Action/State] + [Environment] + [Lighting] + [Mood] + [Technical details]
```

Worked example [S5]:
> "A photorealistic close-up shot of an elderly Japanese ceramicist carefully inspecting a freshly glazed tea bowl in his rustic workshop. The scene is illuminated by soft golden-hour light streaming through a window, creating a warm, contemplative atmosphere. Captured with an 85mm lens emphasizing the fine texture of the clay and his weathered hands."

**The five things to decide** before writing, per the official guide [S1]:
1. **Style** — photo, illustration, watercolor, 3D render, abstract…
2. **Subject** — who/what, appearance, clothing, pose.
3. **Setting** — where and when (café on Mars, sun-drenched meadow at golden hour…).
4. **Action** — what is happening.
5. **Composition** — framing, orientation, shot type, angle.

Short prompts still produce good images; **add detail incrementally** to take control. Don't front-load everything — Flash rewards iteration. [S1][S3]

---

## 3. Composition, camera & lens

Use real photography vocabulary; the model understands it. [S5][S3]

**Shot types:** wide-angle / establishing (full scene), macro (extreme detail), low-angle (looking up = power), bird's-eye / top-down, Dutch angle (tilt = drama/unease), over-the-shoulder (POV), medium shot, close-up.

**Lens effects:** `85mm portrait` (shallow depth of field), `24mm wide` (environmental), `135mm telephoto` (compression), `50mm standard` (natural), `tilt-shift` (miniature), `fisheye` (distortion).

**Depth staging** [S2]: explicitly place foreground / middleground / background elements to build depth (e.g. "a blurred stone statue in the foreground, the model in the middleground, a distant villa in the background").

**Orientation & aspect ratio** [S1]: state the aspect ratio you need (`4:3`, `1:1`, `9:16`, `16:9`) and the format in words ("widescreen backdrop", "vertical social post"). Some product surfaces expose a resolution dropdown instead of taking it from the prompt.

---

## 4. Lighting, color & mood

Lighting sets the emotional tone more than any other single lever. [S3][S5]

**Named lighting recipes:**
- Golden hour → "warm golden-hour light, long shadows, honey-colored glow"
- Studio → "three-point softbox setup, diffused highlights, no harsh shadows"
- Dramatic → "harsh directional light, deep shadows, high contrast"
- Rembrandt → key light high and to one side, small triangle of light on the cheek (classic, moody) [S2]
- Also useful: soft natural light, backlit, volumetric fog, neon.

**Color:** name a palette and let it drive mood ("monochromatic grey and black, broken only by dark-green cypress" [S2]; "pastel palette"; "Mocha Mousse warm neutrals"). For Pro infographics, use **sequential** palettes (light→dark) for magnitude and **qualitative** palettes (distinct hues) for categories. [S2]

---

## 5. Style, medium & material

Explicitly name the aesthetic — the model won't guess your intent. [S2][S3]

- **Medium:** photorealistic, watercolor illustration, 3D render, oil painting, cartoon, line art.
- **Style movements:** minimalist, Scandinavian, industrial, Art Deco, rustic, cyberpunk, Victorian Baroque, retro-futuristic. [S3]
- **Material callouts** sharpen realism: "brushed steel micro-textures", "smooth white polymer and chrome", "200-thread-weave fabric", "hand-polished ebony veneer". [S2][S3]
- Put the **style/medium at the very end** of the prompt when doing a style transfer on an existing subject, so identity locks before the restyle. [S4]

---

## 6. Text rendering

- Enclose exact copy in **double quotes**: `"Happy Birthday"` — signals literal text. [S1][S2]
- **Keep it short.** Under ~25 characters is the sweet spot; brevity ≈ correctness. [S3][S2]
- Describe **typographic style**, not a named font: "bold sans-serif", "neon cursive signage", "elegant traditional serif". [S1][S2]
- For layouts (esp. Pro): define a **3-level hierarchy** (headline / subheader / body) and leave white space. [S2]
- **Multilingual (Pro):** it renders non-Latin scripts well; for professional output, provide the exact translated string in quotes and have a native speaker verify. [S2]

---

## 7. Character / subject consistency

The hardest task in AI imagery. Two complementary anchors: **reference images** + **verbatim text tokens**. [S4][S2]

**Text token discipline** [S4] — reuse the *exact same words* every generation; vague drifts, specific locks:

| Trait | Weak | Strong (locked token) |
|---|---|---|
| Eyes | "green eyes" | "sharp emerald-green eyes, almond shape" |
| Marks | "scar on face" | "jagged 2-inch scar across left cheekbone" |
| Hair | "short brown hair" | "messy auburn textured crop cut" |

Rule: if you said "emerald eyes" in shot 1, never write "green eyes" in shot 2. [S4]

**Reference images** [S4][S2]:
- Build a **multi-angle reference sheet** (front, 45° profile, 90° side; or generate the character then edit "turn around / look left / look right"). Gives the model a 3D understanding of the head.
- **More references ≠ better.** Practitioner testing points to a **~4–6 image sweet spot**; beyond that the model averages conflicting details and fidelity drops. Cap around 6 clean references. *(Treat exact numbers as heuristics, not hard limits — [S4] is Pro-focused and some figures are unverified.)*
- Input hygiene: even frontal lighting, no harsh side-shadows (read as permanent skin marks), remove glasses/bangs/hands from base references, use clean high-res sources.

**Editing-based consistency** [S3]: use "this exact [character]" + specific feature callouts ("maintaining identical facets", "same geometric form", "identical rose-gold glow") to carry a subject into new contexts.

**Multi-character scenes** [S4]: map subjects by position ("Character A on the left, B in the center, C on the right"). Identity degrades as character count climbs — keep it small.

**Session memory** [S4]: within one editing session, define the character fully once; later prompts only need the *action/emotion*. New session → re-describe.

---

## 8. Multi-image composition & editing

**Composition** [S3][S2][S5]:
- Name your inputs "Image 1", "Image 2", "Image 3" and reference them by number.
- Be explicit about **integration** ("mount perfectly", "seamlessly combine"), **lighting consistency** ("match the lighting and perspective of the original"), and **final presentation**.
- Classic pattern: "Place the product from Image 1 into the environment from Image 2, matching the lighting and style from Image 3. Maintain product details and brand colors."
- Control-layer trick: one reference for facial features, another for pose/garment ("put this dress on this model"). [S2]

**Editing templates** [S2] — the reliable shape is *instruction + preservation clause*:

- **Remove:** "Using this image, remove the [element]. Keep everything else exactly the same, preserving the original style, lighting, and composition."
- **Add:** "Using this image, add a [element] to the [location]. Ensure it matches the lighting and perspective of the original image."
- **Replace:** "Using this image, replace the [old] with a [new]. Keep everything else exactly the same…"
- **Style transfer:** "Change this image to [style]. Ensure the composition and the position of all objects remain exactly the same."
- **Translate text:** "Using this image, translate the text on the [object] into [language]. Keep everything else the same, preserving style, lighting, and textures."

**Preservation vocabulary** [S5]: "keep the exact same composition", "maintain identical facial features", "do not change the aspect ratio", "preserve all original colors".

**Iterate, don't overload** [S5][S3]: make **1–3 changes per turn**, not ten. One massive multi-change prompt produces mush; conversational multi-turn refinement wins. If drift accumulates, reset to the original image or consolidate edits.

---

## 9. Nano Banana Pro extras

- **Infographics** [S2]: pick a layout for the reading pattern — S-curve/zigzag for step-by-step, Bento grid for modular overviews. Ask for white space + 3-level text hierarchy.
- **Live Google Search grounding** [S2]: Pro can fact-check before rendering ("Use Google Search to check the current weather in Sydney and add it to a cinematic photo of the Opera House"). Flash cannot.
- **Native 2K/4K** [S2]: request high res for micro-textures and print; call out the textures you care about.

---

## 10. Common mistakes & negatives

- Keyword lists instead of sentences. [S5]
- Cramming too many changes into one edit. [S5]
- Switching descriptive words between shots (breaks consistency). [S4]
- Over-stuffing reference images past the sweet spot. [S4]
- Expecting perfect long text or tiny faces. [S5]
- Forgetting the aspect-ratio lock on edits → add "do not change the input aspect ratio". [S5]
- Relying on old model IDs / prices — verify current docs. [S3][S5]

Nano Banana has **no formal negative-prompt syntax**; steer positively (describe what you *want*) and use preservation clauses. To exclude something, phrase it as a clean state ("a clear sky with no clouds", "an unobstructed view").

---

## 11. Ready-to-use prompt templates

**Generation (text-to-image):**
> [Shot type] of [subject with locked descriptors], [action/pose], in [setting, time of day]. [Lighting recipe]. [Color palette / mood]. [Medium/style]. [Lens / technical detail]. [Aspect ratio].

**Product photography** [S5]:
> "High-resolution studio photograph of a [product] in [finish], on [surface]. Three-point softbox lighting, soft diffused highlights. Camera at [angle] showing [feature]. Ultra-realistic, sharp focus. [Aspect ratio]."

**Character reference sheet** [S4]:
> "[Subject], [age/identity], [locked facial tokens], [locked hair token], [distinct mark], neutral expression, wearing [outfit], 85mm portrait photography, flat studio lighting, photorealistic, character reference sheet: front profile and side profile."

**Edit (preserve + change):**
> "Using this image, [remove/add/replace/restyle] [target]. Keep everything else exactly the same, preserving the original style, lighting, composition, and aspect ratio."

**Composition (multi-image):**
> "Using Image 1 ([role]) and Image 2 ([role]), generate [goal]. Match the lighting and perspective of Image 1. Preserve [what must stay identical]."

---

## 12. Quick checklist before you hit generate

1. Subject + locked descriptors chosen? (reuse exact tokens across shots)
2. Composition: shot type, angle, orientation, aspect ratio?
3. Lighting recipe named?
4. Color palette / mood named?
5. Style / medium / key materials named?
6. Any in-image text in double quotes and short?
7. Editing? → included a preservation clause + aspect-ratio lock?
8. Consistency? → reference sheet (≤~6 clean images) + verbatim tokens?
9. Sentences, not keyword lists?
10. Scope of any single edit kept to 1–3 changes?
