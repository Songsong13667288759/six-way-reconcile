"""Pure-stdlib RFC 8032 Ed25519 sign + strict verify for AllWays 8.7.0.

Only ``hashlib`` is used. Strict decoding (y < Q, S < L, small-order point
rejection) is inherited from ``8.7.0_prep/ed25519_verify_proto.py``, which
passed all 4 official RFC 8032 section 7.1 vectors.

No network, no subprocess, no dynamic execution, no third-party packages.
No production key material is embedded in this file.
"""

import hashlib

Q = (1 << 255) - 19
L = (1 << 252) + 27742317777372353535851937790883648493
D = (-121665 * pow(121666, Q - 2, Q)) % Q
I = pow(2, (Q - 1) // 4, Q)
BY = 46316835694926478169428394003475163141307993866256225615783033603165251855960
BX = 15112221349535400772501151409588531511454012693041857206046113283949847762202
B = (BX, BY)
IDENTITY = (0, 1)

# RFC 8032 section 7.1 test vector 1 private seed (TEST ONLY, never production).
TEST_SEED_1 = "9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60"


def _recover_x(y, sign):
    if y >= Q:
        return None
    yy = (y * y) % Q
    u = (yy - 1) % Q
    v = (D * yy + 1) % Q
    x2 = (u * pow(v, Q - 2, Q)) % Q
    x = pow(x2, (Q + 3) // 8, Q)
    if (x * x - x2) % Q != 0:
        x = (x * I) % Q
    if (x * x - x2) % Q != 0:
        return None
    if x == 0 and sign:
        return None
    if (x & 1) != sign:
        x = (-x) % Q
    return x


def _decode_point(data, require_canonical=True):
    if len(data) != 32:
        return None
    sign = data[31] >> 7
    y = int.from_bytes(data[:32], "little") & ((1 << 255) - 1)
    if require_canonical and y >= Q:
        return None
    x = _recover_x(y, sign)
    return None if x is None else (x, y)


def _encode_point(p):
    """RFC 8032 5.1.2: encode y (255 bits) plus the sign bit of x at bit 255."""
    x, y = p
    return (y | ((x & 1) << 255)).to_bytes(32, "little")


def _add(p, q):
    x1, y1 = p
    x2, y2 = q
    den1 = (1 + D * x1 * x2 * y1 * y2) % Q
    den2 = (1 - D * x1 * x2 * y1 * y2) % Q
    if den1 == 0 or den2 == 0:
        raise ValueError("invalid point addition (denominator zero)")
    inv1 = pow(den1, Q - 2, Q)
    inv2 = pow(den2, Q - 2, Q)
    return ((x1 * y2 + y1 * x2) * inv1 % Q, (y1 * y2 + x1 * x2) * inv2 % Q)


def _mul(p, scalar):
    acc = IDENTITY
    base = p
    while scalar > 0:
        if scalar & 1:
            acc = _add(acc, base)
        base = _add(base, base)
        scalar >>= 1
    return acc


def _is_small_order(p):
    return _mul(p, 8) == IDENTITY


def _as_bytes(value, length):
    if isinstance(value, str):
        value = bytes.fromhex(value)
    if not isinstance(value, (bytes, bytearray)) or len(value) != length:
        return None
    return bytes(value)


def _clamp_scalar(seed):
    h = hashlib.sha512(seed).digest()
    a = bytearray(h[:32])
    a[0] &= 248
    a[31] &= 127
    a[31] |= 64
    return int.from_bytes(a, "little"), h[32:]


def public_key_from_seed(seed):
    """Derive a 32-byte Ed25519 public key from a 32-byte seed (RFC 8032 5.1.5)."""
    s = _as_bytes(seed, 32)
    if s is None:
        raise ValueError("seed must be exactly 32 bytes (or 64 hex chars)")
    a, _ = _clamp_scalar(s)
    return _encode_point(_mul(B, a))


def sign(seed, message):
    """Return a 64-byte RFC 8032 signature over message."""
    s = _as_bytes(seed, 32)
    if s is None:
        raise ValueError("seed must be exactly 32 bytes (or 64 hex chars)")
    if isinstance(message, str):
        message = message.encode("utf-8")
    a, prefix = _clamp_scalar(s)
    pub = _encode_point(_mul(B, a))
    r = int.from_bytes(hashlib.sha512(prefix + message).digest(), "little") % L
    r_enc = _encode_point(_mul(B, r))
    k = int.from_bytes(hashlib.sha512(r_enc + pub + message).digest(), "little") % L
    s_val = (r + k * a) % L
    return r_enc + s_val.to_bytes(32, "little")


def verify(pubkey, signature, message):
    """Return True only for a valid Ed25519 signature over message."""
    try:
        pub = _as_bytes(pubkey, 32)
        sig = _as_bytes(signature, 64)
        if pub is None or sig is None:
            return False
        if isinstance(message, str):
            message = message.encode("utf-8")
        a = _decode_point(pub)
        r = _decode_point(sig[:32])
        s_val = int.from_bytes(sig[32:], "little")
        if a is None or r is None or s_val >= L:
            return False
        if _is_small_order(a) or _is_small_order(r):
            return False
        h = hashlib.sha512(sig[:32] + pub + message).digest()
        k = int.from_bytes(h, "little") % L
        return _add(r, _mul(a, k)) == _mul(B, s_val)
    except (TypeError, ValueError, OverflowError):
        return False


RFC8032_VECTORS = [
    (
        "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a",
        "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e0652249015"
        "55fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b",
        "",
    ),
    (
        "3d4017c3e843895a92b70aa74d1b7ebc9c982ccf2ec4968cc0cd55f12af4660c",
        "92a009a9f0d4cab8720e820b5f642540a2b27b5416503f8fb3762223ebdb69d"
        "a085ac1e43e15996e458f3613d0f11d8c387b2eaeb4302aeeb00d291612bb0c00",
        "72",
    ),
    (
        "fc51cd8e6218a1a38da47ed00230f0580816ed13ba3303ac5deb911548908025",
        "6291d657deec24024827e69c3abe01a30ce548a284743a445e3680d7db5ac3a"
        "c18ff9b538d16f290ae67f760984dc6594a7c15e9716ed28dc027beceea1ec40a",
        "af82",
    ),
    (
        "ec172b93ad5e563bf4932c70e1245034c35467ef2efd4d64ebf819683467e2bf",
        "dc2a4459e7369633a52b1bf277839a00201009a3efbf3ecb69bea2186c26b58"
        "909351fc9ac90b3ecfdfbc7c66431e0303dca179c138ac17ad9bef1177331a704",
        "ddaf35a193617abacc417349ae20413112e6fa4e89a97ea20a9eeee64b55d39a"
        "2192992a274fc1a836ba3c23a3feebbd454d4423643ce80e2a9ac94fa54ca49f",
    ),
]


def self_check():
    """Verify RFC 8032 vectors plus seeded key derivation and signing."""
    for idx, (pk, sig, msg) in enumerate(RFC8032_VECTORS, 1):
        raw = bytes.fromhex(msg)
        assert verify(pk, sig, raw), "RFC 8032 vector %d FAILED" % idx
        bad = bytearray(raw)
        if bad:
            bad[0] ^= 1
        else:
            bad.append(1)
        assert not verify(pk, sig, bytes(bad)), "tampered message %d accepted" % idx
    pk1 = public_key_from_seed(TEST_SEED_1)
    assert pk1.hex() == RFC8032_VECTORS[0][0], "seeded public key derivation mismatch"
    sig1 = sign(TEST_SEED_1, b"")
    assert sig1.hex() == RFC8032_VECTORS[0][1], "RFC 8032 vector 1 signature mismatch"
    assert verify(pk1, sig1, b""), "self-signed message rejected"
    return len(RFC8032_VECTORS) + 1
