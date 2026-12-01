"""Check startup paths and terminal settings in temporary homes."""

from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


SOURCE = Path(__file__).resolve().parents[1]


class ShellEnvironmentTest(unittest.TestCase):
    def test_shell_env_preserves_term_and_avoids_duplicate_paths(self):
        for shell, options, rc in (
            ("bash", ["--noprofile", "--norc"], ".bashenv"),
            ("zsh", ["-f"], ".zshenv"),
        ):
            executable = shutil.which(shell)
            if not executable:
                continue

            with self.subTest(shell=shell), tempfile.TemporaryDirectory() as temp:
                home = Path(temp)
                config = home / ".config/shell"
                config.mkdir(parents=True)
                shutil.copyfile(SOURCE / "private_dot_config/shell/env.sh", config / "env.sh")
                shutil.copyfile(SOURCE / f"dot_{rc[1:]}", home / rc)

                for path in ("bin", ".volta/bin", ".cargo/bin", ".atuin/bin"):
                    (home / path).mkdir(parents=True)

                script = '''
. "$HOME/$TEST_RC"
. "$HOME/$TEST_RC"
printf '%s\\n' "$TERM" "$PATH"
'''
                result = subprocess.run([executable, *options, "-c", script], env={
                    "HOME": temp, "PATH": "/usr/bin:/bin", "TERM": "tmux-256color", "TEST_RC": rc,
                }, text=True, capture_output=True, check=True)

                term, path = result.stdout.splitlines()
                entries = path.split(":")
                self.assertEqual(term, "tmux-256color")
                for name in ("bin", ".volta/bin", ".cargo/bin"):
                    self.assertEqual(entries.count(str(home / name)), 1)

                self.assertEqual(entries[-1], str(home / ".cargo/bin"))
                self.assertNotIn(str(home / ".atuin/bin"), entries)
                self.assertNotIn("~/.atuin/bin", entries)
