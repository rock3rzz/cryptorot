"""cryptorot: sends your source files to the CryptoRot scan service and prints what has to change."""
import argparse
import io
import json
import os
import re
import subprocess
import sys
import tarfile
import urllib.error
import urllib.parse
import urllib.request

from . import __version__
from .look import AMBER, EMBER, GREEN, Look, Stage

API = "https://api.cryptorot.tech"
EXT = (".py", ".java", ".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".mts", ".cts", ".vue", ".svelte")
PACKED = re.compile(r"\.d\.[cm]?ts$|[.-]min\.[cm]?js$")  # type descriptions and packed copies hold no source
SKIP = {".git", "__pycache__", "node_modules", ".venv", "venv", "site-packages", ".tox", "build", "dist"}
MAX_FILES, MAX_BYTES = 1500, 20_000_000
CLOCKS = ("now", "policy", "quantum")


class Fail(Exception):
    pass


def in_git(root):
    """True when root or a folder above it holds a .git entry."""
    d = os.path.realpath(root)
    while not os.path.lexists(os.path.join(d, ".git")):
        up = os.path.dirname(d)
        if up == d:
            return False
        d = up
    return True


def collect(root):
    """The Python, Java, JavaScript and TypeScript files under root. Inside a git repository only tracked and unignored files count."""
    if os.path.isfile(root):
        if not root.endswith(EXT):
            raise Fail("CryptoRot reads Python, Java, JavaScript and TypeScript files")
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
    if names is None and in_git(root):
        # without git we cannot tell which files are ignored, so nothing is sent
        raise Fail("this is a git repository but git could not list its files, so nothing was sent. "
                   "Run `git status` here to see why (git may be missing, or the folder may belong to another user)")
    if names is None:
        names = []
        for d, dirs, files in os.walk(root):
            dirs[:] = [x for x in dirs if x not in SKIP]
            names += [os.path.relpath(os.path.join(d, f), root).replace(os.sep, "/") for f in files]
    keep = []
    for n in sorted(set(names)):
        p = os.path.join(root, n)
        if n.endswith(EXT) and not PACKED.search(n) and not SKIP.intersection(n.split("/")[:-1]) and os.path.isfile(p) and not os.path.islink(p):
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
    try:
        u = urllib.parse.urlsplit(api)
        safe = u.hostname and (u.scheme == "https" or (u.scheme == "http" and u.hostname in ("localhost", "127.0.0.1", "::1")))
    except ValueError:
        safe = False
    if not safe:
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
        raise Fail(str(msg)[:300]) from None
    except (urllib.error.URLError, OSError, ValueError) as e:
        raise Fail("could not reach the scan service: " + str(getattr(e, "reason", e))) from None


def clean(s):
    """Text from scanned files goes to a terminal, so control characters are dropped."""
    return "".join(c if c.isprintable() else " " for c in str(s))


def show(rep, tests, look, name, stage):
    """The result by year. Findings with the same name and the same fix share 1 entry."""
    P = look.paint
    stage.look = look
    say = stage.say
    every = [f for f in rep.get("findings", []) if f.get("clock") in CLOCKS]
    F = every if tests else [f for f in every if f.get("scope") == "source"]
    n = {k: sum(f["clock"] == k for f in F) for k in CLOCKS}
    cov = rep.get("coverage") or {}
    read = "%s file%s" % (format(cov.get("files_parsed", 0), ","), "" if cov.get("files_parsed") == 1 else "s")
    if cov.get("loc"):
        read += " and %s line%s" % (format(cov["loc"], ","), "" if cov["loc"] == 1 else "s")
    top = [P("Crypto", bold=True) + P("Rot", EMBER, bold=True), P("Read %s in %s" % (read, clean(name)), dim=True), ""]

    def lines(k):
        if not F:
            return top + [P("Nothing weak found.", GREEN, bold=True)]
        c = lambda v: int(round(v * k))
        parts = [P("%d broken today" % c(n["now"]), EMBER, bold=True)] if n["now"] else []
        if len(F) > n["now"]:
            parts.append(P("%d with a deadline" % c(len(F) - n["now"]), AMBER, bold=True))
        return top + [P("%d thing%s to fix" % (c(len(F)), "" if len(F) == 1 else "s"), bold=True), "  ".join(parts)]
    stage.finish(lines, not F, min(1, (len(F) / 60) ** .5))
    groups = {}
    for f in F:
        groups.setdefault((f.get("due") or 0, clean(f.get("title", "")), clean(f.get("fix") or "")), []).append(f)
    last = None
    for (due, title, fix), fs in sorted(groups.items(), key=lambda g: (g[0][0], -len(g[1]), g[0][1])):
        col = AMBER if due else EMBER
        if due != last:
            k = sum(len(v) for g, v in groups.items() if g[0] == due)
            room = look.width - 26
            cubes = [P(look.cube + " ", col)] * min(k, room // 2)
            label = str(due) if due else "Now"
            stage.bar("  " + P("%-6s" % label, col, bold=True), cubes, P(" %d" % k, bold=True))
            say()
            last = due
        say("        " + P(title, bold=True) + (P("  in %d places" % len(fs), dim=True) if len(fs) > 1 else ""))
        for f in fs[:6]:
            say("        " + P(clean(f.get("file", "")), GREEN) + P(":%s" % f.get("line", ""), dim=True))
        if len(fs) > 6:
            say("        " + P("and %d more" % (len(fs) - 6), dim=True))
        if fix:
            look.wrap(fix, 8)
        say()
    hidden, blind = len(every) - len(F), rep.get("blind_spots") or []
    if hidden:
        say("  " + P("%d more in tests and examples. Add --tests to see them." % hidden, dim=True))
    if blind:
        say("  " + P("%d place%s could not be read with certainty. Add --format json to list them." % (len(blind), "" if len(blind) == 1 else "s"), dim=True))
    if hidden or blind:
        say()
    return F


def main(argv=None):
    ap = argparse.ArgumentParser(prog="cryptorot", description="Find RSA, elliptic curves and broken crypto in Python, Java and JavaScript, with the year each one has to go.",
                                 epilog="Your source files are sent to api.cryptorot.tech and deleted when the scan ends. https://cryptorot.tech/privacy")
    ap.add_argument("target", nargs="?", default=".", help="folder, file or public GitHub link (default: this folder)")
    ap.add_argument("--format", choices=("text", "json", "sarif", "cbom"), default="text", help="output format")
    ap.add_argument("-o", "--output", metavar="FILE", help="write the result to FILE")
    ap.add_argument("--fail-on", default="", metavar="LIST", help="exit 1 when a finding is on one of these: now, policy, quantum (comma separated)")
    ap.add_argument("--list", action="store_true", help="print the files that would be sent, then stop without sending anything")
    ap.add_argument("--tests", action="store_true", help="include findings in tests and examples")
    ap.add_argument("--api-key", default=os.environ.get("CRYPTOROT_KEY", ""), help="key from cryptorot.tech/account, or set CRYPTOROT_KEY")
    ap.add_argument("--api-url", default=os.environ.get("CRYPTOROT_API", API), help=argparse.SUPPRESS)
    ap.add_argument("--no-color", action="store_true", help="plain text, no lock")
    ap.add_argument("--no-animation", action="store_true", help="show the result without moving parts")
    ap.add_argument("--version", action="version", version="cryptorot " + __version__)
    a = ap.parse_args(argv)
    fail_on = [x.strip() for x in a.fail_on.split(",") if x.strip()]
    if set(fail_on) - set(CLOCKS):
        ap.error("--fail-on takes now, policy and quantum")
    if fail_on and a.format in ("sarif", "cbom"):
        ap.error("--fail-on works with --format text or json")
    look = stage = None
    try:
        if a.list:
            if "github.com/" in a.target and not os.path.exists(a.target):
                raise Fail("--list is for folders on this computer. For a GitHub link only the link is sent")
            root, names = collect(a.target)
            for n in names:
                print(clean(n))
            size = sum(os.path.getsize(os.path.join(root, n)) for n in names)
            print("%d file%s, %s bytes. Nothing was sent." % (len(names), "" if len(names) == 1 else "s", format(size, ",")), file=sys.stderr)
            return 0
        # the lock is drawn only when the result itself goes to this terminal
        look = Look(sys.stdout, a.no_color or bool(a.output) or a.format != "text")
        if "github.com/" in a.target and not os.path.exists(a.target):
            if a.format in ("sarif", "cbom"):
                raise Fail("clone the repository first to get " + a.format)
            name = a.target.split("github.com/", 1)[1].strip("/")
            stage = Stage(look, "Reading " + clean(name), "The scan service fetches it from GitHub", a.no_animation)
            with stage:
                rep = post(a.api_url, "/github", json.dumps({"url": a.target}).encode(), "application/json", a.api_key)
            rep = rep.get("rep", rep)
        else:
            root, names = collect(a.target)
            if not names:
                raise Fail("no Python, Java or JavaScript files here")
            if len(names) > MAX_FILES:
                raise Fail("%d files is over the limit of %d for 1 scan, point cryptorot at a smaller folder" % (len(names), MAX_FILES))
            name = os.path.basename(os.path.abspath(a.target))
            q = urllib.parse.urlencode({"format": "json" if a.format == "text" else a.format, "name": name})
            body = pack(root, names)
            stage = Stage(look, "Reading %s file%s in %s" % (format(len(names), ","), "" if len(names) == 1 else "s", clean(name)),
                          "%s deletes your code when the scan ends" % urllib.parse.urlparse(a.api_url).netloc, a.no_animation)
            with stage:
                rep = post(a.api_url, "/ci?" + q, body, "application/gzip", a.api_key)
        out = open(a.output, "w", encoding="utf-8") if a.output else sys.stdout
        try:
            if a.format == "text":
                show(rep, a.tests, Look(out, True) if a.output else look, name, stage)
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
        print(file=sys.stderr)
        return 130
    finally:
        if stage:
            stage.done()
    if fail_on and any(f.get("clock") in fail_on and (a.tests or f.get("scope") == "source") for f in rep.get("findings", [])):
        return 1
    return 0
