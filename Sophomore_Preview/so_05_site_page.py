"""Sophomore preview, step 5: build the Prospect Actuary page /sophomores-2028/ (static, no weekly refresh).
usage: python3 -I so_05_site_page.py /path/to/prospect-actuary
Composes site/sophomores_2028_head.html + site/sophomores_2028_body.html and inlines out/so_2028_site.json."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); site_root = sys.argv[1]
head = open(os.path.join(HERE, "site", "sophomores_2028_head.html")).read()
body = open(os.path.join(HERE, "site", "sophomores_2028_body.html")).read()
data = json.load(open(os.path.join(HERE, "out", "so_2028_site.json")))
js = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")
assert body.count("/*DATA*/null") == 1
os.makedirs(os.path.join(site_root, "sophomores-2028"), exist_ok=True)
with open(os.path.join(site_root, "sophomores-2028", "index.html"), "w") as f: f.write(head + body.replace("/*DATA*/null", js))
print("written", os.path.join(site_root, "sophomores-2028", "index.html"))
