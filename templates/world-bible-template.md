# World Bible Template

Fill in once per project, then copy **verbatim** into every generation prompt. Canon wording admits no synonyms — models drift on paraphrase. 简体中文：[zh/world-bible-template.md](zh/world-bible-template.md)

Example values come from a fictional demo project (*Star Courier* — courier on an outpost base); replace with your own.

## A0 · Palette & render style (exact values, not adjectives)

- Render: `3D stylized CG / 2D hand-drawn / photoreal`
- Sky zenith: `#1B3A6B indigo` → Horizon: `#FF8C42 signal orange`
- Key light: `cold white floodlight, 6500K`
- Forbidden: `warm daylight yellows, saturated red`

## A1 · Landmarks

A landmark identifiable in every shot: `twin comm towers with red beacon lights` — never omitted for composition.

## A2 · Structures / vegetation (form-uniqueness)

One structure type: `rusted solar-panel arrays`; ground: `iron-gravel sand with abandoned pipes`.

## A3 · Light

`Cold top light + ground strip reflections; dust motes visible only in backlight`.

## A4 · Atmosphere rules

Allowed: `thin ground-level dust haze for depth layering`. Forbidden: `thick fog filling the midground`.

## A5 · Three-layer depth (QC hard gate; close-up/macro exempt: two layers, no far landmark — v1.3.0)

Far = `comm towers / ring belt`; mid = `subject + terrain`; near = `gravel / pipe details`. Missing any layer = fail (close-up/macro exempt: two layers, no far landmark — v1.3.0).

## Subject canon table

| Subject | Canon wording (verbatim into prompts) | Uniqueness bans | Banned words (drift evidence) |
|---|---|---|---|
| *rusty sentry mech* | *"rust-orange plated mech body + cyan single-eye scan band; cyan appears only in the eye band"* | no all-body glow, no humanoid face, tracks never vanish | "robot" (renders as a clean humanoid) |
| *courier Ace* | *"silver-grey courier uniform, blue ring badge on chest, black gloves; same uniform throughout"* | no costume change, no age drift | "astronaut" (renders white spacesuit) |

**No synonyms.** If a subject has a unique signature color ("cyan only in the eye band"), also write "X appears only in Y" + "never all-body X" — otherwise the model spreads the accent color across the whole body.

**Head-count & co-presence**: exact count per shot; mirrors/water: "exactly 1 person + their reflection, no second pair of hands".

## B2 · Costume & prop canon (must match the prop timeline table)

- `silver-grey courier uniform / matte-silver alloy crate (blue ring indicator light) / black gloves` — replace with your own; one canon entry per recurring costume/prop, no synonyms.

## C · Hard rules (numbered; QC checks each)

1. Palette lock across the film; 2. atmosphere rules as written; 3. form-uniqueness; 4. three-layer depth = QC hard gate (close-up/macro exempt: two layers, no far landmark — v1.3.0); 5. approved in-frame deviations persist, never re-rolled; 6. cross-scene carried items named explicitly; 7. BGM decided by the user, never the agent.

## D · Exempt on-screen text

Register every string allowed on screen (e.g. countdown digits). Unregistered = no on-screen text. Model-generated (Chinese) text is always garbled — titles go through post-rendered PNG + overlay.

## E · Prop timeline

Reference [prop-timeline-template.md](prop-timeline-template.md) — its canon column must match this file's B2 section.
