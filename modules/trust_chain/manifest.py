"""Canonical release manifest + offline Ed25519 verification (8.7.0 P0).

Trust chain is split from distribution: the publisher signs a canonical
manifest offline with an Ed25519 private key; clients pin public keys in
``anchors.TRUST_ANCHORS``. Compromised GitHub/npm credentials alone cannot
produce an accepted release.

No network, no subprocess, third-party-free. No production key material.
"""

import base64
import hashlib
import json
import os
import re

from . import anchors, ed25519

SCHEMA = "allways-release-manifest/1"
CANONICAL_PREFIX = b"allways-release-manifest/1\n"
SEMVER = re.compile(r"^(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?(?:\+[0-9A-Za-z.-]+)?$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")
PROFILES = frozenset({"cn", "global", "npm"})
EDITIONS = frozenset({"cn", "global", None})


def _no_dups(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError("duplicate key in manifest: %s" % k)
        obj[k] = v
    return obj


def _no_constants(value):
    raise ValueError("non-finite JSON number: %s" % value)


def canonical_json(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


def parse_canonical(raw):
    """Parse bytes and require exact canonical encoding (rejects whitespace/reorder/dups)."""
    if isinstance(raw, str):
        raw = raw.encode("utf-8")
    obj = json.loads(raw.decode("utf-8"), object_pairs_hook=_no_dups,
                     parse_constant=_no_constants)
    if canonical_json(obj) != raw:
        raise ValueError("non-canonical manifest JSON")
    return obj


def signing_bytes(manifest):
    payload = {k: v for k, v in manifest.items() if k != "signature"}
    return CANONICAL_PREFIX + canonical_json(payload)


def parse_version(version):
    m = SEMVER.match(str(version))
    if not m:
        raise ValueError("bad semver: %r" % (version,))
    core = tuple(int(m.group(i)) for i in (1, 2, 3))
    pre = m.group(4)
    if pre:
        parts = tuple((0, p) if p.isdigit() else (1, p) for p in pre.split("."))
        if any(not re.fullmatch(r"[0-9A-Za-z-]+", p) or (p.isdigit() and len(p) > 1 and p[0] == "0")
               for p in pre.split(".")):
            raise ValueError("bad prerelease identifier: %r" % (pre,))
    else:
        parts = ()
    return core, parts


def compare_versions(left, right):
    """SemVer 2.0.0 comparison: -1, 0, +1; prerelease < release."""
    lc, lp = parse_version(left)
    rc, rp = parse_version(right)
    if lc != rc:
        return -1 if lc < rc else 1
    if lp == rp:
        return 0
    if not lp:
        return 1
    if not rp:
        return -1
    return -1 if lp < rp else 1


def validate_manifest(manifest):
    required = {"schema", "version", "channel", "releasedAt",
                "minimumUpdatableVersion", "keyId", "notes", "assets"}
    if not isinstance(manifest, dict) or not required.issubset(manifest):
        raise ValueError("manifest missing required fields")
    if manifest["schema"] != SCHEMA:
        raise ValueError("unsupported schema: %r" % (manifest["schema"],))
    parse_version(manifest["version"])
    parse_version(manifest["minimumUpdatableVersion"])
    if manifest["channel"] not in ("stable", "beta"):
        raise ValueError("bad channel")
    if not isinstance(manifest["keyId"], str) or not re.fullmatch(anchors.KEY_ID_FORMAT, manifest["keyId"]):
        raise ValueError("bad keyId")
    assets = manifest["assets"]
    if not isinstance(assets, list) or not assets:
        raise ValueError("assets must be a non-empty list")
    names = set()
    for a in assets:
        if not isinstance(a, dict):
            raise ValueError("asset entry must be a dict")
        for k in ("name", "sha256", "edition", "profile", "size"):
            if k not in a:
                raise ValueError("asset missing %s" % k)
        name = a["name"]
        if not isinstance(name, str) or not name or "/" in name or "\\" in name or name in names:
            raise ValueError("bad or duplicate asset name: %r" % (name,))
        names.add(name)
        if not isinstance(a["sha256"], str) or not HEX64.match(a["sha256"]):
            raise ValueError("bad sha256 for %s" % name)
        if a["edition"] not in EDITIONS or a["profile"] not in PROFILES:
            raise ValueError("bad edition/profile for %s" % name)
        if not isinstance(a["size"], int) or isinstance(a["size"], bool) or a["size"] < 0:
            raise ValueError("bad size for %s" % name)
    return True


def build_manifest(version, channel, released_at, minimum_updatable_version,
                   key_id, notes, assets):
    manifest = {
        "schema": SCHEMA,
        "version": version,
        "channel": channel,
        "releasedAt": released_at,
        "minimumUpdatableVersion": minimum_updatable_version,
        "keyId": key_id,
        "notes": notes,
        "assets": sorted([dict(a) for a in assets], key=lambda x: x["name"]),
    }
    validate_manifest(manifest)
    return manifest


def sign_manifest(manifest, seed, key_id=None, anchor_table=None):
    """Sign a manifest offline. Refuses keyId mismatches against anchors."""
    validate_manifest(manifest)
    kid = key_id or manifest["keyId"]
    if kid != manifest["keyId"]:
        raise ValueError("keyId does not match manifest")
    pub = ed25519.public_key_from_seed(seed).hex()
    if anchor_table is not None:
        pinned, reason = anchors.resolve(anchor_table, kid)
        if reason:
            raise ValueError("anchor unusable: %s" % reason)
        if pinned.lower() != pub.lower():
            raise ValueError("seed does not match pinned public key for %s" % kid)
    sig = ed25519.sign(seed, signing_bytes(manifest))
    return base64.b64encode(sig).decode("ascii")


def _decode_sig(signature):
    if isinstance(signature, str):
        try:
            return base64.b64decode(signature, validate=True)
        except Exception:
            return None
    if isinstance(signature, (bytes, bytearray)):
        return bytes(signature)
    return None


def verify_manifest(manifest, signature, anchor_table, at=None, raw_bytes=None):
    """Strictly verify a release manifest. Never falls back to unsigned."""
    result = {"ok": False, "trust": "none", "reason": "", "keyId": None}
    try:
        if raw_bytes is not None:
            raw_text = raw_bytes.decode("utf-8")
            parsed = json.loads(raw_text, object_pairs_hook=_no_dups,
                                parse_constant=_no_constants)
            if canonical_json(parsed) != raw_text.encode("utf-8") or parsed != manifest:
                result["reason"] = "non_canonical_json"
                return result
        validate_manifest(manifest)
    except (ValueError, TypeError, UnicodeDecodeError) as exc:
        result["reason"] = "manifest_invalid: %s" % exc
        return result
    result["keyId"] = manifest["keyId"]
    sig = _decode_sig(signature)
    if sig is None or len(sig) != 64:
        result["reason"] = "bad_signature_encoding"
        return result
    pub, reason = anchors.resolve(anchor_table, manifest["keyId"], at)
    if reason:
        result["reason"] = reason
        return result
    if not ed25519.verify(pub, sig, signing_bytes(manifest)):
        result["reason"] = "signature_invalid"
        return result
    result["ok"] = True
    result["trust"] = "signed"
    return result


def find_asset(manifest, name):
    for a in manifest.get("assets", []):
        if a.get("name") == name:
            return a
    return None


def verify_asset(manifest, name, path):
    """Verify a downloaded asset against the signed manifest entry."""
    entry = find_asset(manifest, name)
    if entry is None:
        return {"ok": False, "reason": "asset_not_in_manifest"}
    try:
        with open(path, "rb") as f:
            data = f.read()
    except OSError as exc:
        return {"ok": False, "reason": "asset_unreadable: %s" % exc}
    digest = hashlib.sha256(data).hexdigest()
    if digest != entry["sha256"]:
        return {"ok": False, "reason": "asset_sha256_mismatch"}
    if len(data) != entry["size"]:
        return {"ok": False, "reason": "asset_size_mismatch"}
    return {"ok": True, "name": name, "sha256": digest,
            "edition": entry["edition"], "profile": entry["profile"]}


def trust_decision(client_version, manifest, signature, anchor_table, at=None):
    """8.7.0+ clients require a valid signature; 8.6.x remains legacy with a hint."""
    client_core, _ = parse_version(client_version)
    if manifest and compare_versions(client_version, manifest["minimumUpdatableVersion"]) < 0:
        return {"ok": False, "trust": "signed" if client_core >= (8, 7, 0) else "legacy",
                "reason": "manual_reinstall_required"}
    if client_core >= (8, 7, 0):
        if not manifest or signature is None:
            return {"ok": False, "trust": "signed", "reason": "unsigned_release"}
        res = verify_manifest(manifest, signature, anchor_table, at)
        if not res["ok"]:
            return res
        if compare_versions(client_version, manifest["minimumUpdatableVersion"]) < 0:
            return {"ok": False, "trust": "signed", "reason": "manual_reinstall_required"}
        return res
    return {"ok": True, "trust": "legacy", "reason": "upgrade_client_for_signed_trust",
            "targetVersion": manifest.get("version") if manifest else None}
