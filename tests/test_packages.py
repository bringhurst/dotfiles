"""Render install scripts and test them with stub package commands."""

import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


SOURCE = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("chezmoi"), "Requires chezmoi")
class PackageSelectionTest(unittest.TestCase):
    def render(self, path, data):
        with tempfile.TemporaryDirectory() as temp:
            command = [
                "chezmoi", "--source", str(SOURCE),
                "--config", str(Path(temp) / "chezmoi.toml"),
                "--persistent-state", str(Path(temp) / "state.db"),
                "--cache", str(Path(temp) / "cache"),
                "--override-data", json.dumps(data), "execute-template",
            ]
            return subprocess.run(command, input=(SOURCE / path).read_text(),
                                  text=True, capture_output=True, check=True).stdout

    def run_script(self, script, stub):
        return subprocess.run(["/bin/bash", "--noprofile", "--norc"],
                              input=stub + "\n" + script, text=True, capture_output=True)

    def test_history_profile_matches_brewfile(self):
        for setting in (None, "local", "personal", "unknown", True):
            with self.subTest(setting=setting):
                data = {"chezmoi": {"os": "darwin"}}
                if setting is not None:
                    data["historyProfile"] = setting

                personal = setting == "personal"
                profile = self.render("private_dot_config/shell/history-profile.tmpl", data)
                self.assertEqual(profile, "personal\n" if personal else "local\n")

                script = self.render("run_onchange_darwin-install-packages.sh.tmpl", data)
                result = self.run_script(script, "brew() { /bin/cat; }")
                result.check_returncode()

                self.assertIn('brew "atuin"' if personal else 'brew "mcfly"', result.stdout)
                self.assertNotIn('brew "mcfly"' if personal else 'brew "atuin"', result.stdout)
