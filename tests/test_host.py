import importlib.util
import unittest
from pathlib import Path

from ai_feelings import EmotionalEngine


class Host(unittest.TestCase):
    def test_playback(self):
        spec = importlib.util.spec_from_file_location(
            "host_example", Path(__file__).parents[1] / "examples/voice.py"
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with EmotionalEngine() as engine:
            played = []
            cancelled = []
            host = module.Host(
                engine,
                lambda text, style: (text, style),
                lambda reply, voice: played.append((reply, voice)),
                lambda: cancelled.append(True),
            )
            self.assertIsNone(host.receive("1", "half"))
            self.assertFalse(engine.export_user_data("speaker", "room"))
            old = host.receive("1", "I won", final=True)
            host.receive("2", interrupted=True)
            self.assertTrue(cancelled)
            self.assertFalse(old())
            self.assertIsNone(host.receive("1", "I won", final=True))
            stale = host.receive("2", "hello", final=True)
            fresh = host.receive("3", "private draft, thanks", final=True)
            self.assertFalse(stale())
            self.assertTrue(fresh())
            self.assertFalse(fresh())
            self.assertEqual(len(played), 1)
            (message, style), voice = played[0]
            self.assertTrue(message.startswith("private"))
            self.assertNotIn("private", style)
            self.assertIn("warm", style)
            self.assertEqual(voice, {})
            self.assertEqual(
                len(engine.export_user_data("speaker", "room")["history"]), 3
            )
