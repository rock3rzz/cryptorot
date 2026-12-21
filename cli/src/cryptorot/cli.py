"""cryptorot: sends your .py and .java files to the CryptoRot scan service and prints what has to change."""
import argparse
import io
import json
import os
import subprocess
import sys
import tarfile
import urllib.error
import urllib.parse
import urllib.request

from . import __version__

API = "https://api.cryptorot.tech"
EXT = (".py", ".java")
SKIP = {".git", "__pycache__", "node_modules", ".venv", "venv", "site-packages", ".tox", "build", "dist"}
MAX_FILES, MAX_BYTES = 1500, 20_000_000
CLOCKS = ("now", "policy", "quantum")


class Fail(Exception):
    pass


def collect(root):
    """The .py and .java files under root. Inside a git repository only tracked and unignored files count."""
    if os.path.isfile(root):
        if not root.endswith(EXT):
            raise Fail("CryptoRot reads .py and .java files")
        return os.path.dirname(root) or ".", [os.path.basename(root)]
    if not os.path.isdir(root):
        raise Fail("no such file or folder: " + root)
    names = None
    try:
        r = subprocess.run(["git", "-C", root, "ls-files", "-z", "-co", "--exclude-standard"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        if r.returncode == 0:
            names = [n for n in r.stdout.decode("utf-8", "surrogateescape").split("\0") if n]
    except OSError:
        pass
    if names is None:
        names = []
        for d, dirs, files in os.walk(root):
            dirs[:] = [x for x in dirs if x not in SKIP]
            names += [os.path.relpath(os.path.join(d, f), root).replace(os.sep, "/") for f in files]
    keep = []
    for n in sorted(set(names)):
        p = os.path.join(root, n)
        if n.endswith(EXT) and not SKIP.intersection(n.split("/")[:-1]) and os.path.isfile(p) and not os.path.islink(p):
            keep.append(n)
    return root, keep


def pack(root, names):
    buf, total = io.BytesIO(), 0
    with tarfile.open(fileobj=buf, mode="w:gz") as t:
        for n in names:
            with open(os.path.join(root, n), "rb") as f:
                data = f.read()
            total += len(data)
            if total > MAX_BYTES:
                raise Fail("too much code for 1 scan (limit 20 MB), point cryptorot at a smaller folder")
            info = tarfile.TarInfo(n)
            info.size = len(data)
            t.addfile(info, io.BytesIO(data))
    return buf.getvalue()


def post(api, path, body, ctype, key):
    if not api.startswith("https://") and not api.startswith(("http://localhost", "http://127.0.0.1")):
        raise Fail("the service address has to start with https://")
    h = {"content-type": ctype, "user-agent": "cryptorot-cli/" + __version__}
    if key:
        h["authorization"] = "Bearer " + key
    try:
        with urllib.request.urlopen(urllib.request.Request(api.rstrip("/") + path, data=body, headers=h), timeout=300) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace")
        try:
            msg = json.loads(raw).get("detail") or raw
        except (ValueError, AttributeError):
            msg = "the scan service answered " + str(e.code)
        raise Fail(str(msg)[:300])
    except (urllib.error.URLError, OSError, ValueError) as e:
        raise Fail("could not reach the scan service: " + str(getattr(e, "reason", e)))


def clean(s):
    """Text from scanned files goes to a terminal, so control characters are dropped."""
    return "".join(c if c.isprintable() else " " for c in str(s))


def show(rep, tests, color, out):
    c = (lambda code, s: "\033[%sm%s\033[0m" % (code, s)) if color else (lambda code, s: s)
    F = [f for f in rep.get("findings", []) if f.get("clock") in CLOCKS and (tests or f.get("scope") == "source")]
    F.sort(key=lambda f: (f.get("due") or 0, f.get("file", ""), f.get("line", 0)))
    for f in F:
        due = f.get("due")
        year = c("31;1", "now ") if not due else c("33;1", str(due))
        print("%s  %s  %s" % (year, c("1", clean(f.get("title", ""))), c("2", "%s:%s" % (clean(f.get("file", "")), f.get("line", "")))), file=out)
        if f.get("fix"):
            print("      " + clean(f["fix"]), file=out)
    n = {k: sum(f["clock"] == k for f in F) for k in CLOCKS}
    if F:
        print("\n%d to fix: %d broken today, %d with a standards deadline, %d that quantum computers will break" % (len(F), n["now"], n["policy"], n["quantum"]), file=out)
    else:
        print("Nothing weak found.", file=out)
    hidden = 0 if tests else sum(f.get("clock") in CLOCKS and f.get("scope") != "source" for f in rep.get("findings", []))
    if hidden:
        print("%d more in tests and examples. Add --tests to see them." % hidden, file=out)
    blind = rep.get("blind_spots") or []
    if blind:
        print("%d places could not be read with certainty. Use --format json to list them." % len(blind), file=out)
    return F


def main(argv=None):
    ap = argparse.ArgumentParser(prog="cryptorot", description="Find RSA, elliptic curves and broken crypto in Python and Java, with the year each one has to go.",
                                 epilog="Your .py and .java files are sent to api.cryptorot.tech and deleted when the scan ends. https://cryptorot.tech/privacy")
    ap.add_argument("target", nargs="?", default=".", help="folder, file or public GitHub link (default: this folder)")
    ap.add_argument("--format", choices=("text", "json", "sarif", "cbom"), default="text", help="output format")
    ap.add_argument("-o", "--output", metavar="FILE", help="write the result to FILE")
    ap.add_argument("--fail-on", default="", metavar="LIST", help="exit 1 when a finding is on one of these: now, policy, quantum (comma separated)")
    ap.add_argument("--tests", action="store_true", help="include findings in tests and examples")
    ap.add_argument("--api-key", default=os.environ.get("CRYPTOROT_KEY", ""), help="key from cryptorot.tech/account, or set CRYPTOROT_KEY")
    ap.add_argument("--api-url", default=os.environ.get("CRYPTOROT_API", API), help=argparse.SUPPRESS)
    ap.add_argument("--no-color", action="store_true")
    ap.add_argument("--version", action="version", version="cryptorot " + __version__)
    a = ap.parse_args(argv)
    fail_on = [x.strip() for x in a.fail_on.split(",") if x.strip()]
    if set(fail_on) - set(CLOCKS):
        ap.error("--fail-on takes now, policy and quantum")
    if fail_on and a.format in ("sarif", "cbom"):
        ap.error("--fail-on works with --format text or json")
    try:
        if "github.com/" in a.target and not os.path.exists(a.target):
            if a.format in ("sarif", "cbom"):
                raise Fail("clone the repository first to get " + a.format)
            print("Asking the scan service to read " + a.target, file=sys.stderr)
            rep = post(a.api_url, "/github", json.dumps({"url": a.target}).encode(), "application/json", a.api_key)
            rep = rep.get("rep", rep)
        else:
            root, names = collect(a.target)
            if not names:
                raise Fail("no .py or .java files here")
            if len(names) > MAX_FILES:
                raise Fail("%d files is over the limit of %d for 1 scan, point cryptorot at a smaller folder" % (len(names), MAX_FILES))
            print("Sending %d file%s to %s. Your code is deleted when the scan ends." % (len(names), "" if len(names) == 1 else "s", urllib.parse.urlparse(a.api_url).netloc), file=sys.stderr)
            q = urllib.parse.urlencode({"format": "json" if a.format == "text" else a.format, "name": os.path.basename(os.path.abspath(a.target))})
            rep = post(a.api_url, "/ci?" + q, pack(root, names), "application/gzip", a.api_key)
        out = open(a.output, "w", encoding="utf-8") if a.output else sys.stdout
        try:
            if a.format == "text":
                show(rep, a.tests, not (a.no_color or a.output or os.environ.get("NO_COLOR") or not sys.stdout.isatty()), out)
            else:
                json.dump(rep, out, indent=2)
                out.write("\n")
        finally:
            if a.output:
                out.close()
    except Fail as e:
        print("cryptorot: " + clean(e), file=sys.stderr)
        return 2
    except BrokenPipeError:  # the reader, such as head, stopped early
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        return 0
    except KeyboardInterrupt:
        return 130
    if fail_on and any(f.get("clock") in fail_on and (a.tests or f.get("scope") == "source") for f in rep.get("findings", [])):
        return 1
    return 0
