import json
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.request import urlopen
from urllib.error import HTTPError

import model
import server


class Lab(unittest.TestCase):
    def test_subjects_do_not_overlap(self):
        ids = [key for year in range(2022, 2025) for key, _, _ in model.cohort(year)]
        self.assertEqual(len(set(ids)), 3000)

    def test_reproducible_build(self):
        self.assertEqual(model.build(), model.build())

    def test_reject_tie(self):
        metric = dict(brier=0.2, baseline_brier=0.2)
        self.assertFalse(model.approved(dict(validation=metric, test=metric)))

    def test_integrity(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(server, "ROOT", Path(tmp)):
            (Path(tmp) / "model.json").write_bytes(b"{}")
            (Path(tmp) / "report.json").write_bytes((model.ROOT / "report.json").read_bytes())
            with self.assertRaisesRegex(ValueError, "checksum"):
                server.load()

    def test_http(self):
        with server.make_server(port=0) as app:
            worker = threading.Thread(target=app.serve_forever, daemon=True)
            worker.start()
            try:
                def get(path):
                    with urlopen(f"http://127.0.0.1:{app.server_port}/{path}", timeout=3) as r:
                        return r.read()
                self.assertTrue(json.loads(get("health"))["ready"])
                answer = json.loads(get("demo"))
                self.assertTrue(answer["synthetic"])
                self.assertTrue(0 <= answer["score"] <= 1)
                self.assertIn(b"synthetic_scores_total 1", get("metrics"))
                with self.assertRaises(HTTPError) as err:
                    get("patients")
                self.assertEqual(err.exception.code, 404)
            finally:
                app.shutdown()
                worker.join()


if __name__ == "__main__":
    unittest.main()
