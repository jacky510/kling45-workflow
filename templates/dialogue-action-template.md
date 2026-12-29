# Dialogue-Action Order Template

Fill this in **before writing prompts**. It catches physical contradictions (speaking with an object in the mouth) and voice-overlap problems. Example rows from a fictional demo project (*Star Courier*); replace with your own.

| Time (s) | Speaker | Line | Action before/during/after | Holding / in-mouth state |
|---|---|---|---|---|
| — | — | — | — | — |
| *17.2–18.9* | *courier* | *"No time — the crate launches in three minutes!"* | *lifts crate (held) → speaks → straps it on shoulder only after speaking (19.0)* | *hands: crate → shoulder: crate from 19.0* |

Rules:
1. Speech requires a free mouth — "speak first, then hold"; a held/bitten prop blocks long lines;
2. Narration finishes before any character speaks (put this rhythm rule in the generation prompt too);
3. Every line maps to exactly one time window; overlapping lines need a documented reason;
4. On-screen text spoken aloud (countdowns) is registered in the world bible's exempt-text table.

## Field-tested lessons (real production)

- **Speaking while holding**: line and "into mouth" landed at the same moment → lip/physics contradiction. Fix: split into "hold → speak → then hold-in-mouth" rows; prompt says "speaks before strapping".
- **Stopping in the middle of the road**: the action column didn't say "stops at the roadside" → subject stopped mid-road. Fix: name the exact position in the action column.
