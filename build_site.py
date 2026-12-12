#!/usr/bin/env python3
"""Copy what the online site needs into scouting/deploy/site (the page and the team data, nothing else).

    python scouting/deploy/build_site.py

Leaves out the builder's working files (_cache, _aux), which hold nothing the page uses.
"""
import os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)                  # scouting/
OUT = os.path.join(HERE, "site")


# The landing page's third card (Dugout Playbook, at /playbook). scouting/index.html is copied here on every build,
# so the card is put back each time. Does nothing once the source page has the card itself.
PLAYBOOK_CARD = [
    (".home{display:grid;grid-template-columns:1fr 1fr;gap:20px;max-width:980px;",
     ".home{display:grid;grid-template-columns:repeat(3,1fr);gap:20px;max-width:1240px;"),
    (".homec:hover{border-color:var(--navy)}",
     "a.homec{text-decoration:none}.homec:hover{border-color:var(--navy)}"),
    ("@media (max-width:700px){.home{grid-template-columns:1fr;margin-top:16px}",
     "@media (max-width:900px){.home{grid-template-columns:1fr;margin-top:16px}"),
    ("""+(t?" for "+esc(t.n):"")+"</span></button></div>";""",
     """+(t?" for "+esc(t.n):"")+"</span></button>"
    +'<a class="homec" href="/playbook/"><span class="homen">Dugout Playbook</span><span class="homed">Know your job before the ball is hit.</span><span class="homel">Cutoffs, double cuts, bunt coverages, 1st and 3rds, pickoffs, signs and game-speed reads, with a quiz on each</span></a></div>';"""),
]


def add_playbook_card(path):
    with open(path, encoding="utf-8", newline="") as fh:
        page = fh.read()
    if 'href="/playbook/"' in page:
        return
    if any(page.count(old) != 1 for old, _ in PLAYBOOK_CARD):
        print("NOTE: the landing page has changed, so the Dugout Playbook card was not added. "
              "The playbook is still at /playbook.")
        return
    for old, new in PLAYBOOK_CARD:
        page = page.replace(old, new)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(page)


def main():
    if not os.path.exists(os.path.join(SRC, "data", "index.js")):
        sys.exit("No scouting data found. Run  python scouting/build_scouting_data.py  first.")
    os.makedirs(os.path.join(OUT, "data", "t"), exist_ok=True)
    shutil.copy2(os.path.join(SRC, "index.html"), os.path.join(OUT, "index.html"))
    add_playbook_card(os.path.join(OUT, "index.html"))
    if os.path.exists(os.path.join(SRC, "playbook", "index.html")):      # Dugout Playbook page, at /playbook/
        os.makedirs(os.path.join(OUT, "playbook"), exist_ok=True)
        shutil.copy2(os.path.join(SRC, "playbook", "index.html"), os.path.join(OUT, "playbook", "index.html"))
    if os.path.exists(os.path.join(SRC, "sw.js")):          # keeps opened pages usable with no signal
        shutil.copy2(os.path.join(SRC, "sw.js"), os.path.join(OUT, "sw.js"))
    shutil.copy2(os.path.join(SRC, "data", "index.js"), os.path.join(OUT, "data", "index.js"))
    if os.path.exists(os.path.join(SRC, "data", "transfers.js")):      # confirmed transfers (optional)
        shutil.copy2(os.path.join(SRC, "data", "transfers.js"), os.path.join(OUT, "data", "transfers.js"))
    src_t = os.path.join(SRC, "data", "t")
    want = {f for f in os.listdir(src_t) if f.endswith(".js")}
    n = b = 0
    for f in sorted(want):
        s, d = os.path.join(src_t, f), os.path.join(OUT, "data", "t", f)
        if not os.path.exists(d) or os.path.getmtime(s) > os.path.getmtime(d) or os.path.getsize(s) != os.path.getsize(d):
            shutil.copy2(s, d)
            n += 1
        b += os.path.getsize(s)
    stale = [f for f in os.listdir(os.path.join(OUT, "data", "t")) if f not in want]
    for f in stale:                          # a team file that no longer exists upstream
        try:
            os.remove(os.path.join(OUT, "data", "t", f))
        except OSError:
            pass
    with open(os.path.join(OUT, "_headers"), "w", encoding="utf-8") as fh:
        fh.write("/*\n  X-Frame-Options: DENY\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: no-referrer\n"
                 "/sw.js\n  Cache-Control: no-cache\n")
    print("site ready: %d team files (%d copied this time), %.0f MB, in %s" % (len(want), n, b / 1e6, OUT))


if __name__ == "__main__":
    main()
