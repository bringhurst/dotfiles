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

    def run_script(self, script, stub, *, env=None):
        return subprocess.run(["/bin/bash", "--noprofile", "--norc"],
                              input=stub + "\n" + script, text=True, capture_output=True, env=env)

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

    def test_homebrew_autoupdate_starts_only_for_a_new_setup(self):
        script = self.render("run_once_after_darwin-setup-homebrew-autoupdate.sh.tmpl", {
            "chezmoi": {"os": "darwin"},
        })
        stub = '''brew() {
    if [ "$*" = "autoupdate start 24h --upgrade --cleanup" ]; then
        [ -d "$HOME/Library/LaunchAgents" ] || return 1
        [ -z "${SUDO_ASKPASS+x}" ] || return 1
    fi

    printf '%s\\n' "$*"
}'''
        setup = ["tap domt4/autoupdate", "trust --command domt4/autoupdate/autoupdate"]

        with tempfile.TemporaryDirectory() as home:
            env = {"HOME": home, "PATH": "/usr/bin:/bin", "SUDO_ASKPASS": "/unused/askpass"}
            result = self.run_script(script, stub, env=env)
            result.check_returncode()
            self.assertEqual(result.stdout.splitlines(), setup + [
                "autoupdate start 24h --upgrade --cleanup",
            ])

            agent = Path(home) / "Library/LaunchAgents/com.github.domt4.homebrew-autoupdate.plist"
            agent.touch()

            result = self.run_script(script, stub, env=env)
            result.check_returncode()
            self.assertEqual(result.stdout.splitlines(), setup + ["autoupdate status"])

    def test_homebrew_autoupdate_has_no_linux_script(self):
        script = self.render("run_once_after_darwin-setup-homebrew-autoupdate.sh.tmpl", {
            "chezmoi": {"os": "linux"},
        })
        self.assertEqual(script, "")

    def test_linux_installs_in_one_command_and_reports_failure(self):
        for distro, manager, package in (
            ("debian", "apt-get", "clang-tools"),
            ("mariner", "yum", "clang-tools-extra"),
            ("mariner2", "yum", "clang-tools-extra"),
        ):
            with self.subTest(distro=distro):
                script = self.render("run_onchange_linux-install-packages.sh.tmpl", {
                    "chezmoi": {"os": "linux", "osRelease": {"id": distro}},
                })
                result = self.run_script(script, '''sudo() {
    printf '%s\\n' "$*"
    return 100
}''')

                self.assertEqual(result.returncode, 100)
                invocations = result.stdout.splitlines()
                self.assertEqual(len(invocations), 1)
                args = invocations[0].split()
                self.assertEqual(args[:3], [manager, "install", "-y"])
                self.assertIn(package, args)

    def test_unsupported_linux_distro_has_no_install_script(self):
        script = self.render("run_onchange_linux-install-packages.sh.tmpl", {
            "chezmoi": {"os": "linux", "osRelease": {"id": "unknown"}},
        })
        self.assertEqual(script, "")
