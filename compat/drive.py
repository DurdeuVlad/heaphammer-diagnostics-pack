"""Drive a running modded server over RCON: load all own content, then leak tests.

Usage: drive.py <own jars dir> <server dir> <server java pid>
"""
import glob, json, os, re, socket, struct, subprocess, sys, time, zipfile

OWN, SRV, PID = sys.argv[1:]
NAMESPACES = ("create_contour", "dwurdysharks")
sys.stdout.reconfigure(line_buffering=True)


class Rcon:
    def __init__(self):
        self.s = socket.create_connection(("127.0.0.1", 25575), timeout=900)
        self.call(3, "test")

    def read(self, n):
        b = b""
        while len(b) < n:
            c = self.s.recv(n - len(b))
            if not c:
                raise EOFError("server closed RCON")
            b += c
        return b

    def call(self, kind, text):
        body = struct.pack("<ii", 1, kind) + text.encode() + b"\0\0"
        self.s.sendall(struct.pack("<i", len(body)) + body)
        n = struct.unpack("<i", self.read(4))[0]
        return self.read(n)[8:-2].decode("utf8", "replace")

    def __call__(self, cmd):
        return self.call(2, cmd)


rc = Rcon()


def census(tag):
    subprocess.run(["jcmd", PID, "GC.run"], capture_output=True)
    time.sleep(3)
    t = subprocess.run(["jcmd", PID, "GC.class_histogram"], capture_output=True, text=True).stdout
    count = lambda c: (re.search(r"(\d+)\s+\d+\s+" + re.escape(c) + r"[ \n]", t) or [0, "0"])[1]
    total = re.search(r"Total\s+\d+\s+(\d+)", t)
    print(f"CENSUS {tag}: {int(total[1]) // 10**6 if total else '?'} MB,",
          "alive", re.sub(r"\D+", " ", rc("execute if entity @e")).strip() or "0",
          "Brain", count("net.minecraft.world.entity.ai.Brain"),
          "LevelChunk", count("net.minecraft.world.level.chunk.LevelChunk"),
          "ServerPlayer", count("net.minecraft.server.level.ServerPlayer"))
    rows = {}
    for n, size, cls in re.findall(r"^\s*\d+:\s+(\d+)\s+(\d+)\s+(\S+)", t, re.M):
        cls = re.sub(r"0x[0-9a-f]+", "", cls)
        old = rows.get(cls, (0, 0))
        rows[cls] = (old[0] + int(n), old[1] + int(size))
    return rows


def growth(before, after, logins):
    """Name what a login test left behind: the biggest growth, and every class that grew once or a few times per login."""
    diff = {c: (v[0] - before.get(c, (0, 0))[0], v[1] - before.get(c, (0, 0))[1]) for c, v in after.items()}
    for c, (n, size) in sorted(diff.items(), key=lambda e: -e[1][1])[:25]:
        print(f"GREW {size / 1e6:8.2f} MB {n:+9d} {c}")
    plain = ("java.", "jdk.", "[", "sun.", "it.unimi", "com.google")
    steady = [(n, c) for c, (n, _) in diff.items() if not c.startswith(plain) and n >= logins * 0.8]
    for n, c in sorted(steady, key=lambda e: abs(e[0] - logins))[:40]:
        print(f"PER LOGIN {n / logins:7.2f} {c}")


def content():
    blocks, items, mobs = [], [], set()
    for path in glob.glob(OWN + "/*.jar"):
        z = zipfile.ZipFile(path)
        names = z.namelist()
        for ns in NAMESPACES:
            for n in names:
                if m := re.fullmatch(rf"assets/{ns}/blockstates/([a-z0-9_]+)\.json", n):
                    blocks.append(f"{ns}:{m[1]}")
                if m := re.fullmatch(rf"assets/{ns}/models/item/([a-z0-9_]+)\.json", n):
                    items.append(f"{ns}:{m[1]}")
            lang = f"assets/{ns}/lang/en_us.json"
            if lang in names:
                for k in json.loads(z.read(lang).decode("utf-8-sig")):
                    if m := re.fullmatch(rf"entity\.{ns}\.([a-z0-9_]+)", k):
                        mobs.add(f"{ns}:{m[1]}")
    print("CONTENT", len(blocks), "blocks", len(items), "items", len(mobs), "entities")
    rc("forceload add 0 0 64 64")
    time.sleep(10)
    rc("fill 0 199 0 63 199 63 stone")
    rc("setblock 60 200 60 chest")
    checks = [(b, f"setblock {2 * (i % 28)} 200 {2 * (i // 28)} {b}", "Changed") for i, b in enumerate(blocks)]
    checks += [(i, f"item replace block 60 200 60 container.0 with {i}", "Replaced") for i in items]
    checks += [(e, f"summon {e} {3 * (i % 18)} 206 {3 * (i // 18)}", "Summoned") for i, e in enumerate(sorted(mobs))]
    bad = 0
    for name, cmd, want in checks:
        r = rc(cmd)
        if want not in r:
            bad += 1
            print("BAD", name, r[:160])
    print("CONTENT failures:", bad)
    time.sleep(15)
    rc("kill @e[type=!player]")
    rc("forceload remove all")


def experiment(cmd):
    print("RUN", cmd, "->", rc("hh " + cmd)[:200].replace("\n", " "))
    time.sleep(5)
    limit = time.time() + 900
    while "No experiment" not in rc("hh status"):
        if time.time() > limit:
            print("TIMEOUT", rc("hh status"))
            return
        time.sleep(5)
    time.sleep(6)  # the report is written in the background after the run leaves the status list
    reports = glob.glob(SRV + "/heaphammer/reports/*.json")
    if reports:
        d = json.load(open(max(reports, key=os.path.getmtime)))
        print("RESULT", d.get("status"), d.get("detection", {}).get("rationale"))
        for warning in d.get("warnings", [])[:4]:
            print("WARNING", str(warning)[:600])


for c in ("list", "forge tps", "gatehouse", "gatehouse status", "hh"):
    print("CMD", c, "->", rc(c)[:400].replace("\n", " | "))
content()
census("start")
# HeapHammer 1.3.0 picks trustworthy settings itself: 8 cycles, a full GC before each reading.
for name, cmd in {
    "chunks": "run chunks --center=300,300",
    "blockentities": "run blockentities --center=4800,4800",
    "entities": "run entities --center=4800,4800",
    # Three times the batch (the ceiling is 128): a real leak grows with it, warm-up does not.
    "entities, batch 120": "run entities --center=4800,4800 --batch=120",
}.items():
    experiment(cmd)
    census(name)
experiment("run players")
start = census("players")
experiment("run players --cohort=true --logins-per-cycle=5 --iterations=20")
growth(start, census("100 logins in groups"), 100)
print("CMD forge tps ->", rc("forge tps")[-120:])
