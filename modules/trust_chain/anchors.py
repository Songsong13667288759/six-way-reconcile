"""Dual-key trust anchor policy for AllWays 8.7.0+ release verification.

Production key k1 is pinned for the first signed release (8.7.0); k2 is reserved
for rotation. Private keys never enter any repository or distribution artifact.
"""

import datetime as dt

TRUST_ANCHORS = {
    "k1": {"public": "51f46304407dcb771f2515cea2174e0b64e453cbdcf87190277930552f81bc54", "status": "active"},
}
STATUSES = frozenset({"active", "retiring", "revoked"})
KEY_ID_FORMAT = "k[0-9]+"


def _parse_dt(value, label):
    if value is None:
        return None
    try:
        return dt.datetime.fromisoformat(str(value))
    except ValueError:
        raise ValueError("bad %s: %r" % (label, value))


def validate_anchor_table(anchors):
    """Validate the shape of an anchor table; return normalized copy."""
    if not isinstance(anchors, dict):
        raise ValueError("anchors must be a dict")
    import re
    out = {}
    for kid, rec in anchors.items():
        if not re.fullmatch(KEY_ID_FORMAT, str(kid)):
            raise ValueError("bad keyId: %r" % (kid,))
        if isinstance(rec, str):
            norm = {"public": rec, "status": "active"}
        elif isinstance(rec, dict):
            norm = dict(rec)
            norm.setdefault("status", "active")
        else:
            raise ValueError("bad anchor record for %s" % kid)
        status = str(norm["status"]).lower()
        if status not in STATUSES:
            raise ValueError("unknown anchor status: %s" % status)
        pub = norm.get("public")
        if isinstance(pub, str):
            try:
                pub_b = bytes.fromhex(pub)
            except ValueError:
                raise ValueError("non-hex public key for %s" % kid)
        elif isinstance(pub, (bytes, bytearray)):
            pub_b = bytes(pub)
        else:
            raise ValueError("missing public key for %s" % kid)
        if len(pub_b) != 32:
            raise ValueError("public key for %s must be 32 bytes" % kid)
        _parse_dt(norm.get("validFrom"), "validFrom")
        _parse_dt(norm.get("validUntil"), "validUntil")
        norm["public"] = pub_b.hex()
        norm["status"] = status
        out[str(kid)] = norm
    return out


def resolve(anchors, key_id, at=None):
    """Resolve a keyId under the rotation policy.

    Returns (public_key_hex, None) when usable, else (None, reason).
    ``revoked`` always wins; ``retiring`` remains valid inside its window for
    transition-signed releases only; ``active`` is the normal signing key.
    """
    norm = validate_anchor_table(anchors)
    if key_id not in norm:
        return None, "unknown_key_id"
    rec = norm[key_id]
    if rec["status"] == "revoked":
        return None, "key_revoked"
    moment = at or dt.datetime.now(dt.timezone.utc)
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=dt.timezone.utc)
    vf = _parse_dt(rec.get("validFrom"), "validFrom")
    vu = _parse_dt(rec.get("validUntil"), "validUntil")
    if vf and vf.tzinfo is None:
        vf = vf.replace(tzinfo=dt.timezone.utc)
    if vu and vu.tzinfo is None:
        vu = vu.replace(tzinfo=dt.timezone.utc)
    if vf and moment < vf:
        return None, "key_not_yet_valid"
    if vu and moment > vu:
        return None, "key_expired"
    return rec["public"], None


def active_key_ids(anchors, at=None):
    norm = validate_anchor_table(anchors)
    return sorted(k for k in norm if resolve(norm, k, at)[1] is None)


def rotation_demo(k1_pub, k2_pub):
    """In-memory dual-key rotation drill. Returns an audit trail, writes nothing."""
    t0 = dt.datetime(2027, 1, 1, tzinfo=dt.timezone.utc)
    t1 = dt.datetime(2027, 2, 1, tzinfo=dt.timezone.utc)
    t2 = dt.datetime(2027, 3, 1, tzinfo=dt.timezone.utc)
    table = validate_anchor_table({
        "k1": {"public": k1_pub, "status": "active"},
        "k2": {"public": k2_pub, "status": "retiring", "validFrom": t1.isoformat()},
    })
    steps = []
    steps.append({"at": t0.isoformat(), "usable": active_key_ids(table, t0)})
    table["k1"]["status"] = "retiring"
    steps.append({"at": t1.isoformat(), "usable": active_key_ids(table, t1)})
    table["k1"]["status"] = "revoked"
    steps.append({"at": t2.isoformat(), "usable": active_key_ids(table, t2)})
    assert steps[0]["usable"] == ["k1"]
    assert steps[1]["usable"] == ["k1", "k2"]
    assert steps[2]["usable"] == ["k2"]
    return {"ok": True, "steps": steps}
