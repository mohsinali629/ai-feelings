# Evidence ledger

Network policy blocked PubMed, Crossref, publisher and several documentation domains. We reviewed the following accessible sources via GitHub, including textbook modules, research materials, data, model cards and author summaries. This is a targeted technical review. It cannot establish human validity or replace a systematic review of the original articles. No research code, scales, weights or corpora are bundled.

## Sources inspected and what they support

1. [OpenStax Psychology 2e](https://github.com/openstax/osbooks-psychology/tree/main/modules), Rice University. m82229 covers appraisal, arousal, regulation and display rules. m82239–40 cover trait stability and cultural variation.
2. [Northwestern MSQ documentation](https://github.com/cran/psychTools/blob/master/man/msq.Rd). Energy and tension give an alternative rotation to positive and negative affect.
3. [Northwestern affect experiments](https://github.com/cran/psychTools/blob/master/man/affect.Rd). Pre/post film conditions illustrate state measurement alongside traits.
4. [SAPA demonstration inventory](https://github.com/cran/psych/blob/master/man/bfi.Rd). Five factors measured with multiple self-report items. Single messages cannot substitute for this.
5. [Williams et al. 2018, IRQ](https://github.com/wcwill/InterpersonalRegulationQuestionnaire). Separate positive and negative interpersonal regulation studies.
6. [Experiment Factory ERQ](https://github.com/expfactory-experiments/erq-survey/blob/master/config.json). Instrument provenance, not a license to score users.
7. [ESM methods](https://github.com/taktsun/dissimilarity-for-ESM-data). Distinguish successive changes within people from pooled variation.
8. [Zhan, Ong & Li 2023](https://github.com/honglizhan/CovidET-Appraisals-Public). Subjective appraisals and rationales for 241 posts, only a subset double annotated.
9. [Demszky et al. 2020](https://github.com/google-research/google-research/tree/master/goemotions). Multi-label annotations and model card. English Reddit selection and annotator bias.
10. [Cao et al. 2014](https://github.com/CheyneyComputerScience/CREMA-D), doi:10.1109/TAFFC.2014.2336244. Acted clips with separate modality votes.
11. [Wagner et al.](https://github.com/audeering/w2v2-how-to). Learned dimensional speech estimates, domain and license constraints.
12. [Ekstedt and colleagues](https://github.com/ErikEkstedt/VoiceActivityProjection). Predicting turn events uses activity history.
13. [Gillick et al.](https://github.com/jrgillick/laughter-detection). Laughter segmentation and background noise.
14. [inteRact](https://github.com/ekmaloney/inteRact). Sociological meaning and deflection.
15. [Rashkin et al.](https://github.com/facebookresearch/EmpatheticDialogues). Situation-grounded conversations and retrieval metrics.
16. [Conversation emotion research](https://github.com/declare-lab/conv-emotion). Multiple speaker-aware approaches.
17. [Hutto & Gilbert](https://github.com/cjhutto/vaderSentiment). Lexical modifiers, spelling and punctuation.
18. [Park et al.](https://github.com/joonspk-research/generative_agents). Simulation continuity and replay.
19. [GAIPS FAtiMA](https://github.com/GAIPS/FAtiMA-Toolkit). Modular appraisal and social robot applications.

## Background references

The model comparison also uses prior knowledge of the publications cited by DOI or title in the topic notes. Full texts of those publications were not independently retrieved here. Translate these findings into falsifiable software invariants such as isolation and bounded changes. Never label a coefficient as a measured human constant.

See [reproduction instructions and stable source snapshots](REPRODUCTION.md) for dataset counts, retrieval scope and provenance.
