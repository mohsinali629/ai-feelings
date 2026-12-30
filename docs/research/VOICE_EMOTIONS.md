# Voice, uncertainty and timing

## A direct comparison

We examined [CREMA-D's summaryTable.csv](https://github.com/CheyneyComputerScience/CREMA-D/blob/master/processedResults/summaryTable.csv) and documentation (Cao et al., doi:10.1109/TAFFC.2014.2336244). For each row compare the first character of the third underscore-delimited filename field with the entire vote field. Count tied labels as nonmatches.

| Intended portrayal | Clips | VoiceVote matches | MultiModalVote matches |
|---|---:|---:|---:|
| Anger |1271|770|950|
| Sadness |1271|209|410|
| Happiness |1271|330|1205|
| Fear |1271|407|824|
| Disgust |1271|343|945|
| Neutral |1087|1040|1040|
| Total |7442|3099|5374|

These descriptive counts concern recognition of acted delivery across twelve sentences. They measure neither an actor's feelings nor this software's accuracy. Results vary markedly by label and channel. Extra modalities can help yet leave uncertainty. Collecting a camera feed is unjustified here.

## From cues to decisions

Scherer (2003), doi:10.1016/S0167-6393(02)00084-5, reviews vocal communication. Fundamental frequency, range, energy, rate, emphasis and pauses can carry overlapping signals. Excitement and anger can both sound fast and loud. Quiet speech may reflect the microphone. Writing substitutes typography, punctuation and emoji, which also lack reliable baselines. [Wagner et al.](https://github.com/audeering/w2v2-how-to) illustrate learned arousal, dominance and valence. A classifier estimate depends on training context.

[Voice Activity Projection](https://github.com/ErikEkstedt/VoiceActivityProjection) models turn events using temporal information. [Laughter detection](https://github.com/jrgillick/laughter-detection) concerns acoustic segments. Neither resolves intent. Overlap may signal support, latency or a request to stop. Silence may be hesitation or an unfinished turn. Laughter can mask discomfort and sighs can sound impatient.

Engineering recommendations

- Let the host decide end of turn. Ignore interim transcripts, cancel output on interruption, and deduplicate final events. Do not amplify loudness into hostility.
- Carry mood between turns. For good news lift pitch and tempo slightly. For loss slow down and leave space. For anger stay level. Offer laughter only with playful context. Default to no sigh, particularly during conflict.
- Expose relative units and explicit timing. Make changes tunable, avoid mid-word updates and preserve the speaker identity. Drop unsupported controls. Test latency separately from audio quality and ask listeners about appropriateness across languages.
