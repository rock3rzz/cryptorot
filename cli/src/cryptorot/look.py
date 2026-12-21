"""How cryptorot looks in a terminal: the lock, the rust strip while it waits and the result by year. No dependencies."""
import os
import shutil
import sys
import textwrap
import threading
import time

GREEN, LIGHT, DARK = (43, 138, 111), (95, 181, 154), (23, 82, 63)
AMBER, RUST, EMBER, HOLE = (217, 155, 54), (220, 79, 28), (255, 122, 74), (11, 31, 26)
PX = {"g": GREEN, "t": LIGHT, "s": DARK, "a": AMBER, "r": RUST, "e": EMBER, "k": HOLE}
OPEN = ["...gggg......", "..gg..gg.....", "..gg..gg.....", "..gg.........", ".tttttttttt..", ".ggggggggggs.", ".ggggkkggggs.",
        ".ggggkkgggga.", ".ggggkkgggar.", ".ggggggggare.", ".gggggggar...", ".ggggggar..r.", "..........e..", "............."]
SHUT = [".............", "...gggg......", "..gg..gg.....", "..gg..gg.....", ".tttttttttt..", ".ggggggggggs.", ".ggggkkggggs.",
        ".ggggkkggggs.", ".ggggkkggggs.", ".ggggggggggs.", ".ggggggggggs.", ".ggggggggggs.", ".............", "............."]


def windows_colour():
    """Older Windows consoles need colour codes switched on."""
    if os.name != "nt":
        return True
    try:
        import ctypes
        k = ctypes.windll.kernel32
        ok = False
        for n in (-11, -12):
            h, m = k.GetStdHandle(n), ctypes.c_ulong()
            if k.GetConsoleMode(h, ctypes.byref(m)):
                ok = bool(k.SetConsoleMode(h, m.value | 4)) or ok
        return ok
    except Exception:
        return False


class Look:
    def __init__(self, stream, plain=False):
        self.out = stream
        tty = hasattr(stream, "isatty") and stream.isatty()
        self.colour = bool(tty and not plain and "NO_COLOR" not in os.environ and os.environ.get("TERM") != "dumb" and windows_colour())
        try:
            "\u25a0\u2580".encode(getattr(stream, "encoding", None) or "ascii")
            self.blocks = True
        except (UnicodeError, LookupError):
            self.blocks = False
        self.true = os.environ.get("COLORTERM", "").lower() in ("truecolor", "24bit") or "WT_SESSION" in os.environ or os.environ.get("TERM_PROGRAM") in ("vscode", "iTerm.app", "WezTerm", "ghostty")
        self.width = max(48, min(100, shutil.get_terminal_size((90, 24)).columns)) if tty else 90
        self.cube = "\u25a0" if self.blocks else "#"

    def rgb(self, c, back=False):
        if self.true:
            return "%d;2;%d;%d;%d" % ((48 if back else 38,) + c)
        q = [0 if v < 48 else 1 if v < 115 else (v - 35) // 40 for v in c]
        return "%d;5;%d" % (48 if back else 38, 16 + 36 * q[0] + 6 * q[1] + q[2])

    def paint(self, s, c=None, bold=False, dim=False):
        if not self.colour:
            return s
        codes = (["1"] if bold else []) + (["2"] if dim else []) + ([self.rgb(c)] if c else [])
        return "\033[%sm%s\033[0m" % (";".join(codes), s) if codes else s

    def lock(self, art):
        """2 pixels per character: the upper one is the letter colour, the lower one the background."""
        grid = [[PX.get(c) if isinstance(c, str) else c for c in row] for row in art]
        rows = []
        for i in range(0, len(grid), 2):
            line = ""
            for a, b in zip(grid[i], grid[i + 1]):
                if a is None and b is None:
                    line += " "
                elif a is None:
                    line += "\033[%sm\u2584\033[0m" % self.rgb(b)
                elif b is None:
                    line += "\033[%sm\u2580\033[0m" % self.rgb(a)
                else:
                    line += "\033[%s;%sm\u2580\033[0m" % (self.rgb(a), self.rgb(b, True))
            rows.append(line)
        return rows

    @property
    def draws(self):
        return self.colour and self.blocks and self.width >= 60

    def beside(self, art, lines):
        """The lock with a few lines of text to its right."""
        rows = self.lock(art)
        side = [""] * ((len(rows) - len(lines)) // 2) + lines
        return ["  " + a + "   " + (side[i] if i < len(side) else "") for i, a in enumerate(rows)]

    def head(self, lines, clean):
        print(file=self.out)
        for x in (self.beside(SHUT if clean else OPEN, lines) if self.draws else ["  " + x if x else "" for x in lines]):
            print(x, file=self.out)
        print(file=self.out)

    def wrap(self, text, indent):
        for x in textwrap.wrap(text, self.width - indent - 2, break_long_words=False, break_on_hyphens=False):
            print(" " * indent + x, file=self.out)


def mix(c, k):
    return tuple(int(v + (255 - v) * k) for v in c)


def swept(at, strength=.6):
    """The closed lock with a band of light across row `at`."""
    out = []
    for y, row in enumerate(SHUT):
        k = max(0, 1 - abs(y - at) / 2.2) * strength
        out.append([mix(PX[c], k) if c in PX else None for c in row])
    return out


LOOSE = [(11, 11, RUST), (10, 12, EMBER)]


def breaking(p):
    """0 is the closed lock, 1 the open one. Rust spreads from the corner, the shackle springs, the loose cubes fall."""
    if p >= 1:
        return OPEN
    out = [[None] * 13 for _ in range(14)]
    for y in range(14):
        src = OPEN if p > .62 else SHUT
        for x in range(13):
            if y < 4:
                out[y][x] = PX.get(src[y][x])
            elif x < 11 or y < 11:
                far = (11 - x) + (11 - y)
                out[y][x] = PX.get((OPEN if far <= p / .6 * 7 and (x, y) != (10, 12) else SHUT)[y][x])
    for i, (tx, ty, c) in enumerate(LOOSE):
        q = min(1, max(0, (p - .35 - i * .12) / .5))
        if q > 0:
            x, y = int(round(9 + (tx - 9) * q + q * (1 - q) * 3)), int(round(8 + (ty - 8) * q * q))
            if 0 <= x < 13 and 0 <= y < 14:
                out[y][x] = c
    return out


def noise(x, y, k=0):
    """The same speckle for the same cube every time, 0 to 1."""
    h = (x * 374761393 + y * 668265263 + k * 2147483647) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    return ((h ^ (h >> 16)) & 1023) / 1023.0


class BigLock:
    """The lock at twice the size, 36 by 32 cubes, with rust that spreads and cubes that fall and pile up."""
    W, H, FLOOR, AIR = 36, 32, 28, 2  # AIR: free rows above, for the open shackle

    def __init__(self):
        self.t, self.rust, self.lift = 0, 0.0, 0.0
        self.falling, self.gone, self.pile = [], set(), {}
        self.body = {}
        for y in range(12, 28):
            for x in range(1, 27):
                if x <= 22:
                    hole = (x - 11.5) ** 2 + (y - 17.6) ** 2 < 7.2 or (10 <= x <= 13 and 18 <= y <= 23)
                    self.body[x, y] = "k" if hole else "g"
                elif y - 12 >= -(x - 22) and y <= 27 - (x - 22) // 2:
                    self.body[x, y] = "s"
        for y, a, b in ((11, 2, 24), (10, 4, 26)):
            for x in range(a, b + 1):
                self.body[x, y] = "t"
        for x in range(23, 27):
            for y in range(12 - (x - 21) // 2, 12):
                self.body[x, y] = "s"
        self.ring = []
        for y in range(-2, 11):
            for x in range(4, 24):
                d = ((x - 13.5) ** 2 + (min(y, 6.0) - 6.0) ** 2) ** .5
                if 5.2 <= d <= 8.4:
                    self.ring.append((x, y, "s" if x > 19 else "g"))

    def colour(self, x, y, base, light=None):
        n = noise(x, y)
        if base == "k":
            c = HOLE
        else:
            c = {"g": GREEN, "t": LIGHT, "s": DARK}[base]
            c = tuple(int(v * (.88 + .2 * n)) for v in c)
        if base != "k":
            age = self.age(x, y)
            shade = .62 if base == "s" else 1.12 if base == "t" else 1
            if age > 5:
                c = tuple(min(255, int(v * (.78 + .34 * n) * shade)) for v in RUST)
            elif age > 1.2:
                c = tuple(min(255, int(v * (.84 + .24 * n) * shade)) for v in AMBER)
        if light is not None:
            c = mix(c, max(0, 1 - abs(y - light) / 3.2) * .55)
        return c

    def age(self, x, y):
        return self.rust - ((26 - x) * .9 + (27 - y) * 1.0) + (noise(x // 2, y // 2, 1) - .5) * 9 + (noise(x, y, 2) - .5) * 4

    def step(self, rust, lift):
        """Moves 1 frame on: more rust, a shackle that lifts, cubes that let go and fall."""
        self.t += 1
        self.rust, self.lift = rust, lift
        for (x, y), b in self.body.items():
            if (x, y) not in self.gone and self.age(x, y) > 15.5:
                self.gone.add((x, y))
                self.falling.append([float(x), float(y), (noise(x, y, 3) - .2) * .85, -noise(x, y, 4) * .7, self.colour(x, y, b)])
        still = []
        for f in self.falling:
            f[0] += f[2]
            f[1] += f[3]
            f[3] += .16
            col = max(0, min(self.W - 1, int(round(f[0]))))
            for near in (col, col + 1, col - 1):  # a cube rolls to the lower neighbour before it rests
                if 0 <= near < self.W and len(self.pile.get(near, ())) < len(self.pile.get(col, ())) - 1:
                    col = near
            top = self.FLOOR - len(self.pile.get(col, ()))
            if f[1] >= top:
                self.pile.setdefault(col, []).append(f[4])
            else:
                still.append(f)
        self.falling = still

    def grid(self, light=None):
        g = [[None] * self.W for _ in range(self.H)]

        def put(x, y, c):
            if 0 <= x < self.W and 0 <= y + self.AIR < self.H:
                g[y + self.AIR][x] = c
        for x, y, b in self.ring:
            yy = int(round(y + 3 - 3 * self.lift))
            if yy < 10 and not (self.lift > .3 and x > 13 and y > 7):
                put(x, yy, self.colour(x, max(yy, 0), b, light))
            elif yy < 12 and x < 13:
                put(x, yy, self.colour(x, yy, b, light))
        for (x, y), b in self.body.items():
            if (x, y) not in self.gone:
                put(x, y, self.colour(x, y, b, light))
        for x, cubes in self.pile.items():
            for i, c in enumerate(cubes[:12]):
                put(x, self.FLOOR - i, c)
        for x, y, _, _, c in self.falling:
            put(int(round(x)), int(round(y)), c)
        return g


class Stage:
    """The moving part. While the scan runs a light sweeps the lock, then the lock breaks open or holds.
    When the terminal cannot show it, or the output goes to a file, there is only 1 plain line on stderr."""

    def __init__(self, look, text, note, still=False):
        self.look, self.text, self.note = look, text, note
        rows = shutil.get_terminal_size((90, 24)).lines
        self.live = bool(look.draws and rows >= 12 and not still and "CI" not in os.environ)
        self.big = BigLock() if self.live and rows >= 26 and look.width >= 84 else None
        self.stop, self.up = threading.Event(), 0

    def put(self, rows):
        o = self.look.out
        # 2026 asks the terminal to show the frame in 1 go, so it never flickers. Others ignore it.
        o.write("\033[?2026h" + ("\033[%dA" % self.up if self.up else "") + "".join("\r" + r + "\033[K\n" for r in rows) + "\033[?2026l")
        o.flush()
        self.up = len(rows)

    def strip(self, n):
        k, out = self.look, []
        for i in range(24):
            age = (n * .5 - i) % 34
            c = GREEN if age < 11 else AMBER if age < 15 else RUST if age < 27 else None
            out.append(k.paint(k.cube, c) if c else k.paint("\u00b7", dim=True))
        return "".join(out)

    def scanning(self):
        n, P = 0, self.look.paint
        room = self.look.width - (44 if self.big else 20)
        while not self.stop.is_set():
            art = self.big.grid(abs((n * .8) % 72 - 36) - 3) if self.big else swept(2 + abs((n * .42) % 24 - 12) if n else 0)
            self.put(self.look.beside(art, [P("Crypto", bold=True) + P("Rot", EMBER, bold=True), P(self.text[:room], bold=True), P(self.note[:room], dim=True), "", self.strip(n)]))
            n += 1
            self.stop.wait(.06)

    def __enter__(self):
        if self.live:
            self.look.out.write("\n\033[?25l")
            self.t = threading.Thread(target=self.scanning, daemon=True)
            self.t.start()
        else:
            print("%s. %s" % (self.text, self.note), file=sys.stderr)
        return self

    def __exit__(self, kind, *a):
        if self.live:
            self.stop.set()
            self.t.join()
            if kind:  # the scan failed: clear the lock and give the cursor back
                self.look.out.write("\033[%dA\033[J\033[1A\033[?25h" % self.up)
                self.look.out.flush()

    def finish(self, lines, clean, share=0.0):
        """lines(k) gives the text with its numbers counted up to the share k. share, 0 to 1, is how much of the lock rots."""
        if not self.live:
            return self.look.head(lines(1), clean)
        ease = lambda k: 1 - (1 - k) ** 3
        if self.big:
            b, N = self.big, 26 if clean else 60
            for i in range(N + 1):
                k = i / N
                if clean:
                    art = b.grid(30 - 36 * k if i < N else None)
                else:
                    spring = max(0, (k - .42) / .1)
                    lift = min(1, spring) + (.35 * (1 - (spring - 1) / 2) if 1 < spring < 3 and int(spring * 3) % 2 else 0)
                    b.step((17 + 17 * share) * min(1, k / .72), lift)
                    art = b.grid()
                self.put(self.look.beside(art, lines(ease(min(1, k / .8)))))
                time.sleep(.034)
            while b.falling:
                b.step(b.rust, 1)
                self.put(self.look.beside(b.grid(), lines(1)))
                time.sleep(.034)
        else:
            N = 16 if clean else 26
            for i in range(N + 1):
                k = i / N
                art = (swept(12 - 14 * k, .85) if i < N else SHUT) if clean else breaking(k)
                self.put(self.look.beside(art, lines(ease(k))))
                time.sleep(.042)
        self.look.out.write("\n")

    def say(self, text=""):
        """1 line of the result. In a live terminal the lines arrive one after the other."""
        print(text, file=self.look.out)
        if self.live and self.said < 60:
            self.said += 1
            self.look.out.flush()
            time.sleep(.012)

    said = 0

    def bar(self, start, cubes, end):
        o = self.look.out
        if self.live:
            o.write(start)
            for c in cubes:
                o.write(c)
                o.flush()
                time.sleep(min(.06, .5 / len(cubes)))
            o.write(end + "\n")
        else:
            o.write(start + "".join(cubes) + end + "\n")

    def done(self):
        if self.live:
            self.look.out.write("\033[?25h")
            self.look.out.flush()
