# Prop Timeline Template

Fill this in **before storyboarding**. Every unlisted prop will drift. Example rows from a fictional demo project (*Star Courier*); replace with your own.

| Prop | Enters (s) | Exits (s) | Carried across scenes? | Canon description |
|---|---|---|---|---|
| — | — | — | — | — |
| *glowing cargo crate* | *18.0* | *32.0* | *yes — base → wasteland, **the same crate*** | *matte silver alloy crate, blue ring indicator on front; interior cold-white when open* |

Machine-checkable fields (for `video_qc.py`): `absent_before=16, present_from=18.5, absent_from=32`.

Rules:
1. Every prop gets an entry and an exit second; "whole film" props get explicit bounds too;
2. State changes (open/damaged/wet) get their own canon row — physical consequences never reset;
3. Anything the generation prompt does not name line-by-line will drift.

## Field-tested lessons (real production)

- **Cross-scene carried props**: without "the same one" in the prompt, the prop changed appearance in the second scene; with it, frames matched one by one.
- **Entry seconds must match in three places** (found by independent acceptance review): the template example row kept an old value while the finished film measured a later entry — QC configs copied the old value, so frames that were **correct in the film** got flagged FAIL (config error, not a film defect). Fix: template row / machine-check fields / QC config must share the same value; after any regeneration, re-measure the entry second before back-filling.
- **Exit seconds likewise**: a historical QC note said "leaves at 27s" but frame-by-frame review showed ≈30s — copying the old note made the tool sample "should-be-gone" frames at 28s and false-FAIL. Both columns are **measured from the finished film**, not from script intent or older QC notes; annotate discrepancies in the description column.
