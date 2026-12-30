"""Reconcile one archived main run after the single-artifact layout fix."""
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import zipfile

from check_release import generate_manifest, plan, reconcile, require, write

REPOSITORY = "n-yamaguchi-0729/EtaleHomotopy"
SOURCE = "e24939fe20dad77df402fe18e34b812a2a2690b7"
RUN = 52711017147
ARTIFACTS = {
    "check-01": (18230533923, "91fe9d6b53447746d4550fff5c11e666de3f26ae3b9831e6c9a17369d546e54b"),
    "source-inventory": (18224466870, "b39e7c01966da73b644e9fb7f785a8747e8144c13f91c477007ee3cfcb08c19c"),
}
JOBS = {
    "verify / audit": (163132969454, "success"),
    "verify / build": (163133988252, "success"),
    "verify / Full verification check-01": (163163693148, "success"),
    "verify / Require coverage for the exact commit": (163191490603, "failure"),
}
V = ".github/scripts/publication/verification/"
CHANGES = {V + "check_release.py", V + "test_single_receipt.py",
           V + "recover_receipt.py", ".github/workflows/reconcile.yml"}


def request(path):
    return subprocess.check_output(["gh", "api", "repos/" + REPOSITORY + "/actions/" + path])


def verify_run():
    base = "runs/" + str(RUN)
    run = json.loads(request(base))
    require(run["repository"]["full_name"] == REPOSITORY and run["id"] == RUN and
            run["head_branch"] == "main" and run["head_sha"] == SOURCE and
            run["name"] == "Lean" and run["event"] == "push" and run["run_attempt"] == 1 and
            run["status"] == "completed" and run["conclusion"] == "failure", "Unexpected original run")
    jobs = json.loads(request(base + "/jobs?per_page=100"))
    require(jobs["total_count"] == len(jobs["jobs"]) == len(JOBS) and
            {j["name"]: (j["id"], j["conclusion"]) for j in jobs["jobs"]} == JOBS and
            all(j["status"] == "completed" and j["run_id"] == RUN and j["head_sha"] == SOURCE
                for j in jobs["jobs"]), "Required proof jobs did not all succeed")
    failed = [s["name"] for j in jobs["jobs"] for s in j["steps"] if s["conclusion"] == "failure"]
    require(failed == ["Match every independently regenerated scope with its full receipt"],
            "Only the final receipt collection can be recovered")


def download(label, destination):
    number, digest = ARTIFACTS[label]
    path = "artifacts/" + str(number)
    meta = json.loads(request(path))
    require(meta["name"] == label and meta["id"] == number and not meta["expired"] and
            meta["workflow_run"]["id"] == RUN and meta["workflow_run"]["head_sha"] == SOURCE and
            meta["digest"] == "sha256:" + digest, "Wrong artifact metadata")
    data = request(path + "/zip")
    require(hashlib.sha256(data).hexdigest() == digest, "Wrong archive digest")
    destination.mkdir()
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for item in z.infolist():
            name = item.filename
            require(name == Path(name).name and name.endswith((".json", ".log")), "Unexpected archive entry")
            with (destination / name).open("xb") as f:
                f.write(z.read(item))
    print("Verified original archive", label, digest, flush=True)


def main():
    def git(*args):
        return subprocess.check_output(["git", *args], text=True).strip()
    head = git("rev-parse", "HEAD")
    require(os.environ["GITHUB_REPOSITORY"] == REPOSITORY and os.environ["GITHUB_SHA"] == head and
            os.environ["GITHUB_REF"] == "refs/heads/main", "Recovery must run on main")
    require(git("show", "-s", "--format=%P", "HEAD") == SOURCE and
            set(git("diff", "--no-renames", "--name-only", SOURCE, head).splitlines()) == CHANGES and
            not git("status", "--porcelain", "--untracked-files=no"), "Unexpected checkout changes")
    verify_run()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        original = root / "source"
        subprocess.run(["git", "worktree", "add", "--detach", str(original), SOURCE], check=True)
        try:
            download("source-inventory", root / "inventory")
            download("check-01", root / "receipts")
            evidence = Path("tmp/recovered")
            require(not evidence.exists(), "Use a fresh output directory")
            reviewed = plan(original, evidence)
            require(reviewed == generate_manifest.load_json(root / "inventory/plan.json")
                    and reviewed["commit"] == SOURCE and set(reviewed["groups"]) == {"check-01"},
                    "Regenerated plan differs from original audit")
            reconcile(evidence, root / "receipts")
            result = generate_manifest.load_json(evidence / "completed.json")
            result["reconciliation"] = dict(recoveryCommit=head, originalRun=RUN,
                                             originalJobs=JOBS, archives=ARTIFACTS)
            write(evidence / "completed.json", result)
        finally:
            subprocess.run(["git", "worktree", "remove", str(original)], check=True)


if __name__ == "__main__":
    main()
