# Comparing computational approaches

Affective computing spans sensing, inference, modeling and expression. These tasks have different targets. A speaker's appraisal of an event, an observer's label, a character's response and a listener's judgment of that response can all differ.

| Approach | Evidence and benefit | Limitation and design consequence |
|---|---|---|
| Lexicon and composition | [VADER](https://github.com/cjhutto/vaderSentiment) accounts for emphasis and negation at low cost | Polarity alone cannot attribute blame. Check quotes and targets before matching. |
| Supervised emotion classification | [GoEmotions](https://github.com/google-research/google-research/tree/master/goemotions) allows many labels | Label selection and annotator bias limit transfer. Make classifiers optional and require a confidence field. |
| Computational appraisal | [CovidET](https://github.com/honglizhan/CovidET-Appraisals-Public) distinguishes perceived control and other judgments with rationales | Even language models face uncertainty. Pass structured appraisals when available and discard free-text explanations. |
| Conversational modeling | [DialogueRNN and DialogueGCN](https://github.com/declare-lab/conv-emotion) incorporate conversation context | Training and history costs. Keep bounded speaker-specific summaries. |
| Dialog generation | [EmpatheticDialogues](https://github.com/facebookresearch/EmpatheticDialogues) grounds conversations in situations | Retrieval and overlap metrics cannot demonstrate care. Evaluate helpfulness separately with humans. |
| Virtual humans and robots | [FAtiMA](https://github.com/GAIPS/FAtiMA-Toolkit) decomposes character behavior across applications | Acting on emotion can conflict with user authority. Restrict engine output to advisory style. |
| Long-lived simulated characters | [Generative Agents](https://github.com/joonspk-research/generative_agents) supports replay and continued simulations | Rich autobiographical memory carries privacy and compute costs. Keep summaries opt-in and support erasure. |

In an AI companion, consistency may make fictional feelings seem real. A stable style should never ask the user to care for the system. Preserve disclosure, avoid exclusivity, and evaluate for pressure after conflict and absence. No benchmark above validates safety or human equivalence.
