"""Source-backed semantic color intake for a declared real-brand presentation.

Verifies source/market references and artifact integrity; does not certify
ownership, sample pixels or substitute for an inspection/review.
"""
from datetime import date
from hashlib import sha256
from pathlib import Path
import json
import re
from urllib.parse import urlparse

POLICY = "brand_source_v1"
KINDS = {"official_site", "official_asset", "user_approved"}
ROLE_NAMES = {"surface", "ink", "brand_emphasis"}
MODES = {"official_original", "user_original"}
HEX = re.compile(r"#[0-9A-Fa-f]{6}\Z")


def need(p, reason):
    if not p:
        raise ValueError(reason)


def phrase(value):
    return isinstance(value, str) and bool(value.strip())


def artifact(root, rec, label):
    need(isinstance(rec, dict) and phrase(rec.get("path")), f"{label}: missing artifact")
    path = Path(rec["path"])
    need(not path.is_absolute() and not path.drive, f"{label}: must be a relative project path")
    full = (root / path).resolve()
    need(full.is_relative_to(root), f"{label}: source is outside project")
    payload = full.read_bytes()
    need(bool(payload) and rec.get("sha256") == sha256(payload).hexdigest(), f"{label}: stale or empty artifact")
    return payload


def raster_signature(data):
    return data.startswith(b"\x89PNG\r\n\x1a\n") or data.startswith(b"\xff\xd8\xff") or (
        data[:4] == b"RIFF" and data[8:12] == b"WEBP")


def luminance(color):
    parts = [int(color[i:i+2], 16) / 255 for i in (1, 3, 5)]
    lin = [v / 12.92 if v < .04045 else ((v + .055) / 1.055) ** 2.4 for v in parts]
    return .2126 * lin[0] + .7152 * lin[1] + .0722 * lin[2]


def contrast(foreground, background):
    a, b = sorted((luminance(foreground), luminance(background)))
    return (b + .05) / (a + .05)


def inspect_manifest(doc, root, required_market=None):
    root = Path(root).resolve()
    need(isinstance(doc, dict) and doc.get("policy") == POLICY, "Use brand_source_v1.")
    for k in ("brand", "market", "purpose"):
        need(phrase(doc.get(k)), f"Missing brand audit {k}.")
    market = doc["market"]
    if required_market is not None:
        need(required_market == market, "The brand audit must use the frozen market.")
    sources = doc.get("sources")
    need(isinstance(sources, list) and bool(sources), "At least one inspected source is required.")
    indexed = {}
    has_same_market_visual = False
    for row in sources:
        need(isinstance(row, dict) and phrase(row.get("id")) and row["id"] not in indexed, "Source IDs must be unique.")
        need(row.get("kind") in KINDS and phrase(row.get("market")), "Specify source kind and market.")
        if row["kind"] != "user_approved":
            url = urlparse(row.get("origin") or "")
            need(url.scheme == "https" and bool(url.hostname), f"{row['id']}: expected an HTTPS official source.")
        else:
            need(phrase(row.get("origin")), f"{row['id']}: name the supplied source.")
        need(row.get("inspected") is True and phrase(row.get("observation")), f"{row['id']}: record an actual visual observation.")
        try:
            date.fromisoformat(row.get("observed_on", ""))
        except (TypeError, ValueError) as exc:
            raise ValueError(f"{row['id']}: missing observation date.") from exc
        payload = artifact(root, row.get("artifact"), row["id"])
        if row["market"] == market and raster_signature(payload):
            has_same_market_visual = True
        indexed[row["id"]] = row
    need(has_same_market_visual, "Inspect and retain at least one same-market screenshot or supplied raster reference.")
    roles = doc.get("palette")
    need(isinstance(roles, dict) and set(roles) == ROLE_NAMES, "Freeze surface, ink and brand_emphasis as semantic roles.")
    for role, entry in roles.items():
        need(isinstance(entry, dict) and HEX.fullmatch(str(entry.get("hex", ""))), f"{role}: need an exact color.")
        src = indexed.get(entry.get("source"))
        need(src and src["market"] == market, f"{role}: color evidence must be same-market.")
        need(entry.get("basis") in {"observed", "derived"} and phrase(entry.get("locator"))
             and phrase(entry.get("usage")), f"{role}: record observed location and operational usage.")
        if entry["basis"] == "derived":
            need(HEX.fullmatch(str(entry.get("base_hex", ""))) and phrase(entry.get("transform")),
                 f"{role}: record the source color and explain derivation.")
    need(contrast(roles["ink"]["hex"], roles["surface"]["hex"]) >= 4.5, "Ink/surface contrast below project floor 4.5.")
    accent = roles["brand_emphasis"]["hex"].lower()
    need(accent not in {roles["ink"]["hex"].lower(), roles["surface"]["hex"].lower()},
         "Brand emphasis needs a distinct color with a distinct job.")
    data_map = doc.get("data_roles")
    need(isinstance(data_map, dict) and set(data_map) == {"comparison", "risk"}, "Provide separate comparison and risk data roles.")
    for role, item in data_map.items():
        need(isinstance(item, dict) and HEX.fullmatch(str(item.get("hex", ""))) and phrase(item.get("noncolor")),
             f"{role}: specify both color and noncolor cue.")
    need(data_map["comparison"]["hex"].lower() != data_map["risk"]["hex"].lower(), "Comparison and risk must stay distinct.")
    identity = doc.get("identity")
    need(isinstance(identity, dict) and phrase(identity.get("fixed")) and phrase(identity.get("flexible")),
         "Record what must stay the same and what can change.")
    originals = doc.get("original_assets", [])
    need(isinstance(originals, list), "original_assets must be a list.")
    for asset in originals:
        need(isinstance(asset, dict) and asset.get("mode") in MODES and phrase(asset.get("placement")),
             "Asset must be an unchanged authorized original; use placement, not redraw.")
        src = indexed.get(asset.get("source"))
        need(src and src["market"] == market, "Original source must match the frozen market.")
        artifact(root, asset.get("artifact"), "brand original")
    return doc


def load_manifest(root, record, required_market=None):
    root = Path(root).resolve()
    payload = artifact(root, record, "brand audit")
    doc = json.loads(payload)
    return inspect_manifest(doc, root, required_market)


def directions(doc):
    palette = "; ".join(f"{role} {v['hex']} used for {v['usage']}" for role, v in sorted(doc["palette"].items()))
    data = "; ".join(f"{role} {v['hex']} paired with {v['noncolor']}" for role, v in sorted(doc["data_roles"].items()))
    return (f"Verified brand-reference plan (not on-slide text): {doc['brand']} / {doc['market']} / {doc['purpose']}. "
            f"Palette decisions: {palette}. Data semantics: {data}. "
            f"Keep: {doc['identity']['fixed']}. May vary: {doc['identity']['flexible']}. "
            "Do not generate an identity substitute or present a generated scene as original brand evidence.")
