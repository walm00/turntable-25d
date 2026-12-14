"""Optional Meshy v2 bridge. Never submit automatically or log signed asset URLs."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import time
import urllib.request
from urllib.error import URLError
from urllib.parse import urlparse
from PIL import Image


def task_id(value):
    if not re.fullmatch("[a-zA-Z0-9_-]+", value):
        raise ValueError("Expected a task ID")
    return value


def reference(file):
    path = Path(file)
    if path.stat().st_size > 20_000_000:
        raise ValueError("Keep each reference within 20 MB")
    with Image.open(path) as im:
        if im.format not in ("JPEG", "PNG", "WEBP") or min(im.size) < 32:
            raise ValueError("Expected a PNG, JPEG or WebP of at least 32x32")
        mime = Image.MIME[im.format]
        im.verify()
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def request(route, payload=None):
    key = os.environ.get("MESHY_API_KEY")
    if not key:
        raise ValueError("Set MESHY_API_KEY in the process environment")
    req = urllib.request.Request("https://api.meshy.ai/openapi/v2/"+route,
                                 data=json.dumps(payload).encode() if payload else None,
                                 headers={"Authorization": "Bearer "+key,
                                          "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=90) as result:
        return json.load(result)


def submit(route, payload, receipt=None):
    """Reserve a user-chosen local receipt before POST. Never replay an ambiguous request."""
    if receipt is None:
        return task_id(request(route, payload)["id"])
    fingerprint = hashlib.sha256(json.dumps([route, payload], sort_keys=True).encode()).hexdigest()
    record = {"route": route, "sha256": fingerprint, "status": "unconfirmed"}
    receipt.parent.mkdir(parents=True, exist_ok=True)
    try:
        with receipt.open("x", encoding="utf-8") as f:
            json.dump(record, f)
            f.flush()
            os.fsync(f.fileno())
    except FileExistsError:
        try:
            existing = json.loads(receipt.read_text(encoding="utf-8"))
        except ValueError:
            raise ValueError("Unreadable or busy receipt. Check provider records before retrying.") from None
        if existing.get("sha256") != fingerprint:
            raise ValueError("Receipt belongs to different inputs. Check the original job.")
        if existing.get("id"):
            return task_id(existing["id"])
        raise ValueError("Unconfirmed submission. Check the provider account before retrying.")
    identifier = task_id(request(route, payload)["id"])
    record.update(status="submitted", id=identifier)
    pending = receipt.with_name(receipt.name+".pending")
    try:
        with pending.open("x", encoding="utf-8") as f:
            json.dump(record, f)
            f.flush()
            os.fsync(f.fileno())
        pending.replace(receipt)
    except OSError:
        raise SystemExit(f"Created task {identifier}. Receipt update failed. Use get with this ID.") from None
    return identifier


def actions(rig, words="", category=None, source=None):
    rows = json.loads(source.read_text(encoding="utf-8")) if source else request("animations/library")
    terms = words.casefold().split()
    def matches(row):
        names = " ".join(row.get(k, "") for k in ("name", "key", "sub_category")).casefold()
        return (row["rig_type"] == rig and (not category or row["category"] == category)
                and all(term in names for term in terms))
    return [r for r in rows if matches(r)]


def poll(task, timeout):
    deadline = time.monotonic() + timeout
    while True:
        job = request("tasks/"+task)
        print(job["status"])
        if job["status"] in ("FAILED", "CANCELED", "CANCELLED", "EXPIRED"):
            raise SystemExit((job.get("task_error") or {}).get("code") or "Task failed")
        if job["status"] == "SUCCEEDED" or not timeout:
            return job
        if time.monotonic()+5 > deadline:
            raise SystemExit("Still pending. Resume with get and the same task ID.")
        time.sleep(5)


def options(a):
    if a.action == "model":
        if not 1 <= len(a.views) <= 4 or not 100 <= a.faces <= 300000:
            raise ValueError("Choose 1–4 views and 100–300000 target faces")
        payload = dict(image_urls=[reference(f) for f in a.views], ai_model=a.model,
                       should_remesh=True, topology="triangle", target_polycount=a.faces,
                       should_texture=not a.geometry_only)
        if not a.geometry_only:
            payload.update(texture_model="meshy-7", texture_resolution=a.texture, enable_pbr=a.pbr)
        return "multi-image-to-3d", payload
    if a.action == "rig":
        if a.type == "quadruped" and (a.skeleton or a.fingers):
            raise ValueError("Finger and skeleton options require a biped")
        payload = dict(input_task_id=a.id, animation_type=a.type)
        if a.height is not None:
            if not 0 < a.height < float("inf"):
                raise ValueError("Height must be positive in meters")
            payload["height_meters"] = a.height
        if a.skeleton:
            payload["skeleton_template"] = a.skeleton
        if a.fingers:
            payload["include_fingers"] = True
        return "rigging", payload
    payload = {"rig_task_id":a.id}
    if a.motion:
        if a.type != "biped":
            raise ValueError("Motion tasks require a biped")
        payload["motion_task_id"] = a.motion
    else:
        ids = a.actions
        if len(set(ids)) != len(ids) or len(ids)>10 or min(ids)<0:
            raise ValueError("Use 1–10 distinct nonnegative action IDs")
        if a.submit or a.catalog:
            allowed = {r["action_id"] for r in actions(a.type, source=None if a.submit else a.catalog)}
            if not set(ids) <= allowed:
                raise ValueError("Action absent or incompatible with selected rig type")
        if len(ids)==1:
            payload["action_id"] = ids[0]
        else:
            payload["action_ids"] = ids
    return "animations", payload


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    model = sub.add_parser("model")
    model.add_argument("views", nargs="+", help="Front first, then up to three other views")
    model.add_argument("--model", choices=["meshy-7.5","meshy-7.1","meshy-6"], default="meshy-7.5")
    model.add_argument("--faces", type=int, default=30000)
    model.add_argument("--texture", choices=["2k","4k","8k"], default="2k")
    model.add_argument("--pbr", action="store_true")
    model.add_argument("--geometry-only", action="store_true")
    rig = sub.add_parser("rig")
    rig.add_argument("id", type=task_id)
    rig.add_argument("--height", type=float)
    rig.add_argument("--skeleton", choices=["mixamo","meshyrig","unity_humanoid","ue5_mannequin",
                                          "blender_rigify_basic_human","max_biped","maya_human_ik",
                                          "cc5_hd_neutral_base","daz_genesis9"])
    rig.add_argument("--fingers", action="store_true")
    library = sub.add_parser("library")
    library.add_argument("--search", default="")
    library.add_argument("--category")
    library.add_argument("--save", type=Path)
    animate = sub.add_parser("animate")
    animate.add_argument("id", type=task_id)
    source = animate.add_mutually_exclusive_group(required=True)
    source.add_argument("--actions", nargs="+", type=int)
    source.add_argument("--motion", type=task_id)
    for p in (animate, library):
        p.add_argument("--catalog", type=Path, help="Local library JSON for offline inspection")
    for p in (animate, library, rig):
        p.add_argument("--type", choices=["biped","quadruped"], default="biped")
    for p in (model, rig, animate):
        p.add_argument("--submit", action="store_true", help="Send to Meshy and incur charges")
        p.add_argument("--receipt", type=Path, help="Reuse a private local receipt for this exact job")
    get = sub.add_parser("get")
    get.add_argument("id", type=task_id)
    get.add_argument("--wait", type=int, default=0, help="Poll up to this many seconds")
    get.add_argument("--save", type=Path, help="Download completed GLB to a new file")
    a = parser.parse_args(argv)
    if a.action == "library":
        rows = actions(a.type, a.search, a.category, a.catalog)
        data = json.dumps(rows, indent=2)
        if a.save:
            with a.save.open("x", encoding="utf-8") as file:
                file.write(data)
            print(len(rows), "matching actions")
        else:
            print(data)
        return
    if a.action == "get":
        if a.save and a.save.exists():
            raise FileExistsError(a.save)
        job = poll(a.id, a.wait)
        if a.save and job["status"] == "SUCCEEDED":
            data = job["output"]
            url = (data.get("animation_glb_url") or data.get("rigged_character_glb_url")
                   or (data.get("model_urls") or {}).get("glb"))
            if not url or urlparse(url).scheme != "https":
                raise ValueError("No GLB available")
            # Deliberately keep the API credential off the download request.
            with urllib.request.urlopen(url, timeout=120) as response:
                if response.read(4) != b"glTF":
                    raise ValueError("Expected GLB data")
                with a.save.open("xb") as file:
                    file.write(b"glTF")
                    shutil.copyfileobj(response, file)
        return
    route, payload = options(a)
    if not a.submit:
        print("Dry run.", route, "No upload or charge.")
        print(json.dumps({k:v if k!="image_urls" else len(v) for k,v in payload.items()}))
        return
    if a.receipt and not os.environ.get("MESHY_API_KEY") and not a.receipt.exists():
        parser.error("Set MESHY_API_KEY before submitting")
    print(submit(route, payload, a.receipt))


if __name__ == "__main__":
    try:
        main()
    except URLError as error:
        raise SystemExit(f"Request failed ({getattr(error, 'code', 'network')}). Check task status before retrying.")
