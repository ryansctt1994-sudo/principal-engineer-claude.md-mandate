"""Ed25519 (RFC 8032) with the same interface and the same output bytes as ed25519_pure,
using extended coordinates (RFC 8032 section 5.1.4) so that no point addition needs a
modular inversion. Also refuses encodings that are not curve points (section 5.1.3).
Like ed25519_pure it is NOT constant-time: do not sign where timing can be observed."""
import hashlib

q = 2**255 - 19
l = 2**252 + 27742317777372353535851937790883648493
d = -121665 * pow(121666, q - 2, q) % q
_I = pow(2, (q - 1) // 4, q)
IDENTITY = (0, 1, 1, 0)                                      # X, Y, Z, T with x=X/Z, y=Y/Z, xy=T/Z

def _add(P, Q):
    a = (P[1] - P[0]) * (Q[1] - Q[0]) % q; b = (P[1] + P[0]) * (Q[1] + Q[0]) % q
    c = 2 * P[3] * Q[3] * d % q; e = 2 * P[2] * Q[2] % q
    E, F, G, H = b - a, e - c, e + c, b + a
    return E * F % q, G * H % q, F * G % q, E * H % q

def _double(P):
    a = P[0] * P[0] % q; b = P[1] * P[1] % q; c = 2 * P[2] * P[2] % q
    h = a + b; e = h - (P[0] + P[1]) ** 2 % q; g = a - b; f = c + g
    return e * f % q, g * h % q, f * g % q, e * h % q

def _decode(s: bytes):
    n = int.from_bytes(s, "little"); y, sign = n & (2**255 - 1), n >> 255
    if len(s) != 32 or y >= q: raise ValueError("not a canonical point encoding")
    u, v = (y * y - 1) % q, (d * y * y + 1) % q
    x2 = u * pow(v, q - 2, q) % q; x = pow(x2, (q + 3) // 8, q)
    if (x * x - x2) % q: x = x * _I % q
    if (x * x - x2) % q or (x == 0 and sign): raise ValueError("not a point on the curve")
    if x & 1 != sign: x = q - x
    return x, y, 1, x * y % q

def _encode(P) -> bytes:
    z = pow(P[2], q - 2, q); x, y = P[0] * z % q, P[1] * z % q
    return (y | (x & 1) << 255).to_bytes(32, "little")

def _mul(P, n: int):
    R = IDENTITY
    for bit in bin(n)[2:]:
        R = _double(R)
        if bit == "1": R = _add(R, P)
    return R

_B = _decode((4 * pow(5, q - 2, q) % q).to_bytes(32, "little"))
_POWERS = [_B]
for _ in range(255): _POWERS.append(_double(_POWERS[-1]))

def _mul_base(n: int):
    R = IDENTITY
    for P in _POWERS:
        if n & 1: R = _add(R, P)
        n >>= 1
    return R

def _h(m: bytes) -> int: return int.from_bytes(hashlib.sha512(m).digest(), "little")

def _secret(seed: bytes):
    if len(seed) != 32: raise ValueError("seed must be 32 bytes")
    h = hashlib.sha512(seed).digest()
    return int.from_bytes(h[:32], "little") & ((1 << 254) - 8) | 1 << 254, h[32:]

def public_key(seed: bytes) -> bytes: return _encode(_mul_base(_secret(seed)[0]))

def sign(seed: bytes, message: bytes) -> bytes:
    a, prefix = _secret(seed); pub = _encode(_mul_base(a)); r = _h(prefix + message) % l
    R = _encode(_mul_base(r))
    return R + ((r + _h(R + pub + message) * a) % l).to_bytes(32, "little")

def verify(pub: bytes, message: bytes, signature: bytes) -> bool:
    if len(pub) != 32 or len(signature) != 64: return False
    s = int.from_bytes(signature[32:], "little")
    if s >= l: return False
    try: R, A = _decode(signature[:32]), _decode(pub)
    except ValueError: return False
    X, Y, Z, _ = _mul_base(s); U, V, W, _ = _add(R, _mul(A, _h(signature[:32] + pub + message) % l))
    return (X * W - U * Z) % q == 0 and (Y * W - V * Z) % q == 0
