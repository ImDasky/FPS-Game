"""Only synthetic artifact records and plain bytes. Never creates a UE project or build."""
import copy
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

import f03_preflight as f


def codes(result):
    return {x["code"] for x in result["issues"]}


class GuardTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="f03-guard-synthetic-")
        self.addCleanup(self.temp.cleanup)
        self.stage = Path(self.temp.name) / "artifact-probes"
        self.stage.mkdir()
        tick = time.time_ns()
        self.plan = dict(
            schema=f.SCHEMA,
            purpose="f03-clean-empty-client-and-server",
            planner_acceptance=False,
            checkout="a" * 40,
            run_id="synthetic-guard-only",
            pins={k: "TEST VALUE ONLY" for k in f.PIN_KEYS},
            expected_targets={k: dict(target_type=k, target_name="UnitTest" + k,
                                      configuration="Development", platform="UnitTest",
                                      arch="UnitTest") for k in f.KINDS},
        )
        self.run = {k: copy.deepcopy(self.plan[k]) for k in
                    ("schema", "purpose", "planner_acceptance", "checkout", "run_id", "pins")}
        self.run.update(
            started_ns=tick - 1_000_000_000,
            finished_ns=tick + 1_000_000_000,
            process_exit_code=0,
            before_run_cache_check={k: False for k in f.CACHE_KEYS},
            initial_output_entries=[],
            targets={},
        )
        for k in f.KINDS:
            a = copy.deepcopy(self.plan["expected_targets"][k])
            a["process_exit_code"] = 0
            a["artifacts"] = {}
            self.run["targets"][k] = a
            for typ in f.ARTIFACT_KEYS:
                filename = k + "_" + typ + ".fixture"
                raw = ("Synthetic detector probe only: no Unreal artifact. " + filename).encode()
                path = self.stage / filename
                path.write_bytes(raw)
                os.utime(path, ns=(tick, tick))
                a["artifacts"][typ] = dict(path=filename, size=len(raw),
                                           sha256=hashlib.sha256(raw).hexdigest())
        self.timestamp = tick

    def check(self, *wanted):
        r = f.check_manifest(self.plan, self.run, self.stage)
        self.assertFalse(r["planner_acceptance"])
        self.assertFalse(r["planner_state_written"])
        self.assertFalse(r["engine_executed"])
        if wanted:
            self.assertEqual("blocked", r["status"])
            self.assertTrue(set(wanted).issubset(codes(r)), r)
        else:
            self.assertEqual("static_checks_only", r["status"])
            self.assertEqual(6, r["target_artifact_files_checked"])
        return r

    def rec(self, role, kind):
        return self.run["targets"][role]["artifacts"][kind]

    def test_structurally_coherent_synthetic_envelope_is_never_a_build(self):
        self.check()

    def test_missing_build_tool_project_and_output(self):
        with mock.patch.object(f.shutil, "which", return_value=None):
            r = f.probe()
        self.assertEqual("blocked", r["status"])
        self.assertEqual(
            {"BUILD_TOOL_NOT_FOUND_IN_CHECKED_LOCATIONS", "PROJECT_DESCRIPTOR_MISSING",
             "OUTPUT_DIRECTORY_MISSING"}, codes(r))
        self.assertFalse(r["engine_executed"])
        self.assertFalse(r["planner_acceptance"])

    def test_a_log_without_server_outputs_is_rejected(self):
        del self.run["targets"]["Server"]["artifacts"]["binary"]
        self.check("TARGET_ARTIFACTS_MISSING")

    def test_empty_or_missing_staging_root_is_rejected(self):
        gone = self.stage / "never-generated"
        self.assertIn("OUTPUT_DIRECTORY_MISSING", codes(f.check_manifest(self.plan, self.run, gone)))
        gone.mkdir()
        self.assertIn("ARTIFACT_UNREADABLE_OR_OUTSIDE_STAGING",
                      codes(f.check_manifest(self.plan, self.run, gone)))

    def test_stale_timestamp_rejected_even_with_exact_hash(self):
        r = self.rec("Server", "binary")
        t = self.run["started_ns"] - 2_000_000_000
        os.utime(self.stage / r["path"], ns=(t, t))
        self.check("ARTIFACT_STALE_OR_CLOCK_MISMATCH")

    def test_post_run_artifact_rejected(self):
        r = self.rec("Server", "native_target_receipt")
        t = self.run["finished_ns"] + 2_000_000_000
        os.utime(self.stage / r["path"], ns=(t, t))
        self.check("ARTIFACT_STALE_OR_CLOCK_MISMATCH")

    def test_same_length_altered_bytes(self):
        r = self.rec("Server", "binary")
        p = self.stage / r["path"]
        p.write_bytes(b"x" * r["size"])
        os.utime(p, ns=(self.timestamp, self.timestamp))
        self.check("ARTIFACT_DIGEST_MISMATCH")

    def test_client_and_server_cannot_reuse_same_path(self):
        self.run["targets"]["Server"]["artifacts"]["binary"] = self.rec("Client", "binary")
        self.check("ARTIFACT_PATH_REUSED")

    def test_same_target_binary_bytes_under_two_names_are_flagged(self):
        a = self.rec("Client", "binary")
        b = self.rec("Server", "binary")
        p = self.stage / b["path"]
        p.write_bytes((self.stage / a["path"]).read_bytes())
        os.utime(p, ns=(self.timestamp, self.timestamp))
        b["sha256"], b["size"] = a["sha256"], a["size"]
        self.check("CLIENT_SERVER_BINARY_BYTES_IDENTICAL")

    def test_editor_under_client_role_is_a_negative(self):
        self.run["targets"]["Client"]["target_type"] = "Editor"
        self.check("WRONG_TARGET_CONFIGURATION_OR_PLATFORM")

    def test_wrong_architecture_not_matched_by_name(self):
        self.run["targets"]["Server"]["arch"] = "not_planned"
        self.check("WRONG_TARGET_CONFIGURATION_OR_PLATFORM")

    def test_nonzero_exit_not_rescued_by_existing_outputs(self):
        self.run["process_exit_code"] = 1
        self.run["targets"]["Server"]["process_exit_code"] = 42
        self.check("BUILD_EXIT_NOT_ZERO", "TARGET_EXIT_NOT_ZERO")

    def test_local_plugin_cache_negative(self):
        self.run["before_run_cache_check"]["author_plugin_cache"] = True
        self.run["initial_output_entries"] = ["leftover only"]
        self.check("CACHE_BASELINE_UNCLEAN_OR_UNKNOWN", "OUTPUT_STAGING_NOT_EMPTY_OR_UNRECORDED")

    def test_unknown_cache_state_is_not_clean(self):
        del self.run["before_run_cache_check"]["shared_ddc"]
        self.check("CACHE_BASELINE_UNCLEAN_OR_UNKNOWN")

    def test_version_and_checkout_change_reject(self):
        self.run["checkout"] = "b" * 40
        self.run["pins"]["engine_build"] = "another"
        self.check("CHECKOUT_MISSING_OR_WRONG", "TOOLCHAIN_PIN_MISSING_OR_WRONG")

    def test_acceptance_bit_and_wrong_run_reject(self):
        self.run["planner_acceptance"] = True
        self.run["run_id"] = "different-run"
        self.check("ACCEPTANCE_CLAIM_FORBIDDEN", "RUN_ID_MISSING_OR_WRONG")

    def test_absolute_or_escaping_or_windows_paths_rejected(self):
        for raw in ("/tmp/foreign", "../foreign", "a/../foreign", "C:\\outside", "a//other"):
            with self.subTest(raw=raw):
                self.rec("Server", "binary")["path"] = raw
                self.check("ARTIFACT_UNREADABLE_OR_OUTSIDE_STAGING")

    def test_linked_artifact_rejected(self):
        b = self.rec("Server", "binary")
        read = self.stage / b["path"]
        link = self.stage / "link.fixture"
        link.symlink_to(read)
        b["path"] = link.name
        self.check("ARTIFACT_UNREADABLE_OR_OUTSIDE_STAGING")

    def test_duplicate_json_keys_and_nonfinite_constants_rejected(self):
        p = self.stage / "bad.json"
        for specimen in ('{"version":1,"version":2}', '{"NaN":NaN}', '[]'):
            with self.subTest(specimen=specimen):
                p.write_text(specimen, encoding="utf-8")
                with self.assertRaises(ValueError):
                    f.load_json(p)

    def test_a_target_failure_always_exits_nonzero_via_cli(self):
        self.run["targets"]["Server"]["target_type"] = "Editor"
        d = self.stage.parent
        for doc, data in [("plan.json", self.plan), ("observed.json", self.run)]:
            (d / doc).write_text(json.dumps(data), encoding="utf-8")
        result = subprocess.run(
            [sys.executable, "-B", f.__file__, "check", "--plan", str(d / "plan.json"),
             "--run", str(d / "observed.json"), "--artifact-root", str(self.stage)],
            check=False, capture_output=True, text=True,
        )
        self.assertEqual(2, result.returncode)
        self.assertIn("WRONG_TARGET_CONFIGURATION_OR_PLATFORM",
                      codes(json.loads(result.stdout)))

    def test_descriptor_structural_guard_is_an_in_memory_check_only(self):
        c = f.Check()
        module = f.module_from_descriptor(
            {"FileVersion": 3, "Modules": [{"Name": "UnitTest", "Type": "Runtime"}],
             "Plugins": [{"Name": "Synthetic", "Enabled": True}]}, c)
        self.assertEqual("UnitTest", module)
        self.assertIn("EXPLICIT_NONEMPTY_PLUGIN_ENABLEMENT_NOT_ALLOWED", codes(c.result("probe")))


if __name__ == "__main__":
    unittest.main()
