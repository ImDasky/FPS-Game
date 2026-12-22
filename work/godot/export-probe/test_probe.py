import json
from pathlib import Path
import subprocess
import tempfile
import unittest

import probe


class Checks(unittest.TestCase):
    def test_template_fail_closed(self):
        reason = ["No export template found at the expected path:", "/isolated/linux_release.x86_64"]
        ok = {"exit": 1, "files": [], "diagnostics": reason}
        self.assertTrue(probe.missing_template_confirmed(ok, "release"))
        self.assertFalse(probe.missing_template_confirmed(ok, "debug"))
        self.assertFalse(probe.missing_template_confirmed(dict(ok, exit=0), "release"))
        self.assertFalse(probe.missing_template_confirmed(dict(ok, files=["stale.x86_64"]), "release"))
        self.assertFalse(probe.missing_template_confirmed(dict(ok, diagnostics=["other error"]), "release"))

    def test_inventory_does_not_count_invalid_file_as_template(self):
        with tempfile.TemporaryDirectory() as d:
            directory = Path(d)
            (directory / probe.template_name("release")).write_text("not ELF")
            r = probe.inventory(directory, "4.8.stable")["linux_x86_64"]
        self.assertEqual(r["release"]["status"], "not_linux_x86_64_elf")
        self.assertEqual(r["debug"]["status"], "absent")

    def test_boot_is_not_just_exit_code(self):
        p = {"payload": "fps-godot-export-probe-v1", "texture_px": [8, 4], "commit": "pretend"}
        line = "G11_BOOT=" + json.dumps(p)
        make = lambda out, status=0, err="": subprocess.CompletedProcess([], status, out, err)
        self.assertEqual(probe.parse_boot(make(line)), p)
        self.assertIsNone(probe.parse_boot(make("quiet exit")))
        self.assertIsNone(probe.parse_boot(make(line + "\n" + line)))
        self.assertIsNone(probe.parse_boot(make(line, 1)))
        self.assertIsNone(probe.parse_boot(make(line, err="ERROR: missing dependency")))


if __name__ == "__main__":
    unittest.main()
