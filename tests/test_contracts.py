import json
import os
import unittest
from pathlib import Path
from unittest.mock import patch

from ai_feelings import EmotionalEngine, Event, Registry
from ai_feelings.adapters import local_engine
from ai_feelings.appraisal import REACTIONS
from ai_feelings.personality import PRESETS, TRAITS

ROOT = Path(__file__).resolve().parents[1]


class Contracts(unittest.TestCase):
    def test_prompts_and_demo(self):
        prompts = ROOT / "prompts"
        base = (prompts / "universal.md").read_text(encoding="utf8").strip()
        for file in prompts.glob("*.md"):
            self.assertTrue(file.read_text(encoding="utf8").startswith(base))
        with (
            patch.dict(os.environ, {"AI_FEELINGS_DB": "nonexistent/path/to/db"}),
            local_engine(demo=True) as e,
        ):
            self.assertEqual(
                e.store.db.execute("PRAGMA database_list").fetchone()[2], ""
            )

    def test_reactions(self):
        self.assertEqual(
            (len(Registry()), len(REACTIONS), len(PRESETS), len(TRAITS)),
            (44, 24, 14, 16),
        )
        weights = set()
        with EmotionalEngine(clock=lambda: 100) as e:
            for k, v in REACTIONS.items():
                with self.subTest(kind=k):
                    r = e.process(k, event=Event(k))
                    self.assertEqual(set(r.emotions), set(v))
                    weights.update(v)
            self.assertEqual(len(weights), 28)
            for name in Registry():
                self.assertIn(name, e.process(name, event=Event(name)).emotions)
        for path in (Path(__import__("ai_feelings").__file__).parent / "packs").glob(
            "*.json"
        ):
            self.assertEqual(len(json.loads(path.read_text(encoding="utf8"))), 19)

    def test_isolated_traits(self):
        # Inputs and observed outputs are chosen before varying only one parameter.
        probes = {
            "openness": ("question", "curiosity"),
            "conscientiousness": ("neutral", "precision"),
            "extraversion": ("neutral", "verbosity"),
            "agreeableness": ("neutral", "warmth"),
            "sensitivity": ("insult", "hurt"),
            "patience": ("insult", "hurt"),
            "confidence": ("insult", "assertiveness"),
            "humor": ("joke", "amusement"),
            "empathy": ("distress", "concern"),
            "assertiveness": ("criticism", "assertiveness"),
            "expressiveness": ("joy", "intensity"),
            "forgiveness": ("apology", "hurt"),
            "resilience": ("neutral", "hurt"),
            "optimism": ("success", "joy"),
            "formality": ("insult", "tone"),
            "adaptability": ("change", "hurt"),
        }
        self.assertEqual(set(probes), set(TRAITS))
        for trait, (kind, field) in probes.items():
            with self.subTest(trait=trait):
                values = []
                for value in (0, 1):
                    clock = iter((100, 200))
                    with EmotionalEngine({trait: value}, clock=clock.__next__) as e:
                        if trait in ("resilience", "forgiveness", "adaptability"):
                            e.process("u", "you idiot")
                        r = e.process("u", event=Event(kind))
                        values.append((r.emotions | r.expression)[field])
                self.assertNotEqual(*values)
