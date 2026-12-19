"""Download every plugin listed in the WordPress.org plugin directory.

Uses the public plugins API with browse=new, which returns all listed plugins
(browse=popular leaves some out). Plugins added while the download runs push
the list down, which can only cause duplicates, and those are removed by slug.
Writes data/plugins.json and data/wporg-plugins-<date>.csv. Standard library only.

Usage: python3 scripts/fetch.py [outdir]
"""
import csv, datetime, json, re, sys, time, urllib.parse, urllib.request

API = "https://api.wordpress.org/plugins/info/1.2/"
OFF = ["description", "sections", "short_description", "icons", "banners", "screenshots",
       "download_link", "donate_link", "homepage", "contributors", "versions", "compatibility"]
KEEP = ["slug", "name", "version", "author_profile", "requires", "tested", "requires_php",
        "requires_plugins", "rating", "num_ratings", "support_threads", "support_threads_resolved",
        "active_installs", "downloaded", "last_updated", "added", "tags"]
OUT = sys.argv[1] if len(sys.argv) > 1 else "data"


def page(n, tries=5):
    q = {"action": "query_plugins", "request[browse]": "new", "request[per_page]": 250, "request[page]": n}
    q.update({f"request[fields][{f}]": 0 for f in OFF})
    url = API + "?" + urllib.parse.urlencode(q)
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "plugin-directory-study/1.0"})
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.load(r)
        except Exception as e:  # network hiccup or 5xx: back off and retry
            print(f"page {n} try {i + 1}: {e}", flush=True)
            time.sleep(5 * (i + 1))
    raise SystemExit(f"page {n} failed")


def main():
    first = page(1)
    pages, listed = first["info"]["pages"], first["info"]["results"]
    plugins = {p["slug"]: p for p in first["plugins"]}
    for n in range(2, pages + 1):
        plugins.update({p["slug"]: p for p in page(n)["plugins"]})
        if n % 25 == 0:
            print(f"page {n}/{pages}, {len(plugins)} plugins", flush=True)
        time.sleep(0.3)
    rows = [{k: p.get(k) for k in KEEP} for p in plugins.values()]
    day = datetime.date.today().isoformat()
    json.dump({"date": day, "listed": listed, "plugins": rows}, open(f"{OUT}/plugins.json", "w"))
    with open(f"{OUT}/wporg-plugins-{day}.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["slug", "name", "version", "author", "active_installs", "downloaded", "last_updated",
                    "added", "requires_wp", "tested_wp", "requires_php", "requires_plugins",
                    "num_ratings", "rating", "support_threads", "support_threads_resolved", "tags"])
        for p in sorted(rows, key=lambda p: p["slug"]):
            author = re.sub(r"^https?://profiles\.wordpress\.org/|/$", "", p["author_profile"] or "")
            lu = p["last_updated"] or ""
            try:
                lu = datetime.datetime.strptime(lu.split(" ")[0], "%Y-%m-%d").date().isoformat()
            except ValueError:
                lu = lu[:10]
            w.writerow([p["slug"], p["name"], p["version"], author, p["active_installs"] or 0,
                        p["downloaded"] or 0, lu, p["added"] or "", p["requires"] or "",
                        p["tested"] or "", p["requires_php"] or "",
                        " ".join(p["requires_plugins"] or []), p["num_ratings"] or 0,
                        p["rating"] or "", p["support_threads"] or 0,
                        p["support_threads_resolved"] or 0, " ".join(sorted((p["tags"] or {}).keys()))])
    print(f"listed {listed}, downloaded {len(rows)}")


if __name__ == "__main__":
    main()
