"""Download the newest Forge build of each listed Modrinth project, with required dependencies.

Usage: fetch_mods.py <list.txt> <minecraft version> <loader> <mods dir>
"""
import hashlib, json, pathlib, sys, urllib.error, urllib.parse, urllib.request

API = "https://api.modrinth.com/v2"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "modpack-compat-test/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def main():
    listing, mc, loader, out = sys.argv[1:]
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    lines = (l.split("#")[0].strip() for l in open(listing))
    queue = [(s, None) for s in lines if s]
    done, count = set(), 0
    while queue:
        project, version = queue.pop(0)
        try:
            info = json.loads(get(f"{API}/project/{project}"))
            if info["id"] in done:
                continue
            done.add(info["id"])
            if info["server_side"] == "unsupported":
                print("SKIP client only:", project)
                continue
            query = urllib.parse.urlencode(
                {"game_versions": json.dumps([mc]), "loaders": json.dumps([loader])})
            versions = json.loads(get(f"{API}/project/{info['id']}/version?{query}"))
            if not versions:
                print("SKIP no build:", project)
                continue
            pick = next((v for v in versions if v["id"] == version), None) or next(
                (v for v in versions if v["version_type"] == "release"), versions[0])
            f = next((f for f in pick["files"] if f["primary"]), pick["files"][0])
            data = get(f["url"])
            if hashlib.sha512(data).hexdigest() != f["hashes"]["sha512"]:
                raise ValueError("hash mismatch")
            (out / pathlib.PurePosixPath(f["filename"]).name).write_bytes(data)
            count += 1
            print("OK", info["slug"], f["filename"])
            for d in pick["dependencies"]:
                if d["dependency_type"] == "required" and d["project_id"]:
                    queue.append((d["project_id"], d["version_id"]))
        except (urllib.error.URLError, ValueError) as e:
            print("SKIP error:", project, e)
    print("TOTAL", count, "jars")


main()
