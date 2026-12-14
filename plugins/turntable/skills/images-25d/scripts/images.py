"""Plan one image at a time. No generation or uploads without --submit."""
import argparse
import base64
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import urllib.request
from urllib.error import URLError
from PIL import Image

BASE = "https://ai-gateway.vercel.sh/v1/"
# model, requested dimensions, maximum references for this adapter
PRESETS = {
    "draft": ("google/gemini-3.1-flash-image", None, 1),
    "iterate": ("openai/gpt-image-2.6-flare", "1024x1024", 1),
    "detail": ("openai/gpt-image-2.6-sunburst", "1024x1024", 1),
    "turnaround": ("bfl/flux-3.1-image", "1536x1536", 4),
    "landscape": ("openai/gpt-image-2", "1536x1024", 1),
    "illustration": ("recraft/recraft-v4.1-pro", None, 0),
    "edit": ("openai/gpt-image-2", "1024x1024", 1),
}
ASTRA = "gpt-6.3-astra"


def catalog():
    with urllib.request.urlopen(BASE+"models", timeout=30) as res:
        return {r["id"]:r for r in json.load(res)["data"] if r.get("type") == "image"
                or "image" in r.get("modalities", {}).get("output", [])
                or "image-generation" in r.get("tags", [])}


def inspect(data):
    with Image.open(io.BytesIO(data)) as im:
        if im.format not in ("JPEG","PNG","WEBP"):
            raise ValueError("Expected JPEG, PNG or WebP")
        mime, size = Image.MIME[im.format], im.size
        im.verify()
    return mime, size


def payload(preset, prompt, references):
    model, size, maximum = PRESETS[preset]
    if len(references) > maximum or (preset == "edit" and not references):
        raise ValueError(f"{preset} requires {'one reference' if preset=='edit' else f'at most {maximum} references'}")
    body = {"model":model, "prompt":prompt, "response_format":"b64_json"}
    if size:
        body["size"] = size
    if references:
        body["images"] = [{"image_url":"data:"+inspect(data)[0]+";base64,"+
                           base64.b64encode(data).decode("ascii")} for data in references]
    return "images/edits" if references else "images/generations", body


def gateway(route, body):
    token = os.environ.get("AI_GATEWAY_API_KEY") or os.environ.get("VERCEL_OIDC_TOKEN")
    if not token:
        raise ValueError("Set AI_GATEWAY_API_KEY or VERCEL_OIDC_TOKEN")
    if body["model"] not in catalog():
        raise ValueError("Model missing from current image catalog. Check models before submitting.")
    req = urllib.request.Request(BASE+route, data=json.dumps(body).encode(),
        headers={"Authorization":"Bearer "+token, "Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=300) as res:
        item = json.load(res)["data"][0]
    if not item.get("b64_json"):
        raise ValueError("No inline image. Inspect the provider run before retrying.")
    return base64.b64decode(item["b64_json"], validate=True)


def codex_command(folder, refs):
    cmd = ["codex","exec","--ephemeral","--sandbox","workspace-write","--skip-git-repo-check",
           "--model",ASTRA,"--cd",str(folder)]
    for ref in refs:
        cmd.extend(["--image",str(ref.resolve())])
    return cmd+["-"]


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("preset", choices=["models","astra",*PRESETS])
    cli.add_argument("--prompt",type=Path)
    cli.add_argument("--ref",action="append",default=[],type=Path)
    cli.add_argument("--out",type=Path,help="Fresh directory for one result")
    cli.add_argument("--submit",action="store_true",help="Run Codex or a billable Gateway request")
    a = cli.parse_args(argv)
    if a.preset == "models":
        live = catalog()
        print(json.dumps({key:{"id":model,"available":model in live,
                               "pricing":live.get(model,{}).get("pricing")}
                          for key,(model,_,_) in PRESETS.items()},indent=2))
        return
    if not a.prompt or not a.out or a.out.exists():
        cli.error("Supply --prompt FILE and --out NEW_DIRECTORY")
    prompt = a.prompt.read_text(encoding="utf-8-sig").strip()
    if not prompt:
        cli.error("Prompt is empty")
    refs = [f.read_bytes() for f in a.ref]
    for data in refs:
        inspect(data)
    folder = a.out.resolve()
    if a.preset == "astra":
        cmd = codex_command(folder,a.ref)
        print("Codex", ASTRA, "references",len(refs))
    else:
        route, body = payload(a.preset,prompt,refs)
        print(route,body["model"],body.get("size","provider default"),"references",len(refs))
    if not a.submit:
        print("Dry run. Nothing sent.")
        return
    if a.preset == "astra":
        if not shutil.which("codex"):
            raise ValueError("Install Codex CLI and authenticate first")
        folder.mkdir(parents=True)
        instruction = ("Use the built-in image generation tool for this one art request. "
                       "Save one real PNG as result.png in the working directory. "
                       "Do not change any other project files. If the tool is unavailable, stop.\n"+prompt)
        subprocess.run(cmd,input=instruction.encode(),check=True,timeout=600)
        target = folder/"result.png"
        if target.is_symlink() or not target.is_file():
            raise ValueError("No result.png. Check CLI tool availability and model access.")
        mime,size = inspect(target.read_bytes())
        if mime != "image/png":
            raise ValueError("Codex output wasn't a PNG")
    else:
        data = gateway(route,body)
        mime,size = inspect(data)
        folder.mkdir(parents=True)
        target = folder/("result."+mime.split("/")[1])
        with target.open("xb") as f:
            f.write(data)
    print(target,mime,size)


if __name__ == "__main__":
    try:
        main()
    except URLError as error:
        raise SystemExit(f"Gateway error {getattr(error,'code','network')}. Check usage before retrying.")
