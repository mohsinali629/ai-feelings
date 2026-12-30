# Reproducing the descriptive counts

On 2026-12-30 UTC, during the local repair, we retrieved the following public files by immutable revision. Each matched the previously inspected file byte for byte. To reproduce the counts, place the three files in a disposable directory. Use the original names and respect each dataset's terms. No conversation or audio is needed from a user. Do not check the datasets into this project.

- [test.tsv](https://raw.githubusercontent.com/google-research/google-research/b58316bfe718ba898b4a6f332624186b17140061/goemotions/data/test.tsv)
- [emotions.txt](https://raw.githubusercontent.com/google-research/google-research/b58316bfe718ba898b4a6f332624186b17140061/goemotions/data/emotions.txt)
- [summaryTable.csv](https://raw.githubusercontent.com/CheyneyComputerScience/CREMA-D/1658cd342dff90010aa843eaeebd53610a08b1dc/processedResults/summaryTable.csv)

Run `python docs/research/count_datasets.py DIRECTORY` offline. The script uses the published label order, counts exact label tuples and treats tied voice or audiovisual votes as nonmatches. Output reproduced the two original tables on this checkout. See [voice analysis](VOICE_EMOTIONS.md) and [label analysis](HUMAN_EMOTIONS.md) for interpretation. This exercise measures neither recognition by this engine nor human realism.

## Source snapshots

These GitHub repository heads were resolved during the repair on the same UTC date. They are stable navigation points for the [evidence ledger](SCIENTIFIC_REFERENCES.md) and [platform research](INTEGRATION_FEASIBILITY.md). We compared OpenAI's realtime output type, the Google Gen AI types file, the Claude Agent SDK README and the Grok web voice example README against the original retrieved copies. These four also matched. The remaining pointers establish repository revisions only. They do not establish which exact revision was inspected during earlier research or upgrade secondary references to direct paper reviews.

- [CheyneyComputerScience/CREMA-D at 1658cd342](https://github.com/CheyneyComputerScience/CREMA-D/tree/1658cd342dff90010aa843eaeebd53610a08b1dc)
- [ErikEkstedt/VoiceActivityProjection at f39a78b23](https://github.com/ErikEkstedt/VoiceActivityProjection/tree/f39a78b23a6dccdbedd106e00b48c410b8739f5d)
- [GAIPS/FAtiMA-Toolkit at 56b7cbd99](https://github.com/GAIPS/FAtiMA-Toolkit/tree/56b7cbd992f953cfe21a7b12cb1a0e6cdf6ccf9f)
- [TadasBaltrusaitis/OpenFace at 3d4b5cf8d](https://github.com/TadasBaltrusaitis/OpenFace/tree/3d4b5cf8d96138be42bed229447f36cbb09a5a29)
- [anthropics/claude-agent-sdk-python at 6194733ee](https://github.com/anthropics/claude-agent-sdk-python/tree/6194733ee06e0a032d1c34afaafe0363d23aeb1e)
- [anthropics/skills at 719bc4d77](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070)
- [audeering/opensmile-python at 844da7d6e](https://github.com/audeering/opensmile-python/tree/844da7d6e3be7ad235e0b567ac272204d83d8d4e)
- [audeering/w2v2-how-to at 13fc513a4](https://github.com/audeering/w2v2-how-to/tree/13fc513a484303732f080d4c611ea8d390aa80ab)
- [cjhutto/vaderSentiment at 44fc044cd](https://github.com/cjhutto/vaderSentiment/tree/44fc044cd877310ee8278a0eadf34bcd50d41d06)
- [cran/psych at f0e9e6f5b](https://github.com/cran/psych/tree/f0e9e6f5beeaf5206c2b846f45a94edabb294d76)
- [cran/psychTools at 7dc591f8a](https://github.com/cran/psychTools/tree/7dc591f8ac11c0ef1764cf853f3065aa60653d09)
- [declare-lab/conv-emotion at 6128ca20e](https://github.com/declare-lab/conv-emotion/tree/6128ca20e9c736605cce7e99d5d95db0356c35f5)
- [ekmaloney/inteRact at 1c71d59bd](https://github.com/ekmaloney/inteRact/tree/1c71d59bdf10f15b841ce3f1ae487396368975f4)
- [elevenlabs/elevenlabs-python at dd5a38bf1](https://github.com/elevenlabs/elevenlabs-python/tree/dd5a38bf11cc691322a474df245dfa5c1625cd8c)
- [expfactory-experiments/erq-survey at cecd1a51c](https://github.com/expfactory-experiments/erq-survey/tree/cecd1a51cbf08a2e964f6028d5e4e0f2dbe29469)
- [facebookresearch/EmpatheticDialogues at 9649114c7](https://github.com/facebookresearch/EmpatheticDialogues/tree/9649114c71e1af32189a3973b3598dc311297560)
- [google-gemini/cookbook at f4671addd](https://github.com/google-gemini/cookbook/tree/f4671addda4dcb866bee3f645ae600961adcce93)
- [google-gemini/gemini-cli at 1d1e2a8ec](https://github.com/google-gemini/gemini-cli/tree/1d1e2a8ec4a3f062042beefc1992f8150b894a7b)
- [google-research/google-research at b58316bfe](https://github.com/google-research/google-research/tree/b58316bfe718ba898b4a6f332624186b17140061)
- [googleapis/google-cloud-python at 47bc41f47](https://github.com/googleapis/google-cloud-python/tree/47bc41f47cb9e39e4ba84c0d8da61d49b9255db1)
- [googleapis/python-genai at bbd1aae3a](https://github.com/googleapis/python-genai/tree/bbd1aae3a03a89c1aa1e3aaf3db0f2d30a68cf1e)
- [honglizhan/CovidET-Appraisals-Public at 39ed52d90](https://github.com/honglizhan/CovidET-Appraisals-Public/tree/39ed52d90b692c090cf71409f60308bbfb59d677)
- [joonspk-research/generative_agents at fe05a71d3](https://github.com/joonspk-research/generative_agents/tree/fe05a71d3e4ed7d10bf68aa4eda6dd995ec070f4)
- [jrgillick/laughter-detection at 5d5e03279](https://github.com/jrgillick/laughter-detection/tree/5d5e0327916959d832d95ffbef5f484efc93d799)
- [livekit/agents at a64ad37dc](https://github.com/livekit/agents/tree/a64ad37dc59f45166080b859bfa34fb5a1537179)
- [modelcontextprotocol/python-sdk at 528341bdd](https://github.com/modelcontextprotocol/python-sdk/tree/528341bdd3b0a60b68823050865b18243e6c49ac)
- [ollama/ollama at 21bd9615e](https://github.com/ollama/ollama/tree/21bd9615e6079ce4325217650ee3537eeef00e16)
- [openai/codex at cfbdbdcc4](https://github.com/openai/codex/tree/cfbdbdcc4a6308425c91e70d30fca332f1bdd530)
- [openai/openai-agents-python at 74fadfddf](https://github.com/openai/openai-agents-python/tree/74fadfddfb430889a771badbd4539f309c97f907)
- [openai/openai-apps-sdk-examples at 18cc38e78](https://github.com/openai/openai-apps-sdk-examples/tree/18cc38e78a968712c357bacdc3c79fead5bfc6b4)
- [openai/openai-node at 1c9cb4bf0](https://github.com/openai/openai-node/tree/1c9cb4bf040bec723ce128bf5817dc26bd4647dd)
- [openai/openai-python at c1ee46e95](https://github.com/openai/openai-python/tree/c1ee46e954813e38003f6c892360dd2b61a9c257)
- [openstax/osbooks-psychology at b4d907330](https://github.com/openstax/osbooks-psychology/tree/b4d9073301bf932b9f834a15ed0efbb41451f304)
- [pipecat-ai/pipecat at efd3772d3](https://github.com/pipecat-ai/pipecat/tree/efd3772d365f3e1d06d6aafbbe68ed603c2232a9)
- [pypa/pip at a7ab6dae1](https://github.com/pypa/pip/tree/a7ab6dae11d126342e0ec2e4e51837636d70d719)
- [speechbrain/speechbrain at c672b6607](https://github.com/speechbrain/speechbrain/tree/c672b6607d195b1fd2bf6e66c4b1eb281798bc02)
- [taktsun/dissimilarity-for-ESM-data at e4a577bed](https://github.com/taktsun/dissimilarity-for-ESM-data/tree/e4a577bed8af531168c3eedeb40dba4377d60d93)
- [wcwill/InterpersonalRegulationQuestionnaire at c211dbb13](https://github.com/wcwill/InterpersonalRegulationQuestionnaire/tree/c211dbb13bdb61a62e45c2d770863e65e3bcbefd)
- [xai-org/xai-cookbook at 251399fe6](https://github.com/xai-org/xai-cookbook/tree/251399fe661f59231f5044794c3b6cc4ecaffd89)
- [xai-org/xai-sdk-python at 884ba42c7](https://github.com/xai-org/xai-sdk-python/tree/884ba42c74408c37eddcc8092e0299dbd8dd38ac)
