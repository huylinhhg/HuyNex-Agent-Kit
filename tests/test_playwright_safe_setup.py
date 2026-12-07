import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT_ROOT = Path(__file__).resolve().parent.parent
SETUP_SCRIPT = KIT_ROOT / "bin" / "huynex-playwright-safe-setup"

sys.path.insert(0, str(KIT_ROOT / "scripts"))
import validate  # noqa: E402


class TestPlaywrightSafeSetup(unittest.TestCase):
    def test_script_exists_and_no_pii(self):
        self.assertTrue(SETUP_SCRIPT.is_file(), f"Missing {SETUP_SCRIPT}")
        content = SETUP_SCRIPT.read_text(encoding="utf-8")
        for flag in ("--install", "--check", "--uninstall"):
            self.assertIn(flag, content)
        for pattern, reason in validate.FORBIDDEN_PATTERNS:
            import re
            self.assertEqual(
                re.findall(pattern, content, re.IGNORECASE),
                [],
                f"Found forbidden pattern ({reason}) in setup script",
            )

    @unittest.skipIf(sys.platform == "win32" or not shutil.which("bash"), "POSIX bash required")
    def test_bash_syntax(self):
        res = subprocess.run(
            ["bash", "-n", str(SETUP_SCRIPT)],
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(res.returncode, 0, res.stderr)

    @unittest.skipUnless(
        sys.platform == "darwin" and shutil.which("clang") and shutil.which("zsh"),
        "macOS + clang + zsh required",
    )
    def test_macos_isolated_lifecycle(self):
        with tempfile.TemporaryDirectory() as tmp_home:
            home_path = Path(tmp_home)
            env = {
                k: v
                for k, v in os.environ.items()
                if k not in ("PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH", "DYLD_INSERT_LIBRARIES")
            }
            env["HOME"] = tmp_home

            # 1. --check must fail on clean temp HOME
            res_pre = subprocess.run(
                [str(SETUP_SCRIPT), "--check"],
                env=env,
                capture_output=True,
                text=True,
                timeout=15,
            )
            self.assertNotEqual(res_pre.returncode, 0)

            # 2. Pre-populate ~/.zshenv with existing user content
            zshenv = home_path / ".zshenv"
            original_content = "export USER_KEEP_VAR=1\n"
            zshenv.write_text(original_content, encoding="utf-8")

            # 3. --install builds dylib, wrapper, and configures ~/.zshenv
            res_install = subprocess.run(
                [str(SETUP_SCRIPT), "--install"],
                env=env,
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertEqual(res_install.returncode, 0, res_install.stderr + res_install.stdout)

            dylib = home_path / ".local" / "lib" / "playwright-safe" / "libpw_no_secure_input.dylib"
            wrapper = home_path / ".local" / "bin" / "playwright-chrome-headless"
            self.assertTrue(dylib.is_file(), "Compiled dylib missing")
            self.assertTrue(wrapper.is_file() and os.access(wrapper, os.X_OK), "Executable wrapper missing")

            otool_res = subprocess.run(
                ["otool", "-l", str(dylib)],
                capture_output=True,
                text=True,
                timeout=10,
            )
            self.assertEqual(otool_res.returncode, 0)
            self.assertIn("__interpose", otool_res.stdout)

            zshenv_text = zshenv.read_text(encoding="utf-8")
            self.assertIn("export USER_KEEP_VAR=1", zshenv_text)
            self.assertIn("# >>> huynex-playwright-safe >>>", zshenv_text)

            # 4. --install is idempotent
            res_install_2 = subprocess.run(
                [str(SETUP_SCRIPT), "--install"],
                env=env,
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertEqual(res_install_2.returncode, 0, res_install_2.stderr + res_install_2.stdout)
            zshenv_text_2 = zshenv.read_text(encoding="utf-8")
            self.assertEqual(zshenv_text_2.count("# >>> huynex-playwright-safe >>>"), 1)

            # 5. --check passes after install
            res_check = subprocess.run(
                [str(SETUP_SCRIPT), "--check"],
                env=env,
                capture_output=True,
                text=True,
                timeout=15,
            )
            self.assertEqual(res_check.returncode, 0, res_check.stderr + res_check.stdout)

            # 6. Fresh non-interactive zsh -c gets PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH without DYLD leak
            res_zsh = subprocess.run(
                [
                    "zsh",
                    "-c",
                    'printf "%s|%s" "${PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH:-}" "${DYLD_INSERT_LIBRARIES:-UNSET}"',
                ],
                env=env,
                capture_output=True,
                text=True,
                timeout=10,
            )
            self.assertEqual(res_zsh.returncode, 0, res_zsh.stderr)
            self.assertEqual(res_zsh.stdout, f"{wrapper}|UNSET")

            # 7. --uninstall removes artifacts and restores ~/.zshenv byte-for-byte
            res_uninstall = subprocess.run(
                [str(SETUP_SCRIPT), "--uninstall"],
                env=env,
                capture_output=True,
                text=True,
                timeout=15,
            )
            self.assertEqual(res_uninstall.returncode, 0, res_uninstall.stderr + res_uninstall.stdout)
            self.assertFalse(dylib.exists())
            self.assertFalse(wrapper.exists())
            self.assertEqual(zshenv.read_text(encoding="utf-8"), original_content)


if __name__ == "__main__":
    unittest.main()
