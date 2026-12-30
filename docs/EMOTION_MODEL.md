# Model contract

Appraisal converts text or host signals into bounded events with explicit targets. Prioritize a structured interpretation over weak lexical cues. Named experiences have independent intensity, valence, activation, control and decay. Attitudes and cognitive states are distinguished by registry category. The assistant's configurable sensitivity replaces any attempt to score a human.

An input adds a fraction of remaining headroom. Time exponentially discounts prior activation. Repair and topic changes attenuate residuals. Blend weighted coordinates into a slower mood. Regulate displayed intensity separately, with tighter limits for negative signals and formal contexts. All coefficients and time scales are tunable software heuristics. See [research conclusion](research/RESEARCH_CONCLUSION.md).

## Numerical specification for version 1

The implementation in [behavior.py](../src/ai_feelings/behavior.py) is authoritative. For each active trace of intensity x and half-life h seconds, apply x × 2^(−elapsed × (0.5 + resilience) / h). Drop values below .005. The same operation with a 600-second base half-life projects the mood dimensions. Relationship values approach their defaults with an 86400-second half-life.

Initial event strength is intensity × relevance × confidence × (0.85 + 0.2 × novelty + 0.1 × (1 − expectation)). Context, prior events and traits scale the result before clipping. A new contribution adds (1 − x) × strength × reaction weight. Repair first reduces negative residuals in proportion to strength. Order matters when a host supplies multiple events.

For each dimension, sum trace intensities times their registry coordinates and divide by the larger of one and total intensity. Blend 35% of this target with 65% of the projected dimension. Signed valence above .08 is uplifted and below −.08 is subdued. Other values are steady. The most intense trace can differ from the tone relevant to a new event.

The guidance layer caps negative expression at .22 and professional expression at .32. Loudness does not enter the anger calculation. These bounds and thresholds are transparent defaults chosen for stable simulation. No psychological scale is being administered.
