"""Make a local shortlisting page from a saved library response. No network during generation."""
import argparse
import html
import json
from pathlib import Path
from urllib.parse import urlparse


def gallery(rows, label):
    def esc(value):
        return html.escape(str(value), quote=True)

    cards = []
    for row in rows:
        number = row["action_id"]
        url = row.get("preview_url") or ""
        parsed = urlparse(url)
        preview = "Preview unavailable"
        if parsed.scheme == "https" and parsed.hostname == "cdn.meshy.ai":
            preview = f'<button data-src="{esc(url)}">Load preview</button>'
        title = esc(row.get("name") or row["key"])
        detail = " / ".join(esc(row.get(key) or "—") for key in ["rig_type","category","sub_category"])
        cards.append(f'<article><div>{preview}</div><h2>{title}</h2><p>{detail}</p>'
                     f'<small>#{esc(number)} · {esc(row["key"])}</small></article>')
    return """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Motion shortlist</title><style>
body{background:#101820;color:#ebf4f4;font:16px system-ui;max-width:1120px;margin:auto;padding:20px}
h1{margin-bottom:4px}h2{font-size:18px}p,small{color:#b6c8d6}
input,button{background:#ffe192;color:#13212d;border:none;border-radius:8px;padding:12px;font:inherit}
input{background:#eff7fa;width:min(88%,440px)}button{cursor:pointer}
main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(270px,100%),1fr));gap:16px;margin-top:22px}
article{background:#1b2b39;border-radius:14px;padding:18px;overflow-wrap:anywhere}
article div{display:grid;place-items:center;height:220px;background:#10212e;border-radius:10px}
img{max-width:100%;max-height:220px}
</style><h1>Motion shortlist</h1><p>""" + esc(label) + " · " + str(len(rows)) + """ actions</p>
<p>Choose Load preview to request that GIF from Meshy's CDN. Compare contact, free hand, clearance and final pose.</p>
<input aria-label="Filter motions" placeholder="Search ID, action or category"><main>""" + "".join(cards) + """</main>
<script>
document.querySelector("input").oninput = e => {
  const words = e.target.value.toLowerCase().trim().split(/\\s+/);
  for (const card of document.querySelectorAll("article"))
    card.hidden = !words.every(w => card.textContent.toLowerCase().includes(w));
};
for(const button of document.querySelectorAll("button")) button.onclick = () => {
  const image = new Image();
  image.alt = button.closest("article").querySelector("h2").textContent;
  image.referrerPolicy = "no-referrer";
  image.onerror = () => image.replaceWith("Preview failed. Check the current library.");
  image.src = button.dataset.src;
  button.replaceWith(image);
};
</script></html>"""


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("catalog",type=Path)
    cli.add_argument("destination",type=Path)
    args = cli.parse_args()
    title = "Offline sample" if args.catalog.name == "waves.json" else args.catalog.name
    result = gallery(json.loads(args.catalog.read_text(encoding="utf-8")),title)
    with args.destination.open("x", encoding="utf-8") as file:
        file.write(result)
