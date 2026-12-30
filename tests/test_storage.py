import json
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier

from ai_feelings import EmotionalEngine, Event


class Storage(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "db"
        self.now = 100
        self.e = self.open(retention=10)

    def open(self, **options):
        e = EmotionalEngine(
            memory="sqlite", path=str(self.path), clock=lambda: self.now, **options
        )
        self.addCleanup(e.close)
        return e

    def row(self):
        with self.e.store.lock:
            return self.e.store.db.execute(
                "SELECT touched,body FROM scopes WHERE owner='u'"
            ).fetchone()

    def test_replay_ttl(self):
        self.e.process("u", "haha", event_id="a")
        recorded = self.row()
        self.now = 108
        retry = self.e.process("u", "haha", event_id="a")
        self.assertEqual(self.row(), recorded)
        self.assertFalse(retry.voice_guidance["laughter"])
        self.now = 110
        self.assertFalse(self.e.get_state("u").appraisals)
        self.assertIn("hurt", self.e.process("u", "You idiot", event_id="a").emotions)

    def test_callback_race(self):
        barrier = Barrier(2)
        seen = []

        def classify(message):
            seen.append(message)
            barrier.wait(5)
            return Event("thanks")

        engine = self.open(classifier=classify)
        with ThreadPoolExecutor(2) as pool:
            list(
                pool.map(
                    lambda _: engine.process("u", "hello", event_id="one"), range(2)
                )
            )
        self.assertEqual(len(engine.export_user_data("u")["history"]), 1)
        engine.process("u", "hello", event_id="one")
        with self.assertRaises(ValueError):
            engine.process("u", "hello", session_id="no space")
        self.assertEqual(len(seen), 2)

    def test_shared_file(self):
        other = self.open()
        with ThreadPoolExecutor(6) as pool:
            list(
                pool.map(
                    lambda i: (self.e if i % 2 else other).process(
                        "u", "thanks", event_id=str(i // 2)
                    ),
                    range(40),
                )
            )
        self.assertEqual(
            other.export_user_data("u")["long_term"]["thanks"]["count"], 20
        )
        self.now = 70
        other.set_personality("u", "calm")
        self.assertEqual(self.row()[0], 100)
        self.now = 101
        self.assertTrue(self.e.get_state("u").emotions)
        other.reset("u")
        self.assertFalse(self.e.export_user_data("u"))

    def test_disk_cleanup(self):
        for i in range(4):
            self.e.process("u", "thanks", event_id=str(i))
        e = self.open(history_limit=1, retention=None)
        self.assertEqual(len(e.export_user_data("u")["short_term"]), 1)
        self.assertEqual(
            json.loads(self.row()[1])["traces"]["gratitude"]["memory_refs"], ["3"]
        )
        e.process("u", "thanks", event_id="0")
        self.assertEqual(e.export_user_data("u")["history"][0]["id"], "0")
        self.now = 106
        self.e.process("u", "thanks", event_id="latest")
        self.now = 111
        self.e.set_personality("u", "calm")
        self.assertEqual(
            json.loads(self.row()[1])["traces"]["gratitude"]["memory_refs"], ["latest"]
        )

    def test_storage_error(self):
        self.e.process("u", "thanks")
        self.e.process("u", "hello", session_id="other")
        db = self.e.store.db
        for body in ("{", '{"profile":[]}', "[]", '{"time":12}'):
            with db:
                db.execute("UPDATE scopes SET body=? WHERE session='default'", (body,))
            with self.assertRaisesRegex(ValueError, "schema"):
                self.e.get_state("u")
            self.assertEqual(
                db.execute(
                    "SELECT body FROM scopes WHERE session='default'"
                ).fetchone()[0],
                body,
            )
        self.e.reset("u")
        self.assertTrue(self.e.export_user_data("u", "other"))

    def test_extension(self):
        extra = {"awe": {"valence": 0.2, "arousal": 0.5, "dominance": 0}}
        self.open(emotions=extra).process("u", event=Event("awe"))
        row = self.row()
        with self.assertRaisesRegex(ValueError, "registry"):
            self.e.get_state("u")
        self.assertEqual(self.row(), row)
        self.assertIn("awe", self.open(emotions=extra).get_state("u").emotions)

    def test_rollback(self):
        self.e.process("u", "thanks")
        db = self.e.store.db
        row = self.row()

        def deny_commit(action, arg, *args):
            if action == sqlite3.SQLITE_TRANSACTION and arg == "COMMIT":
                return sqlite3.SQLITE_DENY
            return sqlite3.SQLITE_OK

        db.set_authorizer(deny_commit)
        with self.assertRaises(sqlite3.DatabaseError):
            self.e.process("u", "You idiot")
        db.set_authorizer(None)
        self.assertEqual(self.row(), row)

    def test_prospective_profile(self):
        e = self.open(retention=None)
        e.process("u", "you idiot")
        self.now += 300
        before = e.get_state("u")
        snapshot = e.set_personality("u", "calm")
        snapshot["traits"]["resilience"] = 0
        after = e.get_state("u")
        self.assertEqual(before.emotions, after.emotions)
        self.assertEqual(before.dimensions, after.dimensions)
        self.assertGreater(
            after.traces["hurt"]["decay_rate"], before.traces["hurt"]["decay_rate"]
        )
        self.assertGreater(e.get_personality("u")["traits"]["resilience"], 0)
        self.now += 1500
        self.assertFalse(e.get_state("u").appraisals)

    def test_existing_schema(self):
        db = sqlite3.connect(self.path.with_name("unrelated"))
        with db:
            db.execute("CREATE TABLE notes (body TEXT)")
        db.close()
        with self.assertRaisesRegex(ValueError, "schema"):
            EmotionalEngine(memory="sqlite", path=str(self.path.with_name("unrelated")))
        self.e.forget_memories("empty")
        self.assertFalse(self.e.export_user_data("empty"))

    def test_invalid_shape(self):
        db = self.e.store.db
        self.e.process("u", "hello")
        data = json.loads(self.row()[1])
        data["profile"]["traits"] = list(data["profile"]["traits"])
        with db:
            db.execute("UPDATE scopes SET body=?", (json.dumps(data),))
        with self.assertRaisesRegex(ValueError, "schema"):
            self.e.get_state("u")
