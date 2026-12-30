# Model contract

Appraisal converts text or host signals into bounded events with explicit targets. Prioritize a structured interpretation over weak lexical cues. Named experiences have independent intensity, valence, activation, control and decay. Attitudes and cognitive states are distinguished by registry category. The assistant's configurable sensitivity replaces any attempt to score a human.

An input adds a fraction of remaining headroom. Time exponentially discounts prior activation. Repair and topic changes attenuate residuals. Blend weighted coordinates into a slower mood. Regulate displayed intensity separately, with tighter limits for negative signals and formal contexts. These are software heuristics. Presets and individual traits are configurable. Custom registry entries accept half_life in seconds. Built-in half-lives, headroom weights, mood blending, relationship decay and thresholds are fixed in source. See [research conclusion](research/RESEARCH_CONCLUSION.md).

## Numerical specification for version 1

The implementation in [behavior.py](../src/ai_feelings/behavior.py) is authoritative. For each active trace of intensity x and half-life h seconds, apply x × 2^(−elapsed × (0.5 + resilience) / h). Drop values below .005. The same operation with a 600-second base half-life projects the mood dimensions. Relationship values approach their defaults with an 86400-second half-life.

Initial event strength is intensity × relevance × confidence × (0.85 + 0.2 × novelty + 0.1 × (1 − expectation)). Context, prior events and traits scale the result before clipping. A new contribution adds (1 − x) × strength × reaction weight. Repair first reduces negative residuals in proportion to strength. Order matters when a host supplies multiple events.

For each dimension, sum trace intensities times their registry coordinates and divide by the larger of one and total intensity. Blend 35% of this target with 65% of the projected dimension. Signed valence above .08 is uplifted and below −.08 is subdued. Other values are steady. The most intense trace can differ from the tone relevant to a new event.

The guidance layer caps negative expression at .22 and professional expression at .32. Loudness does not enter the anger calculation. These bounds and thresholds are transparent defaults chosen for stable simulation. No psychological scale is being administered.

## Local repair policies

- Zero effective strength (including zero intensity, confidence or relevance) produces no learning. Neutral turns and zero-only batches still consume a history slot and project elapsed time. They skip the dimensional blend. A context label influences expression only above .05 significance. A deliberately supplied neutral event with sufficient weight can request professional or support context. Host policy always takes precedence.
- Corrections in distress prompt acknowledgment and verification. Loss and distress survive the eight-event budget ahead of casual cues. Signals from earlier turns can temper humor. Display intensity for the primary trace and vocal excitement have separate roles. Energy uses the largest compatible displayed positive intensity for the chosen tone.
- Only a fresh result can suggest a one-shot effect. Humor requires a playful joke and displayed amusement ≥ .1. Reassurance or direct relief can request an opt-in sigh at displayed relief ≥ .1 outside quiet, joking or apology contexts. Confusion or sarcasm with displayed confusion ≥ .03 can request hesitation outside gentle or professional delivery. A composed response to irony can hesitate briefly without laughter. Discard undelivered effects on cancellation and never synthesize effects from a state read.
- [Generated reachability](REACHABILITY.md) separates the 28 named experiences with reaction weights from 16 additional explicit options. These policies are design choices, with no listener calibration.
