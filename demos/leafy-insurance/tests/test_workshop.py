"""Exercise the workshop CLI against a disposable local MongoDB server."""

from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import unittest
from uuid import uuid4

from pymongo import MongoClient

DEMO = Path(__file__).resolve().parents[1]
CLI = DEMO / "workshop" / "claims.py"


@unittest.skipUnless(shutil.which("mongod"), "local mongod required")
class WorkshopTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory(prefix="leafy-insurance-test-")
        cls.addClassCleanup(temp.cleanup)
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        server = subprocess.Popen([
            "mongod", "--dbpath", temp.name, "--bind_ip", "127.0.0.1", "--port", str(port),
            "--nounixsocket", "--logpath", str(Path(temp.name) / "mongod.log"),
        ], stdout=subprocess.DEVNULL)
        cls.addClassCleanup(server.wait, timeout=15)
        cls.addClassCleanup(server.terminate)
        uri = f"mongodb://127.0.0.1:{port}/"
        client = MongoClient(uri, tz_aware=True, serverSelectionTimeoutMS=10000)
        cls.addClassCleanup(client.close)
        client.admin.command("ping")
        cls.db = client.workshop_test
        cls.env = dict(os.environ, MONGODB_URI=uri, MONGODB_DB_INSURANCE=cls.db.name)
        subprocess.run([sys.executable, DEMO / "scripts" / "load_atlas.py", "--no-vector"],
                       env=cls.env, check=True, capture_output=True)

    def action(self, *args, expected=0):
        result = subprocess.run([sys.executable, CLI, *args], env=self.env,
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, expected, result.stderr)
        return json.loads(result.stdout)

    def test_shared_database(self):
        def baseline():
            return (list(self.db.claims.find().sort("_id")), list(self.db.policies.find().sort("_id")))

        original = baseline()
        self.assertEqual(self.db.claims.count_documents({"contractor.name": "DryPeak Restoration LLC"}), 7)
        setup = self.action("setup")
        self.assertEqual(self.action("setup"), setup)
        events = self.db.lab_events
        ttl = events.index_information()[setup["ttl_index"]]
        self.assertEqual(ttl["expireAfterSeconds"], 0)
        self.assertEqual(ttl["partialFilterExpression"], {"kind": "leafy_insurance_workshop_claim"})

        a, b = self.action("assign"), self.action("assign")
        self.assertNotEqual(a["claim_number"], b["claim_number"])
        for learner in (a, b):
            self.assertEqual(self.action("assign", "--run-id", learner["run_id"]), learner)
            self.assertFalse(self.action("status", "--run-id", learner["run_id"])["recorded"])

        def insert_a():
            return self.action("insert", "--run-id", a["run_id"])

        with ThreadPoolExecutor(max_workers=2) as pool:
            clicks = [pool.submit(insert_a) for _ in range(2)]
            results = [click.result() for click in clicks]
        self.assertCountEqual([r["status"] for r in results], ["inserted", "already_inserted"])
        self.assertFalse(self.action("status", "--run-id", b["run_id"])["recorded"])
        self.assertIsNone(events.find_one({"claim_number": b["claim_number"]}))
        self.action("insert", "--run-id", b["run_id"])
        self.assertEqual(events.count_documents({}), 2)
        self.assertEqual(baseline(), original)

        def answer(learner):
            doc = events.find_one({"claim_number": learner["claim_number"]})
            self.assertEqual(doc["expires_at"] - doc["date_reported"], timedelta(hours=24))
            self.assertEqual(doc["contractor"]["estimate_amount"], 42600)
            return ["--confirmation-code", doc["confirmation_code"],
                    "--date-reported", doc["date_reported"].isoformat()]

        proof_a, proof_b = answer(a), answer(b)
        self.assertNotIn(proof_a[1], json.dumps(results))
        insert_a()
        self.assertTrue(self.action("verify", "--run-id", a["run_id"], *proof_a)["verified"])
        self.assertFalse(self.action("verify", "--run-id", b["run_id"], *proof_a, expected=1)["verified"])
        self.assertEqual(self.action("cleanup", "--run-id", a["run_id"])["removed"], 1)
        self.assertFalse(self.action("status", "--run-id", a["run_id"])["recorded"])
        self.assertTrue(self.action("verify", "--run-id", b["run_id"], *proof_b)["verified"])
        self.action("cleanup", "--run-id", b["run_id"])
        self.assertEqual(baseline(), original)

    def test_conflicting_number(self):
        learner = self.action("assign")
        other = {"_id": learner["claim_number"], "kind": "leafy_insurance_workshop_claim",
                 "claim_number": learner["claim_number"], "run_id": str(uuid4())}
        self.db.lab_events.insert_one(other)
        self.addCleanup(self.db.lab_events.delete_one, other)
        args = ["--run-id", learner["run_id"]]
        result = self.action("insert", *args, expected=1)
        self.assertEqual(result["status"], "claim_number_unavailable")
        self.assertEqual(self.action("cleanup", *args)["removed"], 0)
        self.assertEqual(self.db.lab_events.find_one(other), other)
