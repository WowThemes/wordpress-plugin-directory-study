"""Recompute every figure in the write-up from the CSV.

Usage: python3 scripts/analyse.py data/wporg-plugins-<date>.csv <snapshot date YYYY-MM-DD>

Notes on the fields (all from the WordPress.org plugins API):
- active_installs is rounded down by WordPress.org (10+, 100+ ... 10,000,000+), so totals are minimums.
- support_threads / support_threads_resolved count forum threads from the last two months only.
- tested_wp is the newest WordPress version the author says they tested with ("Tested up to").
- requires_plugins lists the plugin slugs a plugin declares as dependencies (WordPress 6.5+ header).
"""
import collections, csv, datetime, sys

path, snap = sys.argv[1], datetime.date.fromisoformat(sys.argv[2])
P = list(csv.DictReader(open(path, encoding="utf-8")))
N = len(P)


def ver(s):
    try:
        a = s.strip().split(".")
        return int(a[0]), int(a[1]) if len(a) > 1 and a[1] else 0
    except (ValueError, IndexError, AttributeError):
        return None


for p in P:
    try:
        p["age"] = (snap - datetime.date.fromisoformat(p["last_updated"])).days
    except ValueError:
        p["age"] = None
    p["installs"] = int(p["active_installs"] or 0)
    p["threads"] = int(p["support_threads"] or 0)
    p["resolved"] = int(p["support_threads_resolved"] or 0)
    p["deps"] = p["requires_plugins"].split()
    p["tagset"] = set(p["tags"].split())
    p["tested"] = ver(p["tested_wp"])
    p["php"] = ver(p["requires_php"])

pct = lambda n, d=N: f"{n:,} ({100 * n / d:.1f}%)" if d else f"{n:,} (n/a)"
out = []
say = lambda *a: out.append(" ".join(str(x) for x in a))

say("plugins", N, "snapshot", snap)
dated = [p for p in P if p["age"] is not None]
say("with a last-updated date", len(dated))

# 1. Maintenance
say("\n## Last updated")
bands = [("<=1y", -1, 365), ("1-2y", 365, 730), ("2-5y", 730, 1826), ("5-10y", 1826, 3652), (">10y", 3652, 10 ** 9)]
for name, lo, hi in bands:
    say("last updated", name, pct(sum(lo < p["age"] <= hi for p in dated)))
stale = [p for p in dated if p["age"] > 730]
total = sum(p["installs"] for p in P)
say("not updated in 2y", pct(len(stale)))
say("installs on plugins not updated in 2y", f"{sum(p['installs'] for p in stale):,}", "of", f"{total:,}",
    f"({100 * sum(p['installs'] for p in stale) / total:.1f}%)")
for floor in (1000, 10000, 100000):
    say(f"stale with {floor:,}+ installs", sum(p["installs"] >= floor for p in stale))
say("biggest stale plugins:")
for p in sorted(stale, key=lambda p: -p["installs"])[:15]:
    say(f"  {p['slug']} | {p['name']} | {p['installs']:,}+ | last updated {p['last_updated']}")

# 2. "Tested up to" against the current WordPress release
say("\n## Tested up to")
recent30 = [p for p in dated if p["age"] <= 30 and p["tested"]]
current = collections.Counter(p["tested"] for p in recent30).most_common(1)[0][0]
say("most common 'tested up to' among plugins updated in the last 30 days:", current)
tested = [p for p in P if p["tested"]]
for label, cond in [("tested with current major or newer", lambda v: v >= current),
                    ("one release behind", lambda v: v == (current[0], current[1] - 1) if current[1] else False),
                    ("tested below 6.0", lambda v: v < (6, 0)),
                    ("tested below 5.0", lambda v: v < (5, 0))]:
    say(label, pct(sum(cond(p["tested"]) for p in tested), len(tested)))
big = [p for p in tested if p["installs"] >= 10000]
say("plugins with 10k+ installs", len(big), "of which tested below 6.0:", sum(p["tested"] < (6, 0) for p in big))

# 3. Growth and the long tail
say("\n## Added per year (still listed)")
yr = collections.Counter(p["added"][:4] for p in P if p["added"])
zero_new = collections.Counter(p["added"][:4] for p in P if p["added"] and p["installs"] < 10)
for y in sorted(yr):
    if y >= "2015":
        say("added", y, yr[y], "with <10 installs:", f"{100 * zero_new[y] / yr[y]:.1f}%")
say("added in the last 30 days", sum(1 for p in P if p["added"] and (snap - datetime.date.fromisoformat(p["added"])).days <= 30))

say("\n## Concentration")
top = sorted(P, key=lambda p: -p["installs"])
say("total active installs (floor)", f"{total:,}")
for k in (10, 100, 1000):
    say(f"top {k} share", f"{100 * sum(p['installs'] for p in top[:k]) / total:.1f}%")
say("under 100 installs", pct(sum(p["installs"] < 100 for p in P)))
say("under 10 installs", pct(sum(p["installs"] < 10 for p in P)))
say("1M+ installs", sum(p["installs"] >= 1_000_000 for p in P))
say("no ratings", pct(sum(p["num_ratings"] in ("", "0") for p in P)))

# 4. Support forums (last two months)
say("\n## Support (threads in the last two months)")
with_threads = [p for p in P if p["threads"] > 0]
say("plugins with any thread", pct(len(with_threads)))
say("threads total", f"{sum(p['threads'] for p in P):,}", "resolved", f"{sum(p['resolved'] for p in P):,}")
say("plugins with threads but none resolved", pct(sum(p["resolved"] == 0 for p in with_threads), len(with_threads)))
say("plugins with threads, all resolved", pct(sum(p["resolved"] >= p["threads"] for p in with_threads), len(with_threads)))
for floor in (10000, 100000):
    b = [p for p in with_threads if p["installs"] >= floor]
    t, r = sum(p["threads"] for p in b), sum(p["resolved"] for p in b)
    say(f"{floor:,}+ installs: plugins {len(b)}, resolved share {100 * r / t:.1f}%" if t else f"{floor}+ none")

# 5. Declared PHP minimum among recently updated plugins
say("\n## Requires PHP (updated in the last 12 months)")
rec = [p for p in dated if p["age"] <= 365]
say("updated in last 12 months", len(rec))
decl = [p for p in rec if p["php"]]
say("declare any Requires PHP", pct(len(decl), len(rec)))
say("declare below 7.4", pct(sum(p["php"] < (7, 4) for p in decl), len(decl)))
say("declare 8.0+", pct(sum(p["php"] >= (8, 0) for p in decl), len(decl)))
say("declare 8.1+", pct(sum(p["php"] >= (8, 1) for p in decl), len(decl)))
say("most common", collections.Counter(p["requires_php"] for p in decl).most_common(5))

# 6. Dependencies and WooCommerce
say("\n## Dependencies")
dep = [p for p in P if p["deps"]]
say("declare any dependency (Requires Plugins)", pct(len(dep)))
say("most required:", collections.Counter(d for p in dep for d in p["deps"]).most_common(10))
woo_dep = [p for p in P if "woocommerce" in p["deps"]]
woo_tag = [p for p in P if "woocommerce" in p["tagset"]]
woo_any = [p for p in P if "woocommerce" in p["deps"] or "woocommerce" in p["tagset"]]
say("declare WooCommerce as a dependency", pct(len(woo_dep)))
say("tagged woocommerce", pct(len(woo_tag)))
say("WooCommerce-related (either)", pct(len(woo_any)))
wd = [p for p in woo_any if p["age"] is not None]
say("Woo-related not updated in 2y", pct(sum(p["age"] > 730 for p in wd), len(wd)))
say("Woo-related added per year:", sorted(collections.Counter(p["added"][:4] for p in woo_any if p["added"] >= "2019").items()))

# 7. Blocks and AI
say("\n## Tags")
blockish = {"block", "blocks", "gutenberg", "gutenberg-blocks", "block-editor"}
say("block-related tags", pct(sum(bool(p["tagset"] & blockish) for p in P)))
aiish = {"ai", "openai", "chatgpt", "gpt", "artificial-intelligence", "claude", "gemini", "llm"}
ai = [p for p in P if p["tagset"] & aiish]
say("AI-related tags", pct(len(ai)))
say("AI-related added per year:", sorted(collections.Counter(p["added"][:4] for p in ai if p["added"] >= "2020").items()))
say("top tags:", collections.Counter(t for p in P for t in p["tagset"]).most_common(25))

# 8. Authors
say("\n## Authors")
auth = collections.Counter(p["author"] for p in P if p["author"])
say("distinct author profiles", f"{len(auth):,}")
say("authors with one plugin", pct(sum(1 for c in auth.values() if c == 1), len(auth)))
say("most plugins:", auth.most_common(10))

print("\n".join(out))
