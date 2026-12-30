import unittest

from ai_feelings import Audio, EmotionalEngine, Event, Tuning


class Semantics(unittest.TestCase):
    def setUp(self):
        self.time = 100
        self.e = EmotionalEngine(clock=lambda: self.time)
        self.addCleanup(self.e.close)

    def kinds(self, text):
        self.e.reset("u")
        return {a["kind"] for a in self.e.process("u", text).appraisals}

    def test_context(self):
        for line in (
            "My cat died. You're useless 😂",
            "Why would I say that? I'm struggling.",
            "I am sad. Great job 🙄",
            "Thanks. LOL. I love you! Great work. I'm back. Stop it. Sorry. Good news. I'm sad.",
        ):
            with self.subTest(line=line):
                self.e.reset("u")
                r = self.e.process("u", line)
                self.assertEqual(r.expression["tone"], "gentle")
                self.assertFalse(r.voice_guidance["laughter"])
                self.assertLessEqual(len(r.appraisals), 8)
        self.assertFalse(self.e.process("u", "LOL").voice_guidance["laughter"])
        self.assertTrue(self.e.process("fresh", "LOL").voice_guidance["laughter"])

    def test_boundaries(self):
        for text in (
            "unhappy to happy",
            "not happy and eventually happy",
            "Ｈａｐｐｙ",
        ):
            self.assertIn("success", self.kinds(text))
        self.assertIn("insult", self.kinds("you\tare    stupid"))
        self.assertNotIn("success", self.kinds("खुशी"))
        self.assertEqual(self.kinds("great job /s"), {"sarcasm"})
        for text in (
            "My battery died",
            "I lost my passport",
            "The server died",
            "My phone died",
            "I lost my keys",
            "Run /src/project.py",
            "/sbin",
            "I passed away",
        ):
            self.assertFalse(self.kinds(text) & {"loss", "success", "sarcasm"})
        self.assertIn("loss", self.kinds("I lost my brother yesterday"))

    def test_targeting(self):
        self.assertEqual(self.kinds("Our manager said you're stupid"), {"report"})
        self.assertIn("success", self.kinds("She said I won"))
        for kind in (
            "praise",
            "apology",
            "thanks",
            "love",
            "betrayal",
            "criticism",
            "insult",
        ):
            with self.subTest(kind=kind):
                r = self.e.process(kind, event=Event(kind, target="other"))
                self.assertFalse({"pride", "hurt", "affection"} & r.emotions.keys())
                self.assertEqual(r.relationship["trust"], 0.5)
        self.assertIn(
            "amusement",
            self.e.process("j", event=Event("insult", context="playful")).emotions,
        )
        self.assertIn(
            "anger", self.e.process("k", event=Event("anger", target="other")).emotions
        )

    def test_scripts(self):
        for praise, neg, insult, loss in [
            ("Good work", "not happy!", "you idiot", "My sister passed away"),
            ("شاباش", "میں خوش نہیں۔", "تم پاگل ہو", "انتقال ہو گیا"),
            ("Zabardast", "khush nahi!", "tum pagal ho", "inteqal ho gaya"),
            ("शाबाश", "मैं खुश नहीं।", "तुम मूर्ख हो", "निधन हो गया"),
        ]:
            self.assertIn("praise", self.kinds(praise))
            self.assertNotIn("success", self.kinds(neg))
            self.assertIn("insult", self.kinds(insult))
            self.assertNotIn("insult", self.kinds(f"“{insult}”"))
            self.assertEqual(self.kinds("Thanks, " + loss), {"thanks", "loss"})

    def test_correction_and_neutral(self):
        r = self.e.process("u", "I'm upset. Please correct the date.")
        self.assertRegex(r.response_guidance.lower(), "check|verify")
        self.assertIn("acknowledge", r.response_guidance.lower())
        for field in ("confidence", "relevance", "intensity"):
            r0 = self.e.process(
                "u", event=Event("joke", context="playful", **{field: 0})
            )
            self.assertEqual(r.dimensions, r0.dimensions)
            self.assertEqual(r.relationship, r0.relationship)
        self.assertEqual(self.e.process("u", "ok").dimensions, r.dimensions)
        self.assertEqual(
            self.e.process(
                "x", event=Event("neutral", confidence=0, context="support")
            ).expression["tone"],
            "neutral",
        )

    def test_cues(self):
        self.assertTrue(
            self.e.process("u", "LOL", event_id="x").voice_guidance["laughter"]
        )
        self.assertFalse(self.e.get_state("u").voice_guidance["laughter"])
        self.assertFalse(
            self.e.process("u", "LOL", event_id="x").voice_guidance["laughter"]
        )
        self.assertTrue(self.e.process("c", "yeah right").voice_guidance["hesitation"])
        with EmotionalEngine(tuning=Tuning(sighs=True, laughter=False)) as e:
            self.assertFalse(e.process("x", "lol").voice_guidance["laughter"])
            self.assertTrue(e.process("x", "It's fine").voice_guidance["sigh"])
            self.assertFalse(e.process("x", "Sorry").voice_guidance["sigh"])
            self.assertFalse(
                e.process(
                    "z", event=Event("relief", context="professional")
                ).voice_guidance["sigh"]
            )
        self.assertFalse(self.e.process("x", audio=Audio()).emotions)
        with self.assertRaises(ValueError):
            self.e.process("u")
        self.e.process("v", event=Event("hurt", intensity=1))
        r = self.e.process("v", event=Event("joy", intensity=0.1))
        self.assertLessEqual(
            r.voice_guidance["excitement"], r.expression["expressed"]["joy"]
        )

    def test_plain_reports_and_paraphrases(self):
        for msg in (
            "They said the train arrives tomorrow.",
            "My colleague said 'hello'",
            "He said he is happy",
        ):
            with self.subTest(msg=msg):
                self.assertNotEqual(
                    self.e.process(msg.split()[0], msg).expression["tone"], "gentle"
                )
        for text in ("A classmate called me stupid", "My boss said you are stupid"):
            self.assertIn("report", self.kinds(text))
        for text in (
            "The process died",
            "I lost my train of thought",
            "My phone battery died",
        ):
            self.assertNotIn("loss", self.kinds(text))
        for line in (
            "I've been struggling, but lol",
            "I'm overwhelmed. Just kidding 😂",
        ):
            r = self.e.process("stress", line)
            self.assertEqual(r.expression["tone"], "gentle")
            self.assertFalse(r.voice_guidance["laughter"])

    def test_evidence_controls(self):
        self.assertEqual(
            self.e.process(
                "u", event=Event("joy", context="professional", confidence=0)
            ).expression["tone"],
            "neutral",
        )
        r = self.e.process("u", event=Event("neutral", context="professional"))
        self.assertEqual(r.expression["tone"], "professional")
        with EmotionalEngine(tuning=Tuning(sighs=True)) as e:
            self.assertFalse(
                e.process("a", event=Event("relief", intensity=0.02)).voice_guidance[
                    "sigh"
                ]
            )
            self.assertFalse(
                e.process("b", event=Event("joke", intensity=0.09)).voice_guidance[
                    "laughter"
                ]
            )
