"""Check where Vim stores recovery files and history."""

import os
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile
import unittest


SOURCE = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("vim"), "Requires Vim")
class VimStateTest(unittest.TestCase):
    def test_vim_uses_private_state_directory(self):
        for state_home in (None, "custom state"):
            with self.subTest(state_home=state_home), tempfile.TemporaryDirectory() as temp:
                home = Path(temp).resolve()
                report = home / "options"
                env = dict(os.environ, HOME=str(home), TERM="xterm-256color", VIM_REPORT=str(report))
                env.pop("XDG_STATE_HOME", None)
                if state_home:
                    env["XDG_STATE_HOME"] = str(home / state_home)

                state = home / (state_home or ".local/state") / "vim"
                options = "[&undodir, &backupdir, &directory, &viminfofile, g:netrw_home]"
                subprocess.run([
                    "vim", "-u", str(SOURCE / "dot_vimrc"), "--noplugin", "-i", "NONE", "-es",
                    "-c", f"call writefile({options}, $VIM_REPORT)", "-c", "qa!",
                ], env=env, cwd=home, capture_output=True, check=True)

                paths = [state / name for name in ("undos", "backups", "swaps", "viminfo", "netrw")]
                self.assertEqual(report.read_text().splitlines(), [str(path) for path in paths])
                for directory in [state, *(path for path in paths if path.name != "viminfo")]:
                    self.assertTrue(directory.is_dir())
                    self.assertEqual(stat.S_IMODE(directory.stat().st_mode), 0o700)
