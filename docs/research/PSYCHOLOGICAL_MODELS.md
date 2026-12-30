# What should a simulation borrow?

These are competing interpretations and descriptive tools. The last column records design judgments. See the [evidence ledger](SCIENTIFIC_REFERENCES.md) for access limits.

| Perspective and source | Useful finding or proposal | Objection and engineering choice |
|---|---|---|
| Plutchik, The Nature of Emotions, doi:10.1511/2001.4.344 | Wheel relates intensity, neighbors, opposites and blends | Adjacency does not validate a mixing equation. Use names and continuous strengths, allow opposing traces. |
| Ekman, doi:10.1080/02699939208411068 | Basic emotions predict some recurring expressive patterns | Recognition depends on tasks and display rules. Use understandable labels without universal facial or vocal inference. |
| Russell, doi:10.1037/h0077714 | Circumplex orders affect by pleasure and activation | Similar regions can mean different things. Smooth a dimensional summary alongside labels. |
| Mehrabian & Russell, An Approach to Environmental Psychology (1974), [dimensional speech example](https://github.com/audeering/w2v2-how-to) | PAD adds dominance, distinguishing control from pleasantness | Dominance is context-sensitive. Use perceived control internally, never rank people. |
| Ortony, Clore & Collins, doi:10.1017/CBO9780511571299 | OCC separates consequences of events, evaluations of actions and attraction to objects | Rich goals and norms require context. Ask hosts for event and target. |
| Lazarus, Emotion and Adaptation, [OpenStax m82259](https://github.com/openstax/osbooks-psychology/tree/main/modules/m82259) | Stakes and coping resources can change evaluations | Sequence and necessity of conscious interpretation are contested. Use explicit relevance, expectation and confidence as inputs. |
| Big Five, [SAPA](https://github.com/cran/psych/blob/master/man/bfi.Rd) | Broad trait dimensions describe relatively enduring differences | Self-report factors cannot predict a particular turn. Configure assistant traits only. Sensitivity is a design proxy. |
| Gross, doi:10.1037/0022-3514.74.1.224 | Earlier reappraisal and later suppression target different parts of emotion generation | Changing outward expression need not remove internal activation. Bound expression separately. |
| Bowlby and Ainsworth, [OpenStax m82220](https://github.com/openstax/osbooks-psychology/tree/main/modules/m82220) | History of availability can shape expectations | Developmental relationships differ fundamentally from software use. Limit familiarity to a session and avoid attachment scores. |
| Heise's affect control theory, [inteRact](https://github.com/ekmaloney/inteRact) | Mismatch between culturally expected and transient meanings matters | Norm dictionaries risk stereotypes. Accept explicit expectation violations and avoid identity assumptions. |
| Barrett, doi:10.1093/scan/nsw154 | Constructed emotion emphasizes prediction, learned concepts and situational variability | Hard to operationalize without embodied experience. Keep labels configurable and ambiguous cues weak. |

OpenStax m82229 summarizes evidence favoring common expression patterns. Barrett et al. (doi:10.1177/1529100619832930) question reverse inference from facial movements. Even if a pattern is common given an emotion, its presence does not establish that emotion. The same caution applies to speech. Dimensional solutions also vary. [MSQ](https://github.com/cran/psychTools/blob/master/man/msq.Rd) separates tension and energy. A single arousal number loses that distinction, so expression should consult context before changing tempo.
