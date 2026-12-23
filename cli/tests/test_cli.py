"""Run: python3 -m unittest discover -s cli/tests   (CR_CLI=<cli folder> tests another copy)"""
import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
import urllib.request
sys.path.insert(0, os.path.join(os.environ.get("CR_CLI") or os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from cryptorot import cli  # noqa: E402

FILES = {"app.py": "x = 1\n", "new.py": "x = 1\n", "local_settings.py": "KEY = 1\n", "pkg/B.java": "class B {}\n", ".gitignore": "local_settings.py\n"}
SENT = ["app.py", "new.py", "pkg/B.java"]


def git(d, *a):
    subprocess.run(["git", "-C", d, "-c", "user.name=t", "-c", "user.email=t@example.com", *a], check=True, stdout=subprocess.DEVNULL)


class Case(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.d, self.sent = t.name, []
        for n, s in FILES.items():
            os.makedirs(os.path.dirname(os.path.join(self.d, n)), exist_ok=True)
            with open(os.path.join(self.d, n), "w") as f:
                f.write(s)
        old = urllib.request.urlopen, os.environ.copy()

        def back():
            urllib.request.urlopen = old[0]
            os.environ.clear()
            os.environ.update(old[1])
        self.addCleanup(back)

        def urlopen(r, **k):
            self.sent.append(r.full_url)
            raise OSError("blocked in tests")
        urllib.request.urlopen = urlopen

    def repo(self):
        git(self.d, "init", "-q")
        git(self.d, "add", "app.py", "pkg", ".gitignore")
        git(self.d, "commit", "-qm", "x")

    def run_cli(self, *a):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = cli.main(list(a))
            except SystemExit as e:
                code = e.code
        return code, out.getvalue(), err.getvalue()

    def test_ignored_files_stay_out(self):
        self.repo()
        self.assertEqual(cli.collect(self.d)[1], SENT)

    def test_stops_when_git_refuses(self):
        self.repo()
        os.environ["GIT_TEST_ASSUME_DIFFERENT_OWNER"] = "1"
        for target in (self.d, os.path.join(self.d, "pkg")):
            code, _, err = self.run_cli(target)
            self.assertEqual((code, self.sent), (2, []))
            self.assertIn("nothing was sent", err)

    def test_stops_when_git_is_missing(self):
        self.repo()
        os.environ["PATH"] = self.d
        code, _, err = self.run_cli(self.d)
        self.assertEqual((code, self.sent), (2, []))

    def test_plain_folder_works_without_git(self):
        os.environ["PATH"] = self.d
        self.assertEqual(cli.collect(self.d)[1], sorted(SENT + ["local_settings.py"]))

    def test_list_prints_and_sends_nothing(self):
        self.repo()
        code, out, err = self.run_cli(self.d, "--list")
        self.assertEqual((code, out.split(), self.sent), (0, SENT, []))
        self.assertIn("3 files", err)

    def test_service_address(self):
        for bad in ("http://localhost.example.com", "http://127.0.0.1.example.com", "http://localhost@example.com", "http://example.com", "https://", "ftp://localhost"):
            with self.assertRaises(cli.Fail) as e:
                cli.post(bad, "/ci", b"", "x", "key")
            self.assertIn("https://", str(e.exception))
        self.assertEqual(self.sent, [])
        for good in ("https://api.cryptorot.tech", "http://localhost:8000", "http://127.0.0.1:8000", "http://[::1]:8000"):
            with self.assertRaises(cli.Fail):
                cli.post(good, "/ci", b"", "x", "key")
        self.assertEqual(len(self.sent), 4)


if __name__ == "__main__":
    unittest.main()
