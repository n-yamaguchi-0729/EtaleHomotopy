"""Check both artifact layouts and require the same proof evidence in either."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from check_release import STAGES, digest, generate_manifest, reconcile, write


class ReceiptLayout(unittest.TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.dest = self.root / "receipts"
        self.scope = {"roots": ["Example"]}
        self.plan = {"commit": "original", "groups": {"check-01": digest(self.scope)}}
        write(self.root / "plan.json", self.plan)

    def make(self, directory, name="check-01"):
        directory.mkdir(parents=True, exist_ok=True)
        write(directory / "scope.json", self.scope)
        stages = []
        for label in STAGES:
            record = directory / (label + ".json")
            write(record, {"passed": True, "exitCode": 0})
            stages.append({"stage": label, "passed": True, "sha256": generate_manifest.sha256(record)})
        final = dict(exitCode=0, passed=True, phasePassed=True, fullPassed=True,
                     phase="full", sourceCommit="original", status="finished",
                     requiredStages=STAGES, stages=stages, safeSelectedDeclarations=7, shard=name)
        write(directory / "final.json", final)
        return final

    def test_single_layouts_are_equivalent(self):
        self.make(self.dest)
        reconcile(self.root, self.dest)
        result = (self.root / "completed.json").read_bytes()
        nested = self.root / "nested"
        self.make(nested / "check-01")
        reconcile(self.root, nested)
        self.assertEqual(result, (self.root / "completed.json").read_bytes())

    def test_reject_mixed_and_nested_duplicates(self):
        self.make(self.dest)
        self.make(self.dest / "check-01")
        with self.assertRaises(ValueError):
            reconcile(self.root, self.dest)
        (self.dest / "final.json").unlink()
        self.make(self.dest / "check-01" / "extra")
        with self.assertRaises(ValueError):
            reconcile(self.root, self.dest)

    def test_multi_requires_full_named_set(self):
        self.plan["groups"]["check-02"] = digest(self.scope)
        write(self.root / "plan.json", self.plan)
        self.make(self.dest)
        with self.assertRaises(ValueError):
            reconcile(self.root, self.dest)
        nested = self.root / "nested"
        self.make(nested / "check-01")
        with self.assertRaises(ValueError):
            reconcile(self.root, nested)
        self.make(nested / "check-02", "check-02")
        reconcile(self.root, nested)

    def test_flat_still_checks_identity_scope_and_integrity(self):
        final = self.make(self.dest)
        for override in [dict(shard="check-02"), dict(sourceCommit="different"),
                         dict(fullPassed=False), dict(stages=final["stages"][:-1])]:
            write(self.dest / "final.json", {**final, **override})
            with self.assertRaises(ValueError):
                reconcile(self.root, self.dest)
        write(self.dest / "final.json", final)
        write(self.dest / "scope.json", {"roots": ["Other"]})
        with self.assertRaises(ValueError):
            reconcile(self.root, self.dest)
        write(self.dest / "scope.json", self.scope)
        write(self.dest / "replay.json", {"passed": True, "exitCode": 0, "extra": True})
        with self.assertRaises(ValueError):
            reconcile(self.root, self.dest)


if __name__ == "__main__":
    unittest.main()
