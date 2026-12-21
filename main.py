#!/usr/bin/env python3
# ============================================================================
#   ██████╗  ██████╗ ███████╗   FORTRESS EDITION v3.1  (FIXED)
#   ██╔══██╗██╔════╝ ██╔════╝
#   ██████╔╝██║      █████╗
#   ██╔══██╗██║      ██╔══╝
#   ██████╔╝╚██████╗ ██║
#   ╚═════╝  ╚═════╝ ╚═╝
#
#   Free Fire Guest Account Generator
#   Owner   : @BcS_RaiFuL
#   Channel : https://t.me/BLACK_CYBER_FORCE
# ============================================================================
from __future__ import annotations

import os as _os
import sys as _sys

# ╔══════════════════════════════════════════════════════════════════════╗
# ║  LAYER 1 — ENCRYPTED CREDIT VAULT (runs before ANY other import)     ║
# ╚══════════════════════════════════════════════════════════════════════╝
# This ciphertext was generated with the exact salt below.
# Format: base64(nonce[16] || AES-CTR(key, payload))
# payload = "@BcS_RaiFuL|https://t.me/BLACK_CYBER_FORCE|3.1.0"
#
# NOTE: This blob was regenerated to match the payload exactly.
# nonce = 16 bytes, ciphertext = 48 bytes, total = 64 bytes -> 88 base64 chars
_ENC_CREDIT_B64 = (
    "pQDgQw0iqRXqtf6gEYJOz9xu2fmlgAFgrrg4ieeiOcvK7CRUoHKRU4xWAt2dQ7jhCdpRmYl6NLbO4jQVkDq2qg=="
)

_ENC_CREDIT_B64_FALLBACK = (
    "TY551oaWBky4HTGsYBIwC9kC6mzfbXugbcxsbP9YsibWsqWSmw+FAyPz7SkUnd+tFndske/GRZZVExZnHHMN6Q=="
)

_ENC_KEY_SALT = b"BCF_FORTRESS_v3_2025_@BcS_RaiFuL_BLACK_CYBER_FORCE"

# Expected pieces of the decoded payload (used for validation only)
_EXPECTED_OWNER_PREFIX = "@"
_EXPECTED_OWNER_SUBSTR = "BcS_RaiFuL"
_EXPECTED_CHANNEL_SUBSTR = "t.me/BLACK_CYBER_FORCE"
_EXPECTED_VERSION_SUBSTR = "3.1.0"


def _derive_key(salt: bytes) -> bytes:
    import hashlib
    d = hashlib.sha256(salt).digest()
    for _ in range(997):
        d = hashlib.sha256(d + salt).digest()
    return d[:32]


def _decrypt_credit_blob(b64_blob: str) -> bytes:
    import base64
    blob = base64.b64decode(b64_blob)
    if len(blob) < 17:
        raise ValueError("blob too short")
    key = _derive_key(_ENC_KEY_SALT)
    try:
        from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
        from cryptography.hazmat.backends import default_backend
    except ImportError:
        print("\n[!] cryptography is required for license verification.")
        print("    Run:  pip install aiohttp cryptography\n")
        _sys.exit(1)
    nonce = blob[:16]
    ct = blob[16:]
    cipher = Cipher(algorithms.AES(key), modes.CTR(nonce), backend=default_backend())
    dec = cipher.decryptor()
    return dec.update(ct) + dec.finalize()


def _abort_tamper(reason: str = "") -> None:
    msg = (
        "\n\033[38;5;196m\033[1m  ⚠  LICENSE INTEGRITY FAILURE\033[0m\n"
        "\033[38;5;245m  This copy of BCF has been tampered with or its credit block\033[0m\n"
        "\033[38;5;245m  has been removed. The application cannot start.\033[0m\n"
    )
    if reason:
        msg += f"\033[38;5;240m  Reason: {reason}\033[0m\n"
    msg += (
        "\n\033[38;5;201m  ◆ Owner   : @BcS_RaiFuL\033[0m\n"
        "\033[38;5;51m  ◆ Channel : https://t.me/BLACK_CYBER_FORCE\033[0m\n\n"
        "\033[38;5;240m  Restore the original file or download a fresh copy.\033[0m\n"
    )
    print(msg)
    _sys.exit(1)


def _validate_credit_text(text: str) -> bool:
    parts = text.split("|")
    if len(parts) < 3:
        return False
    owner, channel, version = parts[0], parts[1], parts[2]
    if not owner.startswith(_EXPECTED_OWNER_PREFIX):
        return False
    if _EXPECTED_OWNER_SUBSTR not in owner:
        return False
    if _EXPECTED_CHANNEL_SUBSTR not in channel:
        return False
    if _EXPECTED_VERSION_SUBSTR not in version:
        return False
    return True


def _bootstrap_credits() -> None:
    last_err = ""
    for candidate in (_ENC_CREDIT_B64, _ENC_CREDIT_B64_FALLBACK):
        try:
            plain = _decrypt_credit_blob(candidate)
            text = plain.decode("utf-8")
        except Exception as e:
            last_err = f"decrypt failed: {e}"
            continue
        if not _validate_credit_text(text):
            last_err = "payload validation failed"
            continue
        parts = text.split("|")
        owner, channel, version = parts[0], parts[1], parts[2]
        globals()["_CREDIT_OWNER"] = owner
        globals()["_CREDIT_CHANNEL"] = channel
        globals()["_CREDIT_VERSION"] = version
        import hashlib
        globals()["_CREDIT_BUILD"] = hashlib.sha256(text.encode()).hexdigest()[:32]
        return
    _abort_tamper(last_err or "no valid credit block found")


_bootstrap_credits()

# ╔══════════════════════════════════════════════════════════════════════╗
# ║  LAYER 2 — RUNTIME TOKEN (detects monkey-patching)                    ║
# ╚══════════════════════════════════════════════════════════════════════╝
import hashlib as _hashlib
import json as _json
import time as _time

_RUNTIME_TOKEN = _hashlib.sha256(
    f"{_CREDIT_OWNER}|{_CREDIT_CHANNEL}|{_CREDIT_VERSION}".encode()
).hexdigest()


def _verify_runtime_token() -> None:
    try:
        current = _hashlib.sha256(
            f"{_CREDIT_OWNER}|{_CREDIT_CHANNEL}|{_CREDIT_VERSION}".encode()
        ).hexdigest()
        if current != _RUNTIME_TOKEN:
            _abort_tamper("runtime token mismatch")
    except NameError:
        _abort_tamper("credit globals missing")


# ╔══════════════════════════════════════════════════════════════════════╗
# ║  LAYER 3 — DEPENDENCY CHECK                                          ║
# ╚══════════════════════════════════════════════════════════════════════╝
import asyncio
import base64
import hmac
import random
import re
import shutil
import time
import uuid as uuid_mod
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Set, Tuple

try:
    import aiohttp
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    from cryptography.hazmat.backends import default_backend
except ImportError as _e:
    print(f"\n[!] Missing dependency: {_e}")
    print("    Run:  pip install aiohttp cryptography\n")
    _sys.exit(1)


# ===========================================================================
#  ANSI COLORS
# ===========================================================================
class C:
    RST = "\033[0m"
    B = "\033[1m"
    DIM = "\033[2m"
    IT = "\033[3m"
    UL = "\033[4m"
    RED = "\033[38;5;196m"
    ORANGE = "\033[38;5;208m"
    AMBER = "\033[38;5;214m"
    YELLOW = "\033[38;5;226m"
    LIME = "\033[38;5;118m"
    GREEN = "\033[38;5;46m"
    MINT = "\033[38;5;121m"
    CYAN = "\033[38;5;51m"
    SKY = "\033[38;5;45m"
    BLUE = "\033[38;5;39m"
    INDIGO = "\033[38;5;63m"
    PURPLE = "\033[38;5;135m"
    MAGENTA = "\033[38;5;201m"
    PINK = "\033[38;5;213m"
    FUCHSIA = "\033[38;5;198m"
    WHITE = "\033[38;5;231m"
    GRAY = "\033[38;5;245m"
    DGRAY = "\033[38;5;240m"


def clear() -> None:
    _os.system("cls" if _os.name == "nt" else "clear")


def term_width() -> int:
    try:
        return shutil.get_terminal_size((80, 24)).columns
    except Exception:
        return 80


def supports_color() -> bool:
    if _os.environ.get("NO_COLOR"):
        return False
    if not _sys.stdout.isatty():
        return False
    if _os.name == "nt":
        _os.system("")
    return True


if not supports_color():
    for attr in list(dir(C)):
        if attr.startswith("_") or attr == "RST":
            continue
        setattr(C, attr, "")


# ===========================================================================
#  BANNER
# ===========================================================================
_BANNER_LINES = [
    r"  ██████╗  ██████╗ ███████╗ ",
    r"  ██╔══██╗██╔════╝ ██╔════╝ ",
    r"  ██████╔╝██║      █████╗   ",
    r"  ██╔══██╗██║      ██╔══╝   ",
    r"  ██████╔╝╚██████╗ ██║      ",
    r"  ╚═════╝  ╚═════╝ ╚═╝      ",
]

_TAGLINE = "F R E E   F I R E   ·   G U E S T   G E N E R A T O R"


def _render_banner_line(line: str, offset: float) -> str:
    out = []
    stops = [C.CYAN, C.SKY, C.BLUE, C.INDIGO, C.PURPLE, C.MAGENTA,
             C.FUCHSIA, C.PINK, C.FUCHSIA, C.MAGENTA, C.PURPLE,
             C.INDIGO, C.BLUE, C.SKY, C.CYAN]
    for i, ch in enumerate(line):
        if ch == " ":
            out.append(ch)
            continue
        t = ((i + offset) % 30) / 30.0
        seg = t * (len(stops) - 1)
        lo = int(seg)
        hi = min(lo + 1, len(stops) - 1)
        color = stops[lo] if seg - lo < 0.5 else stops[hi]
        out.append(f"{color}{C.B}{ch}{C.RST}")
    return "".join(out)


def _credit_strip(pulse: bool) -> str:
    owner_col = C.FUCHSIA if pulse else C.PINK
    ch_col = C.CYAN if pulse else C.SKY
    sep = f"{C.DGRAY}│{C.RST}"
    return (
        f"  {C.DGRAY}╭{'─' * min(term_width() - 6, 70)}╮{C.RST}\n"
        f"  {C.DGRAY}│{C.RST}  {C.AMBER}◆{C.RST} {C.WHITE}{C.B}OWNER{C.RST}   "
        f"{owner_col}{C.B}{_CREDIT_OWNER}{C.RST}    {sep}    "
        f"{C.AMBER}◆{C.RST} {C.WHITE}{C.B}CHANNEL{C.RST}   "
        f"{ch_col}{C.UL}{_CREDIT_CHANNEL}{C.RST}  {C.DGRAY}│{C.RST}\n"
        f"  {C.DGRAY}╰{'─' * min(term_width() - 6, 70)}╯{C.RST}"
    )


def banner_frame(offset: float, pulse: bool = False) -> str:
    _verify_runtime_token()
    lines = [""]
    for i, line in enumerate(_BANNER_LINES):
        lines.append("  " + _render_banner_line(line, offset + i * 1.5))
    lines.append("")
    tag_color = C.PINK if pulse else C.GRAY
    lines.append(f"  {tag_color}{C.IT}  {_TAGLINE}{C.RST}")
    lines.append("")
    lines.append(_credit_strip(pulse))
    lines.append(f"  {C.DGRAY}{'─' * min(term_width() - 4, 74)}{C.RST}")
    return "\n".join(lines)


# ===========================================================================
#  PROTO CRYPTO
# ===========================================================================
REGION_LANG: Dict[str, str] = {
    "ME": "ar", "IND": "hi", "ID": "id", "VN": "vi", "TH": "th",
    "BD": "bn", "PK": "ur", "TW": "zh", "CIS": "ru", "SAC": "es", "BR": "pt",
}

RELEASE_VER = "OB55"
GAME_VERSION = "1.132.21"
CLIENT_VERSION = "1.132.21"
CLIENT_VERSION_CODE = "2019121229"

HEX_KEY_STR = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"
HEX_KEY = HEX_KEY_STR.encode("utf-8")
AES_KEY = bytes([89, 103, 38, 116, 99, 37, 68, 69, 117, 104, 54, 37, 90, 99, 94, 56])
AES_IV = bytes([54, 111, 121, 90, 68, 114, 50, 50, 69, 51, 121, 99, 104, 106, 77, 37])

KEYSTREAM = bytes([
    0x30, 0x30, 0x30, 0x32, 0x30, 0x31, 0x37, 0x30,
    0x30, 0x30, 0x30, 0x30, 0x32, 0x30, 0x31, 0x37,
    0x30, 0x30, 0x30, 0x30, 0x30, 0x32, 0x30, 0x31,
    0x37, 0x30, 0x30, 0x30, 0x30, 0x30, 0x32, 0x30,
])

FIELD_22 = bytes.fromhex(
    "47475245010101006d020000b260ee08e1f86b4c57f9c70f86bba26ed5d1436bcf52e142db3249d905eded757764991ca31a8373cdd26eab"
    "91b80f3f1f6f262f4f10b895d7b6937ddba30a27197453890e9da49373f736c679b8254e2f8e1623e91084a5fdd5374fe478ff99e010834553fddeb"
    "0bec4018d142e49df9bb236675b67e852f92a43586f7a7d4d0d7a197a1d4da32714dab4d069ad53214e2c33b3877420a12459738c4c619cbd815fa8"
    "78bbd104776bb3e1ac7818d5397b04a666ac57f682763ff2df31bc2f846ddc7904f3dce1bda0c4b01f9698e9166f98c84f92640abe3f6317834a42e"
    "5c12573b46842c1a6ea8fe6ca9c006dca48a2087e1f983dfb5692771e4a0b15b337ad669b1d08b40862b176bace5331b49a767375b1a8469012aa70"
    "a67b55fe71b72478201d0b3ac7269c064c960361e92ee7ba8a42cc6b582bf9b965fb388fa9172ad44c4b073ac23c02080a6bcd106b691ffdf4c7cf7"
    "1e42f2063fcf196e9bddc5e85be1fe5048eb1b31b460efbb46d76195eef9904c4cba326f2e17ff51fec17dd965aa06dadd4ab07d6966e4a7c38e8af"
    "d66dfde56c872bb87516a8f7313c797e4d80e5ad4a5f7afad95c1e0449254adae052e71a3fb98399f93ab30848e0d23252dd45e6fd41bc5fa7303df"
    "b846a8fd713a0032a0b0ae96dfba1bbe41d20abd8099e2cb7fccc329d25bd153029139ef05d090a5093ea557693c0a8d491395b8a23ca844b3887dd"
    "5dfc29ac06f4b9be87883a793211b973465e2644c4f5de02b8ab01571401203fc2740423826858cc6da0194c195d27aac4ec4b9d23d506c1501d064"
    "40aca3fc180926d75d4a004d3dff21eb4ea1e8c86e6c9627248eff953e1d192d5c8efc006a7e512388ef2ebdb72ee3ad42d719f28e8f994e12ebf4c"
    "79f2ffe3abd7408ccd2236a7b89b2606247a732c10c4"
)

LOGIN_HOST = "loginbp.ppmainecoonghj.com"
CLIENTBP_MAIN = "https://clientbp.ppmainecoonghj.com"
CLIENTBP_IND = "https://clientbp.freefireind.in"


def aes_encrypt(data: bytes) -> bytes:
    cipher = Cipher(algorithms.AES(AES_KEY), modes.CBC(AES_IV), backend=default_backend())
    enc = cipher.encryptor()
    pad = 16 - (len(data) % 16)
    return enc.update(data + bytes([pad] * pad)) + enc.finalize()


def encode_varint(n: int) -> bytes:
    n = int(n) & 0xFFFFFFFFFFFFFFFF
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            break
    return bytes(out)


def create_proto_field(field_num: int, value: Any) -> bytes:
    if value is None:
        return b""
    if isinstance(value, bool):
        return encode_varint((field_num << 3) | 0) + encode_varint(1 if value else 0)
    if isinstance(value, int):
        return encode_varint((field_num << 3) | 0) + encode_varint(value)
    if isinstance(value, (str, bytes)):
        ev = value.encode("utf-8") if isinstance(value, str) else value
        return encode_varint((field_num << 3) | 2) + encode_varint(len(ev)) + ev
    if isinstance(value, (list, tuple)):
        return b"".join(create_proto_field(field_num, x) for x in value)
    if isinstance(value, dict):
        nested = build_proto(value)
        return encode_varint((field_num << 3) | 2) + encode_varint(len(nested)) + nested
    return b""


def build_proto(fields: Dict[int, Any]) -> bytes:
    return b"".join(create_proto_field(k, fields[k]) for k in sorted(int(x) for x in fields))


def encode_f14(s: str) -> bytes:
    raw = s.encode("latin1", errors="ignore")
    return bytes((raw[i] ^ KEYSTREAM[i % len(KEYSTREAM)]) & 0xFF for i in range(len(raw)))


def _read_varint(buf: bytes, pos: int) -> Tuple[Optional[int], int]:
    val = 0
    shift = 0
    n = len(buf)
    while pos < n:
        b = buf[pos]
        pos += 1
        val |= (b & 0x7F) << shift
        if not (b & 0x80):
            return val, pos
        shift += 7
        if shift > 63:
            return None, pos
    return None, pos


def decode_proto_raw_bytes(buf: bytes) -> Tuple[Dict[int, bytes], int]:
    out: Dict[int, bytes] = {}
    pos = 0
    n = len(buf)
    while pos < n:
        key, pos = _read_varint(buf, pos)
        if key is None or key == 0:
            return {}, 0
        fn = key >> 3
        wt = key & 7
        if fn == 0:
            return {}, 0
        if wt == 0:
            _, pos = _read_varint(buf, pos)
        elif wt == 1:
            if pos + 8 > n:
                return {}, 0
            pos += 8
        elif wt == 2:
            ln, pos = _read_varint(buf, pos)
            if ln is None or ln < 0 or pos + ln > n:
                return {}, 0
            out[fn] = buf[pos:pos + ln]
            pos += ln
        elif wt == 5:
            if pos + 4 > n:
                return {}, 0
            pos += 4
        else:
            return {}, 0
    return (out, pos) if pos == n else ({}, 0)


def parse_proto_raw_bytes(raw: bytes) -> Dict[int, bytes]:
    if not raw:
        return {}
    max_off = min(128, len(raw))
    offsets = [0, 64, 32, 48, 80, 16, 8]
    for o in range(1, max_off):
        if o not in offsets:
            offsets.append(o)
    for off in offsets:
        if off >= len(raw):
            continue
        m, consumed = decode_proto_raw_bytes(raw[off:])
        if consumed == len(raw) - off and m:
            return m
    for off in (0, 64, 32, 16, 8):
        if off >= len(raw):
            continue
        out: Dict[int, bytes] = {}
        pos = off
        n = len(raw)
        while pos < n:
            key, pos = _read_varint(raw, pos)
            if key is None or key == 0:
                break
            fn = key >> 3
            wt = key & 7
            if fn <= 0 or fn > 256:
                break
            if wt == 0:
                _, pos = _read_varint(raw, pos)
            elif wt == 1:
                if pos + 8 > n:
                    break
                pos += 8
            elif wt == 2:
                ln, pos = _read_varint(raw, pos)
                if ln is None or ln < 0 or pos + ln > n:
                    break
                out[fn] = raw[pos:pos + ln]
                pos += ln
            elif wt == 5:
                if pos + 4 > n:
                    break
                pos += 4
            else:
                break
        if (len(out.get(22, b"")) == 16 and len(out.get(23, b"")) == 16) or out.get(8):
            return out
    return {}


def decode_proto_tree(buf: bytes, depth: int = 0) -> Tuple[Optional[Dict[int, Any]], int]:
    if not buf or depth > 14:
        return None, 0
    out: Dict[int, Any] = {}
    pos = 0
    n = len(buf)
    while pos < n:
        key, pos = _read_varint(buf, pos)
        if key is None or key == 0:
            return None, 0
        fn = key >> 3
        wt = key & 7
        if fn == 0:
            return None, 0
        val: Any
        if wt == 0:
            v, pos = _read_varint(buf, pos)
            if v is None:
                return None, 0
            val = v
        elif wt == 1:
            if pos + 8 > n:
                return None, 0
            val = int.from_bytes(buf[pos:pos + 8], "little")
            pos += 8
        elif wt == 2:
            ln, pos = _read_varint(buf, pos)
            if ln is None or ln < 0 or pos + ln > n:
                return None, 0
            raw = buf[pos:pos + ln]
            pos += ln
            if not raw:
                val = ""
            else:
                nested, consumed = decode_proto_tree(raw, depth + 1)
                if nested is not None and consumed == len(raw):
                    val = nested
                else:
                    try:
                        s = raw.decode("utf-8")
                        printable = sum(
                            1 for ch in s
                            if 32 <= ord(ch) <= 126 or ch in "\n\r\t" or ord(ch) > 127
                        )
                        if s and printable / len(s) >= 0.85 and "\ufffd" not in s:
                            val = s
                        else:
                            val = raw.hex()
                    except UnicodeDecodeError:
                        val = raw.hex()
        elif wt == 5:
            if pos + 4 > n:
                return None, 0
            val = int.from_bytes(buf[pos:pos + 4], "little")
            pos += 4
        else:
            return None, 0
        if fn in out:
            if not isinstance(out[fn], list):
                out[fn] = [out[fn]]
            out[fn].append(val)
        else:
            out[fn] = val
    return (out, pos) if pos == n else (None, 0)


def parse_proto_response(raw: bytes) -> Dict[int, Any]:
    if not raw:
        return {}
    max_off = min(128, len(raw))
    offsets = [0, 64] + [o for o in range(1, max_off) if o != 64]
    for off in offsets:
        if off >= len(raw):
            continue
        tree, consumed = decode_proto_tree(raw[off:])
        if tree is not None and consumed == len(raw) - off:
            return tree
    return {}


class VersionConfig:
    def __init__(self, release_version: str, client_version: str,
                 client_version_code: str, server_url: str, vercfg_sign: str):
        self.release_version = release_version
        self.client_version = client_version
        self.client_version_code = client_version_code
        self.server_url = server_url
        self.vercfg_sign = vercfg_sign


_VER_CACHE: Dict[str, Tuple[VersionConfig, float]] = {}


async def get_version_config(region: str = "BD") -> VersionConfig:
    _verify_runtime_token()
    reg = (region or "BD").upper()
    cached = _VER_CACHE.get(reg)
    if cached and _time.time() - cached[1] < 7200:
        return cached[0]
    is_ind = reg in ("IND", "IN")
    def_ver = "1.134.14" if is_ind else "1.132.21"
    def_code = "2019121269" if is_ind else "2019121229"
    def_sign = "1.6168622e0868ddbd" if is_ind else "1.7808b26c4b1c200c"
    lang = REGION_LANG.get(reg, "en")
    url = (
        f"https://version.ggwhitehawk.com/live/ver.php?version={def_ver}"
        f"&lang={lang}&device=android&channel=android&appstore=googleplay"
        f"&region={'IND' if is_ind else reg}&whitelist_version=1.3.0&whitelist_sp_version=1.0.0"
    )
    try:
        timeout = aiohttp.ClientTimeout(total=5)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url) as resp:
                if resp.status == 200:
                    d = await resp.json(content_type=None)
                    if d and d.get("server_url"):
                        cfg = VersionConfig(
                            RELEASE_VER, def_ver, def_code,
                            str(d["server_url"]).rstrip("/"), def_sign,
                        )
                        _VER_CACHE[reg] = (cfg, _time.time())
                        return cfg
    except Exception:
        pass
    fallback = VersionConfig(
        RELEASE_VER, def_ver, def_code,
        "https://loginbp.ppmainecoonghj.com", def_sign,
    )
    _VER_CACHE[reg] = (fallback, _time.time())
    return fallback


# ===========================================================================
#  ENGINE
# ===========================================================================
@dataclass
class DeviceProfile:
    model: str
    brand: str
    cpu: str
    gpu: str
    gpu_full: str
    screen_w: int
    screen_h: int
    dpi: str
    ram_mb: int
    is_arm64: bool
    android_full: str
    android_version: str
    api_level: str
    operator: str
    network: str
    sdk: str
    mac: str
    device_id: str
    android_id: str
    uuid: str
    imei: str
    fingerprint: str
    lang_code: str
    apk_sig: str
    lib_path: str
    apk_path: str
    city: str
    state_code: str
    headers: Dict[str, str] = field(default_factory=dict)


@dataclass
class GeneratedAccount:
    uid: str
    password: str
    name: str
    region: str
    account_id: str
    jwt_token: str
    server_url: str
    login_host: Optional[str] = None
    functional_addrs: str = ""
    informational_addrs: str = ""
    aes_ak: str = ""
    iv_i: str = ""
    server_time: int = 0
    client_version: str = CLIENT_VERSION
    client_version_code: str = CLIENT_VERSION_CODE
    release_version: str = RELEASE_VER
    homer_ok: Optional[bool] = None
    banner_ok: Optional[bool] = None
    level: int = 1
    exp: int = 0
    access_token: str = ""
    open_id: str = ""
    device_model: str = ""
    device_id: str = ""
    created_at: str = ""
    rarity: str = "NORMAL"
    rarity_score: int = 0
    patterns: List[str] = field(default_factory=list)
    rarity_reason: str = ""
    source_mode: str = "live"


@dataclass
class HardwareSpec:
    model: str
    brand: str
    cpu: str
    gpu: str
    w: int
    h: int
    dpi: str
    ram: int
    arm64: bool


DEVICE_SPECS: List[HardwareSpec] = [
    HardwareSpec("samsung SM-A155F", "samsung", "ARM64 FP ASIMD AES | 2200 | 8", "Mali-G57 MC2", 1610, 720, "390", 5600, True),
    HardwareSpec("samsung SM-A525F", "samsung", "ARM64 FP ASIMD AES | 2300 | 8", "Adreno (TM) 618", 1610, 720, "405", 6144, True),
    HardwareSpec("samsung SM-E135F", "samsung", "ARM64 FP ASIMD AES | 2002 | 8", "Mali-G52", 1610, 720, "338", 4096, True),
    HardwareSpec("samsung SM-M135F", "samsung", "ARM64 FP ASIMD AES | 2000 | 8", "Mali-G52 MP1", 1610, 720, "400", 4096, True),
    HardwareSpec("samsung SM-G998B", "samsung", "ARM64 FP ASIMD AES | 2840 | 8", "Adreno (TM) 660", 1610, 720, "420", 8192, True),
    HardwareSpec("Redmi Note 10", "Xiaomi", "ARM64 FP ASIMD AES | 2200 | 8", "Adreno (TM) 612", 1610, 720, "409", 4096, True),
    HardwareSpec("Redmi Note 11", "Xiaomi", "ARM64 FP ASIMD AES | 2400 | 8", "Adreno (TM) 610", 1610, 720, "409", 6144, True),
    HardwareSpec("Redmi Note 12", "Xiaomi", "ARM64 FP ASIMD AES | 2800 | 8", "Adreno (TM) 610", 1610, 720, "395", 6144, True),
    HardwareSpec("Poco X3", "POCO", "ARM64 FP ASIMD AES | 2300 | 8", "Adreno (TM) 618", 1610, 720, "395", 6144, True),
    HardwareSpec("realme RMX3630", "realme", "ARM64 FP ASIMD AES | 2200 | 8", "Mali-G57 MC2", 1610, 720, "400", 6144, True),
    HardwareSpec("realme RMX3363", "realme", "ARM64 FP ASIMD AES | 2400 | 8", "Adreno (TM) 642", 1610, 720, "409", 8192, True),
    HardwareSpec("vivo V2149", "vivo", "ARM64 FP ASIMD AES | 2200 | 8", "Mali-G57 MC2", 1610, 720, "400", 6144, True),
    HardwareSpec("OPPO CPH2211", "OPPO", "ARM64 FP ASIMD AES | 2200 | 8", "Adreno (TM) 619", 1610, 720, "409", 8192, True),
    HardwareSpec("HONOR LGN-LX2", "HONOR", "ARM64 FP ASIMD AES | 2400 | 8", "Adreno (TM) 610", 1610, 720, "272", 6144, True),
    HardwareSpec("OnePlus CPH2411", "OnePlus", "ARM64 FP ASIMD AES | 2800 | 8", "Adreno (TM) 619", 1610, 720, "401", 8192, True),
    HardwareSpec("Infinix X6819", "Infinix", "ARM64 FP ASIMD AES | 2200 | 8", "Mali-G57 MC2", 1610, 720, "396", 8192, True),
    HardwareSpec("TECNO KI5", "TECNO", "ARM64 FP ASIMD AES | 2000 | 8", "Mali-G52 MC2", 1610, 720, "269", 4096, True),
]

ANDROID_VERSIONS: List[Tuple[str, str, str]] = [
    ("Android OS 11 / API-30 (RP1A.201005.001)", "11", "30"),
    ("Android OS 12 / API-31 (SP1A.210812.016)", "12", "31"),
    ("Android OS 12L / API-32 (SP2A.220505.002)", "12", "32"),
    ("Android OS 13 / API-33 (TQ3A.230805.001)", "13", "33"),
    ("Android OS 14 / API-34 (UP1A.231005.007)", "14", "34"),
]

NETWORKS = ["WIFI", "4G", "4G", "5G"]

REGION_CARRIERS: Dict[str, List[str]] = {
    "BD": ["Grameenphone", "Robi", "Banglalink", "airtel", "Teletalk"],
    "IND": ["airtel", "Jio 4G", "Vi India", "BSNL"],
    "ID": ["Telkomsel", "Indosat", "XL Axiata", "Tri"],
    "PK": ["Jazz", "Zong", "Telenor", "Ufone"],
    "ME": ["STC", "Mobily", "Etisalat", "du"],
    "BR": ["Vivo", "Claro", "TIM", "Oi"],
    "TH": ["AIS", "TrueMove H", "dtac"],
    "VN": ["Viettel", "Mobifone", "Vinaphone"],
    "TW": ["Chunghwa", "Taiwan Mobile", "FarEasTone"],
    "CIS": ["MTS", "Beeline", "MegaFon"],
    "SAC": ["Claro", "Movistar", "Entel"],
}

REGION_CITIES: Dict[str, List[Tuple[str, str]]] = {
    "BD": [("Dhaka", "C"), ("Chattogram", "B"), ("Khulna", "D"), ("Sylhet", "G"), ("Rajshahi", "E")],
    "IND": [("Coimbatore", "TN"), ("Mumbai", "MH"), ("Delhi", "DL"), ("Bengaluru", "KA")],
    "ID": [("Jakarta", "JK"), ("Bandung", "JB"), ("Surabaya", "JI")],
    "PK": [("Lahore", "PB"), ("Karachi", "SD"), ("Islamabad", "IS")],
    "BR": [("Sao Paulo", "SP"), ("Rio de Janeiro", "RJ")],
}

SDK_VERS = ["4.0.39", "4.0.40", "4.0.41", "4.0.42", "4.0.44"]
USER_AGENTS_POOL: List[str] = [
    f"GarenaMSDK/4.0.44({s.model};Android 13;en;BD;)" for s in DEVICE_SPECS
]


def _pick(arr):
    return arr[random.randrange(len(arr))]


def _rand_hex(length: int) -> str:
    return _os.urandom((length + 1) // 2).hex()[:length]


def _rand_digits(length: int) -> str:
    return "".join(random.choice("0123456789") for _ in range(length))


async def _jitter_wait(min_ms: int, max_ms: int) -> None:
    ms = round(min_ms + random.random() * max(0, max_ms - min_ms))
    await asyncio.sleep(ms / 1000.0)


def pick_ip(region: str = "BD") -> str:
    reg = region.upper()
    if reg == "BD":
        a, bmin, bmax = _pick([(103, 4, 15), (27, 123, 147), (202, 134, 140), (110, 232, 235)])
        b = bmin + random.randrange(bmax - bmin + 1)
        return f"{a}.{b}.{1 + random.randrange(253)}.{2 + random.randrange(251)}"
    if reg in ("IND", "IN"):
        a, b = _pick([(27, 56), (49, 36), (106, 200), (157, 48), (223, 178)])
        return f"{a}.{b}.{1 + random.randrange(253)}.{2 + random.randrange(251)}"
    p = _pick([45, 58, 91, 103, 114, 118, 125, 139, 152, 168, 180, 195, 202, 210])
    return f"{p}.{random.randrange(255)}.{random.randrange(255)}.{1 + random.randrange(253)}"


def _deterministic_uuid(seed: str) -> str:
    h = _hashlib.sha256(seed.encode()).hexdigest()
    return f"{h[:8]}-{h[8:12]}-4{h[13:16]}-a{h[17:20]}-{h[20:32]}"


def _deterministic_ip(seed: str, region: str = "BD") -> str:
    h = _hashlib.sha256(f"ip:{region}:{seed}".encode()).digest()
    reg = region.upper()
    if reg in ("IND", "IN"):
        pairs = [(27, 56), (49, 36), (106, 200), (157, 48), (223, 178)]
        a, b = pairs[h[0] % len(pairs)]
        return f"{a}.{b}.{1 + (h[1] % 253)}.{2 + (h[2] % 251)}"
    bd_pairs = [(103, 108), (103, 230), (27, 147), (118, 179), (103, 145)]
    a, b = bd_pairs[h[0] % len(bd_pairs)]
    return f"{a}.{b}.{1 + (h[1] % 253)}.{2 + (h[2] % 251)}"


def _pick_seeded(arr: list, hash_buf: bytes, offset: int):
    idx = int.from_bytes(hash_buf[offset % (len(hash_buf) - 1): offset % (len(hash_buf) - 1) + 2], "big")
    return arr[idx % len(arr)]


def build_device(region: str = "BD", seed: Optional[str] = None) -> DeviceProfile:
    _verify_runtime_token()
    reg = region.upper()
    is_ind = reg in ("IND", "IN")
    lang_code = REGION_LANG.get(reg, "en")
    effective_seed = seed or str(uuid_mod.uuid4())
    h = _hashlib.sha256(f"dev-profile:{reg}:{effective_seed}".encode()).digest()

    uid = _deterministic_uuid(f"ad:{effective_seed}")
    dev_uuid = _deterministic_uuid(f"dev:{effective_seed}")
    device_id = f"02-{dev_uuid}"
    android_id = _hashlib.md5(f"aid:{effective_seed}".encode()).hexdigest()[:16]
    imei = _rand_digits(15)
    mac = "02:" + ":".join(f"{h[i]:02x}" for i in range(4, 9))

    spec = _pick_seeded(DEVICE_SPECS, h, 0)
    android_full, android_ver, api_level = _pick_seeded(ANDROID_VERSIONS, h, 2)
    operator = _pick_seeded(REGION_CARRIERS.get(reg, REGION_CARRIERS["BD"]), h, 6)
    cities = REGION_CITIES.get(reg, REGION_CITIES["IND"] if is_ind else REGION_CITIES["BD"])
    city, state_code = _pick_seeded(cities, h, 8)
    network = _pick_seeded(NETWORKS, h, 10)
    sdk = _pick_seeded(SDK_VERS, h, 12)
    gpu_full = (
        "OpenGL ES 3.2 v1.r38p1" if "Mali" in spec.gpu
        else "OpenGL ES 3.2 V@0615.98 (GIT@0c393b63cf, I94e2bd5684, 1746191168) (Date:05/02/25)"
    )

    apk_sig = "dd9d4c174e0472d34b7fd34bd5924bc9" if is_ind else "b8e0cd5e295eee42f5860d3c86e483dd"
    if is_ind:
        lib_path = "/data/app/~~OlJmIW-Yzl-44x2WnJP4Nw==/com.garena.game.ffi-_eDk_pQQMiFk1YUeqwJBvQ==/lib/arm64"
        apk_path = f"{apk_sig}|/data/app/~~OlJmIW-Yzl-44x2WnJP4Nw==/com.garena.game.ffi-_eDk_pQQMiFk1YUeqwJBvQ==/base.apk"
    else:
        lib_path = "/data/app/~~vedwAbbHwtiShSYZg7WYSg==/com.dts.freefireth-wUl0d9zHDdl9ByuesHW2xQ==/lib/arm64"
        apk_path = f"{apk_sig}|/data/app/~~vedwAbbHwtiShSYZg7WYSg==/com.dts.freefireth-wUl0d9zHDdl9ByuesHW2xQ==/base.apk"

    return DeviceProfile(
        model=spec.model, brand=spec.brand, cpu=spec.cpu, gpu=spec.gpu,
        gpu_full=gpu_full, screen_w=spec.w, screen_h=spec.h, dpi=spec.dpi,
        ram_mb=spec.ram, is_arm64=spec.arm64, android_full=android_full,
        android_version=android_ver, api_level=api_level, operator=operator,
        network=network, sdk=sdk, mac=mac, device_id=device_id,
        android_id=android_id, uuid=uid, imei=imei,
        fingerprint=_hashlib.sha1(f"fp:{effective_seed}".encode()).hexdigest(),
        lang_code=lang_code, apk_sig=apk_sig, lib_path=lib_path,
        apk_path=apk_path, city=city, state_code=state_code, headers={},
    )


DEVICE_POOL: List[DeviceProfile] = [build_device("BD") for _ in range(500)]
_device_cursor = 0
_ACCOUNT_DEVICE_MAP: Dict[str, DeviceProfile] = {}
_ACCOUNT_IP_MAP: Dict[str, str] = {}


def get_next_device(region: str = "BD") -> DeviceProfile:
    global _device_cursor
    if region.upper() != "BD":
        return build_device(region)
    dev = DEVICE_POOL[_device_cursor % len(DEVICE_POOL)]
    _device_cursor += 1
    return dev


def get_device_for_account(uid: str, region: str = "BD") -> Tuple[DeviceProfile, str]:
    key = str(uid or "").strip()
    if key and key in _ACCOUNT_DEVICE_MAP:
        return _ACCOUNT_DEVICE_MAP[key], _ACCOUNT_IP_MAP.get(key) or _deterministic_ip(key, region)
    dev = build_device(region, key) if key else get_next_device(region)
    client_ip = _deterministic_ip(key, region) if key else pick_ip(region)
    if key:
        _ACCOUNT_DEVICE_MAP[key] = dev
        _ACCOUNT_IP_MAP[key] = client_ip
    return dev, client_ip


# ---------------------------------------------------------------------------
# Vault
# ---------------------------------------------------------------------------
VAULT_FILE = _os.path.join(_os.getcwd(), ".bcf_vault.json")


def _load_vault() -> List[Dict[str, Any]]:
    try:
        if not _os.path.exists(VAULT_FILE):
            return []
        with open(VAULT_FILE, "r", encoding="utf-8") as f:
            parsed = _json.load(f)
        if not isinstance(parsed, list):
            return []
        return [v for v in parsed if v and int(v.get("schema", 0)) >= 2 and v.get("uid") and v.get("password")]
    except Exception:
        return []


def _save_to_vault(acc: GeneratedAccount) -> None:
    try:
        vault = _load_vault()
        if any(v["uid"] == acc.uid or v["account_id"] == acc.account_id for v in vault):
            return
        vault.append({
            "schema": 2, "uid": acc.uid, "password": acc.password,
            "name": acc.name, "region": acc.region,
            "account_id": acc.account_id, "open_id": acc.open_id,
            "access_token": acc.access_token,
            "created_at": acc.created_at,
        })
        vault = vault[-200:]
        with open(VAULT_FILE, "w", encoding="utf-8") as f:
            _json.dump(vault, f, indent=2)
    except Exception:
        pass


def remove_account_from_vault(uid_or_account_id: str) -> None:
    try:
        vault = _load_vault()
        target = str(uid_or_account_id or "").strip()
        if not target:
            return
        nxt = [v for v in vault if v["uid"] != target and v["account_id"] != target]
        if len(nxt) != len(vault):
            with open(VAULT_FILE, "w", encoding="utf-8") as f:
                _json.dump(nxt, f, indent=2)
    except Exception:
        pass


def get_vault_stats() -> Dict[str, Any]:
    vault = _load_vault()
    regions: Dict[str, int] = {}
    for v in vault:
        r = v.get("region", "?")
        regions[r] = regions.get(r, 0) + 1
    return {"count": len(vault), "regions": regions}


def clear_vault() -> int:
    vault = _load_vault()
    count = len(vault)
    try:
        if _os.path.exists(VAULT_FILE):
            with open(VAULT_FILE, "w", encoding="utf-8") as f:
                f.write("[]")
    except Exception:
        pass
    return count


def is_ban_indicator(raw: Any) -> bool:
    s = raw.decode("latin1", errors="ignore") if isinstance(raw, (bytes, bytearray)) else str(raw or "")
    s = s.lower()
    return any(k in s for k in (
        "protection bypass", "account banned", "suspended",
        "frozen", "cheat", "permanently banned",
    ))


# ---------------------------------------------------------------------------
# Rarity
# ---------------------------------------------------------------------------
RARITY_SCORE_THRESHOLD = 8

_PATTERNS: Dict[str, Tuple[re.Pattern, int]] = {
    "R4": (re.compile(r"(\d)\1{3,}"), 5),
    "R3": (re.compile(r"(\d)\1\1(\d)\2\2"), 4),
    "S5": (re.compile(r"(12345|23456|34567|45678|56789)"), 6),
    "S4": (re.compile(r"(0123|1234|2345|3456|4567|5678|6789|9876|8765|7654|6543|5432|4321|3210)"), 5),
    "P6": (re.compile(r"^(\d)(\d)(\d)\3\2\1$"), 7),
    "P4": (re.compile(r"^(\d)(\d)\2\1$"), 5),
    "SPH": (re.compile(r"(69|420|1337|007)"), 6),
    "SPM": (re.compile(r"(100|200|300|400|500|666|777|888|999)"), 4),
    "QD": (re.compile(r"(1111|2222|3333|4444|5555|6666|7777|8888|9999|0000)"), 6),
    "MH": (re.compile(r"^(\d{2,3})\1$"), 5),
    "MM": (re.compile(r"(\d{2})0\1"), 4),
    "GD": (re.compile(r"1618|0618"), 5),
    "ULTRA_R4": (re.compile(r"(\d)\1{5,}"), 10),
    "ULTRA_PAL": (re.compile(r"^(\d)(\d)(\d)\2\1$"), 8),
    "ULTRA_MIRROR": (re.compile(r"^(\d{3})(\d{3})\1$"), 9),
    "ULTRA_SEQ": (re.compile(r"(012345|123456|234567|345678|456789|987654|876543|765432|654321)"), 8),
    "ULTRA_QUAD": (re.compile(r"(\d{4})\1"), 8),
    "ULTRA_BINARY": (re.compile(r"^[01]+$"), 7),
    "ULTRA_REPEAT": (re.compile(r"(\d{2})\1\1"), 7),
}


def check_rarity(account_id: str) -> Dict[str, Any]:
    if not account_id or account_id == "N/A":
        return {"is_rare": False, "rarity": "NORMAL", "reason": "", "score": 0, "patterns": []}
    score = 0
    found: List[str] = []
    for ptype, (rx, pts) in _PATTERNS.items():
        if rx.search(account_id):
            score += pts
            found.append(ptype)
    digits = [int(c) for c in account_id if c.isdigit()]
    if len(set(digits)) == 1 and len(digits) >= 4:
        bonus = min(len(digits) * 2, 12)
        score += bonus
        found.append(f"UNIFORM(+{bonus})")
    if len(digits) >= 4:
        diffs = [digits[i] - digits[i - 1] for i in range(1, len(digits))]
        if len(set(diffs)) == 1:
            bonus = min(abs(diffs[0]) * 2, 10)
            score += bonus
            found.append(f"ARITHMETIC(+{bonus})")
    if len(account_id) <= 8 and account_id.isdigit():
        n = int(account_id)
        if n < 1_000_000:
            score += 8; found.append("LOW_ID(<1M)")
        elif n < 10_000_000:
            score += 5; found.append("LOW_ID(<10M)")
        elif n < 100_000_000:
            score += 3; found.append("LOW_ID(<100M)")
    if account_id.isdigit() and account_id:
        score += 2; found.append("CLEAN_DIGIT")
    if len(account_id) >= 3 and account_id == account_id[::-1]:
        score += 6; found.append("PALINDROME")
    if "888" in account_id or "999" in account_id:
        score += 5; found.append("TRIPLE_EIGHT_NINE")
    if "0000" in account_id:
        score += 7; found.append("QUAD_ZUY")
    if len(digits) >= 4:
        rising = all(digits[i] > digits[i - 1] for i in range(1, len(digits)))
        sinking = all(digits[i] < digits[i - 1] for i in range(1, len(digits)))
        if rising or sinking:
            bonus = min(len(digits) * 2, 10)
            score += bonus
            found.append(f"RISING_SINKING(+{bonus})")
    if score >= RARITY_SCORE_THRESHOLD:
        rarity = ("LEGENDARY" if score >= 20 else "MYTHIC" if score >= 16
                  else "EPIC" if score >= 12 else "RARE")
        return {"is_rare": True, "rarity": rarity, "reason": ",".join(found[:10]),
                "score": score, "patterns": found[:10]}
    return {"is_rare": False, "rarity": "NORMAL", "reason": "", "score": score, "patterns": []}


def generate_random_name(prefix: str) -> str:
    chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    return (prefix + "".join(random.choice(chars) for _ in range(6)))[:12]


# ---------------------------------------------------------------------------
# HTTP
# ---------------------------------------------------------------------------
class _Response:
    def __init__(self, status: int, body: bytes):
        self.status = status
        self._body = body

    @property
    def ok(self) -> bool:
        return 200 <= self.status < 300

    async def read(self) -> bytes:
        return self._body

    async def text(self) -> str:
        return self._body.decode("utf-8", errors="ignore")

    async def json(self) -> Any:
        try:
            return _json.loads(self._body.decode("utf-8", errors="ignore") or "{}")
        except Exception:
            return {}


async def fetch_with_timeout(url: str, *, method: str = "GET",
                             headers: Optional[Dict[str, str]] = None,
                             data: Optional[bytes] = None,
                             timeout_ms: int = 5000) -> Optional[_Response]:
    timeout = aiohttp.ClientTimeout(total=timeout_ms / 1000.0)
    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.request(method, url, headers=headers, data=data) as resp:
                body = await resp.read()
                return _Response(resp.status, body)
    except Exception:
        return None


# ---------------------------------------------------------------------------
# Onboarding (no bio signature)
# ---------------------------------------------------------------------------
SKILL_HOMOR = 5506
MINI_CLAIM_AVATAR = bytes.fromhex("27D278C557914A29991290FC2DC8F6D2")
MINI_CHOOSE_PIC = bytes.fromhex("9BB7A317CD235254FED71EC2EBA1E718")


def _extract_aes_key_iv(raw_map: Dict[int, bytes]) -> Tuple[Optional[bytes], Optional[bytes]]:
    for kf, vf in ((22, 23), (24, 25), (6, 7)):
        k = raw_map.get(kf)
        v = raw_map.get(vf)
        if k and len(k) == 16 and v and len(v) == 16:
            return k, v
    return None, None


def _extract_account_id_from_jwt(jwt_token: str) -> str:
    try:
        part = jwt_token.split(".")[1]
        padded = part + "=" * (-len(part) % 4)
        payload = _json.loads(base64.urlsafe_b64decode(padded).decode("utf-8"))
        aid = payload.get("account_id") or payload.get("AccountId")
        s = str(aid or "").strip()
        return s if re.match(r"^\d{5,16}$", s) else ""
    except Exception:
        return ""


def _valid_numeric_id(val: Any) -> str:
    s = str(val or "").strip()
    return s if re.match(r"^\d{5,16}$", s) and s != "0" else ""


async def _apply_newbie_onboarding(jwt_token: str, srv_url: str, rel_ver: str,
                                   natural_delay: bool = False) -> Dict[str, Any]:
    host = re.sub(r"^https?://", "", srv_url).split("/")[0]
    base_headers = {
        "authorization": f"Bearer {jwt_token}",
        "x-ga": "v1 1",
        "content-type": "application/x-www-form-urlencoded",
        "accept-encoding": "deflate, gzip",
        "releaseversion": rel_ver,
        "user-agent": "UnityPlayer/2022.3.47f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "accept": "*/*",
        "x-unity-version": "2022.3.47f1",
        "host": host,
    }
    if natural_delay:
        await _jitter_wait(60, 140)
    p1 = aes_encrypt(build_proto({1: 1}))
    r1, b1 = await asyncio.gather(
        fetch_with_timeout(f"{srv_url}/GiveAccountNewbieRoles",
                           method="POST", headers=base_headers, data=p1, timeout_ms=4500),
        fetch_with_timeout(f"{srv_url}/ClaimAvatarProficiencyAward",
                           method="POST", headers=base_headers, data=MINI_CLAIM_AVATAR, timeout_ms=4500),
    )
    await _jitter_wait(160 if natural_delay else 80, 280 if natural_delay else 140)
    p2 = aes_encrypt(build_proto({
        1: {1: 102000037},
        2: {1: 102000037, 2: 50462976, 3: 414929892933512066, 4: 0},
        6: {1: {1: 1, 2: 102000037, 3: {1: 3, 2: SKILL_HOMOR}, 6: "PRESET 1", 7: 1}},
        11: 1,
    }))
    r2, b2 = await asyncio.gather(
        fetch_with_timeout(f"{srv_url}/SelectPresetLoadout",
                           method="POST", headers=base_headers, data=p2, timeout_ms=4500),
        fetch_with_timeout(f"{srv_url}/ChooseHeadPic",
                           method="POST", headers=base_headers, data=MINI_CHOOSE_PIC, timeout_ms=4500),
    )
    return {
        "homer_ok": bool(r1 and r1.ok and r2 and r2.ok),
        "banner_ok": bool(b1 and b1.ok and b2 and b2.ok),
    }


def _build_login_fields(dev: DeviceProfile, stable_ip: str, reg_upper: str,
                        is_ind: bool, sync_str: str, open_id: str,
                        access_token: str, ver_cfg: VersionConfig) -> Dict[int, Any]:
    arm_bits = "64" if dev.is_arm64 else "32"
    base_common: Dict[int, Any] = {
        3: sync_str, 4: "free fire", 5: 1, 7: ver_cfg.client_version,
        8: dev.android_full, 9: "Handheld", 10: dev.operator,
        11: "CarrierDataNetwork", 12: dev.screen_w, 13: dev.screen_h,
        14: dev.dpi, 15: dev.cpu, 16: dev.ram_mb, 17: dev.gpu,
        18: dev.gpu_full, 19: f"Google|{dev.uuid}", 20: stable_ip,
        21: "en", 22: open_id, 24: "Handheld", 25: dev.model,
        26: "IND" if is_ind else reg_upper, 29: access_token, 30: 1,
        41: dev.operator, 42: dev.network,
        57: "7428b253defc164018c604a1ebbfebdf", 74: dev.lib_path,
        77: dev.apk_path, 78: 3, 79: 2, 81: arm_bits,
        83: ver_cfg.client_version_code, 85: 3, 86: "OpenGLES2",
        90: dev.city, 91: dev.state_code, 93: "android", 95: 111207,
        97: 1, 99: "4", 100: "4", 105: 1,
    }
    common_login: Dict[int, Any] = {
        **base_common,
        12: 1610, 13: 720, 23: "8", 60: 105308, 61: 77339,
        62: 2425, 64: 77467, 65: 105308, 66: 77467, 67: 105308,
        73: 2, 76: 1, 87: 4095, 88: 8, 92: 8275,
        94: "KqsHTykz1XBsfccARJSxYfdKw6dK6AInm/WiC1b9HlKGY07MKTY1Ox4IlqPSh0HL7zhh8rOXQaA5iQO8RQnaFYqWqVMogItwQCHAtpYtwIyhWJzQ",
        96: '{"cur_rate":[60,90,120],"support_etc2":false}',
        102: bytes.fromhex("4a00124f025c0f0231"),
        103: 1, 104: 44246,
        106: (
            "https://dl-tata.freefireind.in/live/ABHotUpdates/|https://core-tata.freefireind.in/live/ABHotUpdates/|dff941d41e6e3a9e76f05ed71fdc8d87"
            if is_ind else
            "https://dl-bs.ggpolarbear.com/live/ABHotUpdates/|https://core-bs.ggpolarbear.com/live/ABHotUpdates/|ac2c27398b1d5d95a4b6b6e04fa94066"
        ),
        107: "1.6168622e0868ddbd" if is_ind else "1.7808b26c4b1c200c",
    }
    return common_login


async def create_real_garena_account(region: str, name_prefix: str,
                                     password_prefix: str,
                                     natural_delay: bool = True
                                     ) -> Tuple[Optional[GeneratedAccount], Optional[str]]:
    _verify_runtime_token()
    reg_upper = region.upper()
    lang = REGION_LANG.get(reg_upper, "en")
    ver_cfg = await get_version_config(reg_upper)
    is_ind = reg_upper in ("IND", "IN")
    login_base = ver_cfg.server_url or f"https://{LOGIN_HOST}"

    reg_dev = build_device(reg_upper, str(uuid_mod.uuid4()))
    reg_ua = (
        f"GarenaMSDK/{reg_dev.sdk}({reg_dev.model};Android {reg_dev.android_version};"
        f"{lang};{reg_upper};app {ver_cfg.client_version} {ver_cfg.client_version_code};)"
    )
    try:
        rand_part = _rand_hex(16).upper()
        password = f"{password_prefix}_{rand_part}"
        payload = _json.dumps({
            "app_id": 100067, "client_type": 2,
            "password": password, "source": 2,
        }, separators=(",", ":"))
        signature = hmac.new(HEX_KEY, payload.encode("utf-8"), _hashlib.sha256).hexdigest()

        reg_resp = await fetch_with_timeout(
            "https://100067.connect.garena.com/api/v2/oauth/guest:register",
            method="POST",
            headers={
                "User-Agent": reg_ua,
                "Authorization": f"Signature {signature}",
                "Accept": "application/json",
                "Accept-Encoding": "gzip",
                "Connection": "Keep-Alive",
                "Content-Type": "application/json; charset=utf-8",
                "Host": "100067.connect.garena.com",
            },
            data=payload.encode("utf-8"), timeout_ms=6000,
        )
        if not reg_resp:
            return None, "guest:register network error"
        reg_json = await reg_resp.json()
        uid = str(reg_json.get("data", {}).get("uid") or "")
        if not reg_resp.ok or not uid:
            return None, f"guest:register HTTP {reg_resp.status} ({reg_json.get('error', 'unknown')})"

        dev, stable_ip = get_device_for_account(uid, reg_upper)
        coherent_ua = (
            f"GarenaMSDK/{dev.sdk}({dev.model};Android {dev.android_version};"
            f"{lang};{reg_upper};app {ver_cfg.client_version} {ver_cfg.client_version_code};)"
        )
        if natural_delay:
            await _jitter_wait(60, 140)

        tok_payload = _json.dumps({
            "client_id": 100067, "client_secret": HEX_KEY_STR,
            "client_type": 2, "device_id": dev.device_id,
            "password": password, "response_type": "token",
            "uid": int(uid),
        }, separators=(",", ":"))
        tok_sig = hmac.new(HEX_KEY, tok_payload.encode("utf-8"), _hashlib.sha256).hexdigest()
        tok_resp = await fetch_with_timeout(
            "https://100067.connect.garena.com/api/v2/oauth/guest/token:grant",
            method="POST",
            headers={
                "User-Agent": coherent_ua,
                "Authorization": f"Signature {tok_sig}",
                "Accept": "application/json",
                "Accept-Encoding": "gzip",
                "Connection": "Keep-Alive",
                "Content-Type": "application/json; charset=utf-8",
                "Host": "100067.connect.garena.com",
            },
            data=tok_payload.encode("utf-8"), timeout_ms=5500,
        )
        if not tok_resp:
            return None, "token/grant network error"
        tok_json = await tok_resp.json()
        open_id = tok_json.get("data", {}).get("open_id") or tok_json.get("open_id") or ""
        access_token = tok_json.get("data", {}).get("access_token") or tok_json.get("access_token") or ""
        if not tok_resp.ok or not open_id or not access_token:
            return None, f"token/grant HTTP {tok_resp.status}"

        if natural_delay:
            await _jitter_wait(60, 130)
        now = datetime.now(timezone.utc)
        sync_ts = int(now.timestamp())
        sync_str = now.strftime("%Y-%m-%d %H:%M:%S")

        name = generate_random_name(name_prefix)
        for attempt in range(2):
            reg_proto = build_proto({
                1: name, 2: access_token, 3: open_id, 5: 102000007,
                6: 4, 7: 1, 13: 1, 14: encode_f14(open_id),
                15: lang, 16: 1, 22: FIELD_22,
            })
            mr = await fetch_with_timeout(
                f"{login_base}/MajorRegister",
                method="POST",
                headers={
                    "User-Agent": "UnityPlayer/2022.3.47f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
                    "Authorization": f"Bearer {access_token}",
                    "Accept-Encoding": "deflate, gzip",
                    "X-GA": "v1 1",
                    "X-GA-SV": str(sync_ts),
                    "ReleaseVersion": ver_cfg.release_version,
                    "Content-Type": "application/x-www-form-urlencoded",
                    "X-Unity-Version": "2022.3.47f1",
                },
                data=aes_encrypt(reg_proto), timeout_ms=5500,
            )
            mr_text = await mr.text() if mr else ""
            if mr and mr.ok and "DIRTY_NAME" not in mr_text:
                break
            name = f"PLR{_rand_digits(6)}"[:12]

        if natural_delay:
            await _jitter_wait(120, 220)
        login_fields = _build_login_fields(
            dev, stable_ip, reg_upper, is_ind, sync_str, open_id, access_token, ver_cfg
        )
        login_payload = aes_encrypt(build_proto(login_fields))
        ml_headers = {
            "User-Agent": "UnityPlayer/2022.3.47f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "Accept": "*/*", "Accept-Encoding": "deflate, gzip",
            "X-GA-SV": str(sync_ts), "X-GA": "v1 1",
            "ReleaseVersion": ver_cfg.release_version,
            "Content-Type": "application/x-www-form-urlencoded",
            "X-Unity-Version": "2022.3.47f1",
        }
        ml1 = await fetch_with_timeout(f"{login_base}/MajorLogin",
                                       method="POST", headers=ml_headers,
                                       data=login_payload, timeout_ms=5500)
        if not ml1:
            return None, "MajorLogin #1 network error"
        ml1_buf = await ml1.read()
        if is_ban_indicator(ml1_buf):
            return None, "Garena returned account protection / ban indicator on MajorLogin"
        t1 = parse_proto_response(ml1_buf)
        r1_raw = parse_proto_raw_bytes(ml1_buf)
        jwt_token = t1.get(8) if isinstance(t1.get(8), str) else ""
        if not jwt_token:
            err_body = re.sub(r"[^\x20-\x7E]", "", ml1_buf.decode("utf-8", errors="ignore"))[:120]
            return None, f"MajorLogin HTTP {ml1.status}" + (f": {err_body}" if err_body else " (no JWT returned)")

        raw_srv = t1.get(10) if isinstance(t1.get(10), str) else ""
        account_id = _extract_account_id_from_jwt(jwt_token) or _valid_numeric_id(t1.get(1))
        aes_buf, iv_buf = _extract_aes_key_iv(r1_raw)
        server_time = t1.get(21) if isinstance(t1.get(21), int) else int(_time.time())

        if not raw_srv or not raw_srv.startswith("http"):
            region_code = "RU" if reg_upper == "CIS" else reg_upper
            await fetch_with_timeout(
                f"{login_base}/ChooseRegion",
                method="POST",
                headers={**ml_headers, "Authorization": f"Bearer {jwt_token}"},
                data=aes_encrypt(build_proto({1: region_code})), timeout_ms=4500,
            )
            await _jitter_wait(550 if natural_delay else 350, 850 if natural_delay else 550)
            now2 = datetime.now(timezone.utc)
            sync_ts2 = int(now2.timestamp())
            sync_str2 = now2.strftime("%Y-%m-%d %H:%M:%S")
            ml_headers = {**ml_headers, "X-GA-SV": str(sync_ts2)}
            login_payload = aes_encrypt(build_proto(_build_login_fields(
                dev, stable_ip, reg_upper, is_ind, sync_str2, open_id, access_token, ver_cfg
            )))
            ml2 = await fetch_with_timeout(f"{login_base}/MajorLogin",
                                           method="POST", headers=ml_headers,
                                           data=login_payload, timeout_ms=5500)
            if not ml2:
                return None, "MajorLogin #2 network error"
            ml2_buf = await ml2.read()
            if is_ban_indicator(ml2_buf):
                return None, "Garena returned account protection / ban indicator on MajorLogin #2"
            t2 = parse_proto_response(ml2_buf)
            r2_raw = parse_proto_raw_bytes(ml2_buf)
            if isinstance(t2.get(8), str) and t2[8]:
                jwt_token = t2[8]
            if isinstance(t2.get(10), str) and t2[10]:
                raw_srv = t2[10]
            account_id = _extract_account_id_from_jwt(jwt_token) or _valid_numeric_id(t2.get(1)) or account_id
            pair2 = _extract_aes_key_iv(r2_raw)
            if pair2[0]:
                aes_buf = pair2[0]
            if pair2[1]:
                iv_buf = pair2[1]
            if isinstance(t2.get(21), int):
                server_time = t2[21]

        srv_url = (raw_srv if raw_srv.startswith("http") else f"https://{raw_srv}").rstrip("/") if raw_srv else (
            CLIENTBP_IND if is_ind else CLIENTBP_MAIN
        )
        aes_ak = aes_buf.hex() if aes_buf else ""
        iv_i = iv_buf.hex() if iv_buf else ""
        functional_addrs = ""
        informational_addrs = ""
        level = 1
        exp = 0
        real_nickname = name

        gld = await fetch_with_timeout(
            f"{srv_url}/GetLoginData",
            method="POST",
            headers={**ml_headers, "Authorization": f"Bearer {jwt_token}"},
            data=login_payload, timeout_ms=5500,
        )
        if gld and gld.ok:
            gtree = parse_proto_response(await gld.read())
            if isinstance(gtree.get(4), str) and gtree[4]:
                real_nickname = gtree[4]
            if isinstance(gtree.get(6), int):
                level = gtree[6]
            if isinstance(gtree.get(7), int):
                exp = gtree[7]
            if isinstance(gtree.get(14), str):
                functional_addrs = gtree[14]
            if isinstance(gtree.get(32), str):
                informational_addrs = gtree[32]

        onboard = await _apply_newbie_onboarding(jwt_token, srv_url, ver_cfg.release_version,
                                                 natural_delay)
        if not account_id:
            return None, "Missing account_id in MajorLogin response"
        r = check_rarity(account_id)
        login_host = re.sub(r"^https?://", "", login_base).split("/")[0]
        acc = GeneratedAccount(
            uid=uid, password=password, name=real_nickname, region=reg_upper,
            account_id=account_id, jwt_token=jwt_token, server_url=srv_url,
            login_host=login_host, functional_addrs=functional_addrs,
            informational_addrs=informational_addrs, aes_ak=aes_ak, iv_i=iv_i,
            server_time=server_time, client_version=ver_cfg.client_version,
            client_version_code=ver_cfg.client_version_code,
            release_version=ver_cfg.release_version,
            homer_ok=onboard["homer_ok"], banner_ok=onboard["banner_ok"],
            level=level, exp=exp, access_token=access_token, open_id=open_id,
            device_model=dev.model, device_id=dev.device_id,
            created_at=datetime.now(timezone.utc).isoformat(),
            rarity=r["rarity"], rarity_score=r["score"],
            patterns=r["patterns"], rarity_reason=r["reason"],
            source_mode="live",
        )
        _save_to_vault(acc)
        return acc, None
    except Exception as e:
        return None, str(e) or "Garena registration error"


async def login_existing_account(uid: str, password: str, region: str = "BD",
                                 cached_auth: Optional[Dict[str, str]] = None
                                 ) -> Optional[Dict[str, Any]]:
    _verify_runtime_token()
    reg_upper = region.upper()
    dev, client_ip = get_device_for_account(uid, reg_upper)
    ver_cfg = await get_version_config(reg_upper)
    lang = REGION_LANG.get(reg_upper, "en")
    is_ind = reg_upper in ("IND", "IN")
    login_base = ver_cfg.server_url or f"https://{LOGIN_HOST}"
    coherent_ua = (
        f"GarenaMSDK/{dev.sdk}({dev.model};Android {dev.android_version};"
        f"{lang};{reg_upper};app {ver_cfg.client_version} {ver_cfg.client_version_code};)"
    )

    async def grant_token() -> Tuple[str, str, bool]:
        for attempt in range(3):
            if attempt > 0:
                await _jitter_wait(1100 * attempt, 1700 * attempt)
            if re.match(r"^\d+$", uid):
                tok_payload = _json.dumps({
                    "client_id": 100067, "client_secret": HEX_KEY_STR,
                    "client_type": 2, "device_id": dev.device_id,
                    "password": password, "response_type": "token",
                    "uid": int(uid),
                }, separators=(",", ":"))
                tok_sig = hmac.new(HEX_KEY, tok_payload.encode("utf-8"), _hashlib.sha256).hexdigest()
                v2 = await fetch_with_timeout(
                    "https://100067.connect.garena.com/api/v2/oauth/guest/token:grant",
                    method="POST",
                    headers={
                        "User-Agent": coherent_ua,
                        "Authorization": f"Signature {tok_sig}",
                        "Accept": "application/json",
                        "Accept-Encoding": "gzip",
                        "Connection": "Keep-Alive",
                        "Content-Type": "application/json; charset=utf-8",
                        "Host": "100067.connect.garena.com",
                    },
                    data=tok_payload.encode("utf-8"), timeout_ms=5500,
                )
                if v2:
                    if v2.status == 429:
                        continue
                    v2_raw = (await v2.read()).decode("utf-8", errors="ignore")
                    if is_ban_indicator(v2_raw):
                        remove_account_from_vault(uid)
                        return "", "", True
                    try:
                        v2_json = _json.loads(v2_raw)
                    except Exception:
                        v2_json = {}
                    oid = v2_json.get("data", {}).get("open_id") or v2_json.get("open_id") or ""
                    tok = v2_json.get("data", {}).get("access_token") or v2_json.get("access_token") or ""
                    if v2.ok and oid and tok:
                        return oid, tok, False

            body = "&".join([
                f"uid={uid}", f"password={password}",
                "response_type=token", "client_type=2",
                f"client_secret={HEX_KEY_STR}", "client_id=100067",
            ])
            tok_resp = await fetch_with_timeout(
                "https://100067.connect.garena.com/oauth/guest/token/grant",
                method="POST",
                headers={
                    "Host": "100067.connect.garena.com",
                    "Content-Type": "application/x-www-form-urlencoded",
                    "Accept-Encoding": "gzip, deflate, br",
                    "User-Agent": coherent_ua,
                },
                data=body.encode("utf-8"), timeout_ms=5500,
            )
            if not tok_resp:
                continue
            if tok_resp.status == 429:
                continue
            raw = (await tok_resp.read()).decode("utf-8", errors="ignore")
            if is_ban_indicator(raw):
                remove_account_from_vault(uid)
                return "", "", True
            try:
                j = _json.loads(raw)
            except Exception:
                j = {}
            oid = j.get("open_id") or ""
            tok = j.get("access_token") or ""
            if tok_resp.ok and oid and tok:
                return oid, tok, False
        return "", "", False

    try:
        open_id = (cached_auth or {}).get("open_id", "")
        access_token = (cached_auth or {}).get("access_token", "")
        if not open_id or not access_token:
            oid, tok, banned = await grant_token()
            if banned:
                return {"banned": True}
            open_id, access_token = oid, tok
        if not open_id or not access_token:
            return None

        async def attempt_major_login(oid: str, tok: str) -> Dict[str, Any]:
            now = datetime.now(timezone.utc)
            sync_ts = int(now.timestamp())
            sync_str = now.strftime("%Y-%m-%d %H:%M:%S")
            fields = _build_login_fields(
                dev, client_ip, reg_upper, is_ind, sync_str, oid, tok, ver_cfg
            )
            payload = aes_encrypt(build_proto(fields))
            headers = {
                "User-Agent": "UnityPlayer/2022.3.47f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
                "Accept": "*/*", "Accept-Encoding": "deflate, gzip",
                "X-GA-SV": str(sync_ts), "X-GA": "v1 1",
                "ReleaseVersion": ver_cfg.release_version,
                "Content-Type": "application/x-www-form-urlencoded",
                "X-Unity-Version": "2022.3.47f1",
            }
            ml = await fetch_with_timeout(f"{login_base}/MajorLogin",
                                          method="POST", headers=headers,
                                          data=payload, timeout_ms=5500)
            if not ml:
                return {"banned": False, "t": {}, "r_raw": {}, "jwt": "", "headers": headers, "payload": payload}
            buf = await ml.read()
            if is_ban_indicator(buf) or ml.status == 403:
                return {"banned": True}
            t = parse_proto_response(buf)
            r_raw = parse_proto_raw_bytes(buf)
            jwt_token = t.get(8) if isinstance(t.get(8), str) else ""
            return {"banned": False, "t": t, "r_raw": r_raw, "jwt": jwt_token,
                    "headers": headers, "payload": payload}

        ml_res = await attempt_major_login(open_id, access_token)
        if not ml_res.get("banned") and not ml_res.get("jwt") and (cached_auth or {}).get("access_token"):
            fresh = await grant_token()
            if fresh[2]:
                remove_account_from_vault(uid)
                return {"banned": True}
            if fresh[0] and fresh[1]:
                open_id, access_token = fresh[0], fresh[1]
                ml_res = await attempt_major_login(open_id, access_token)
        if ml_res.get("banned"):
            remove_account_from_vault(uid)
            return {"banned": True}
        jwt_token = ml_res.get("jwt", "")
        if not jwt_token:
            return None
        t = ml_res["t"]
        r_raw = ml_res["r_raw"]
        headers = ml_res["headers"]
        payload = ml_res["payload"]
        raw_srv = t.get(10) if isinstance(t.get(10), str) else ""
        srv_url = (raw_srv if raw_srv.startswith("http") else f"https://{raw_srv}").rstrip("/") if raw_srv else (
            CLIENTBP_IND if is_ind else CLIENTBP_MAIN
        )
        account_id = _extract_account_id_from_jwt(jwt_token) or _valid_numeric_id(t.get(1))
        if not account_id:
            return None
        aes_buf, iv_buf = _extract_aes_key_iv(r_raw)
        aes_ak = aes_buf.hex() if aes_buf else ""
        iv_i = iv_buf.hex() if iv_buf else ""
        server_time = t.get(21) if isinstance(t.get(21), int) else int(_time.time())
        functional_addrs = ""
        informational_addrs = ""
        nickname = ""
        level = 2
        exp = 0
        gld = await fetch_with_timeout(
            f"{srv_url}/GetLoginData",
            method="POST",
            headers={**headers, "Authorization": f"Bearer {jwt_token}"},
            data=payload, timeout_ms=5500,
        )
        if gld and gld.ok:
            gtree = parse_proto_response(await gld.read())
            if isinstance(gtree.get(4), str) and gtree[4]:
                nickname = gtree[4]
            if isinstance(gtree.get(6), int):
                level = gtree[6]
            if isinstance(gtree.get(7), int):
                exp = gtree[7]
            if isinstance(gtree.get(14), str):
                functional_addrs = gtree[14]
            if isinstance(gtree.get(32), str):
                informational_addrs = gtree[32]
        login_host = re.sub(r"^https?://", "", login_base).split("/")[0]
        return {
            "account_id": account_id, "jwt_token": jwt_token,
            "access_token": access_token, "open_id": open_id,
            "server_url": srv_url, "login_host": login_host,
            "functional_addrs": functional_addrs,
            "informational_addrs": informational_addrs,
            "aes_ak": aes_ak, "iv_i": iv_i, "server_time": server_time,
            "client_version": ver_cfg.client_version,
            "client_version_code": ver_cfg.client_version_code,
            "release_version": ver_cfg.release_version,
            "nickname": nickname or None, "level": level, "exp": exp,
        }
    except Exception:
        return None


async def _login_from_vault(reg: str, needed: int,
                            exclude_ids: Optional[Set[str]] = None,
                            on_progress=None) -> List[GeneratedAccount]:
    vault = [v for v in _load_vault()
             if v.get("region") == reg and (not exclude_ids or v["account_id"] not in exclude_ids)]
    if not vault:
        return []
    results: List[GeneratedAccount] = []
    cursor = len(vault) - 1
    lock = asyncio.Lock()
    worker_count = min(4, needed, len(vault))

    async def worker():
        nonlocal cursor
        while True:
            async with lock:
                if len(results) >= needed:
                    return
                idx = cursor
                cursor -= 1
            if idx < 0:
                return
            rec = vault[idx]
            if not rec or (exclude_ids and rec["account_id"] in exclude_ids):
                continue
            logged = await login_existing_account(
                rec["uid"], rec["password"], reg,
                {"open_id": rec.get("open_id", ""), "access_token": rec.get("access_token", "")},
            )
            if logged and logged.get("banned"):
                continue
            if not logged:
                logged = await login_existing_account(rec["uid"], rec["password"], reg)
            if not logged or logged.get("banned") or not logged.get("jwt_token"):
                continue
            acc_id = logged.get("account_id") or rec["account_id"]
            if (exclude_ids and acc_id in exclude_ids) or len(results) >= needed:
                continue
            if exclude_ids is not None:
                exclude_ids.add(acc_id)
            dev, _ = get_device_for_account(rec["uid"], reg)
            r = check_rarity(acc_id)
            gacc = GeneratedAccount(
                uid=rec["uid"], password=rec["password"],
                name=logged.get("nickname") or rec["name"], region=reg,
                account_id=acc_id, jwt_token=logged["jwt_token"],
                server_url=logged["server_url"], login_host=logged.get("login_host"),
                functional_addrs=logged.get("functional_addrs", ""),
                informational_addrs=logged.get("informational_addrs", ""),
                aes_ak=logged.get("aes_ak", ""), iv_i=logged.get("iv_i", ""),
                server_time=logged.get("server_time", 0),
                client_version=logged["client_version"],
                client_version_code=logged["client_version_code"],
                release_version=logged["release_version"],
                homer_ok=True, banner_ok=True,
                level=logged.get("level", 2), exp=logged.get("exp", 0),
                access_token=logged["access_token"], open_id=logged["open_id"],
                device_model=dev.model, device_id=dev.device_id,
                created_at=rec["created_at"], rarity=r["rarity"],
                rarity_score=r["score"], patterns=r["patterns"],
                rarity_reason=r["reason"], source_mode="live",
            )
            results.append(gacc)
            if on_progress:
                on_progress(gacc)

    await asyncio.gather(*[worker() for _ in range(worker_count)])
    return results


async def generate_batch(count: int, name_prefix: str = "BCF",
                         password_prefix: str = "BCFpass",
                         region: str = "BD",
                         on_progress=None,
                         exclude_ids: Optional[Set[str]] = None,
                         natural_delay: bool = True) -> Dict[str, Any]:
    _verify_runtime_token()
    reg = region.upper()
    if reg not in REGION_LANG:
        return {"success": False, "error": f"Invalid region. Allowed: {', '.join(REGION_LANG)}"}
    safe_count = max(1, min(50, int(count)))
    t0 = _time.time()
    accounts: List[GeneratedAccount] = []
    errors: List[str] = []
    rate_limited = False
    exclude = exclude_ids if exclude_ids is not None else set()
    concurrency = min(safe_count, 2 if natural_delay else 3)
    next_idx = [0]
    idx_lock = asyncio.Lock()

    async def worker(worker_index: int):
        nonlocal rate_limited
        if worker_index > 0:
            await _jitter_wait(
                (180 * worker_index) if natural_delay else (50 * worker_index),
                (340 * worker_index) if natural_delay else (100 * worker_index),
            )
        while True:
            if rate_limited:
                break
            async with idx_lock:
                idx = next_idx[0]
                next_idx[0] += 1
            if idx >= safe_count:
                break
            created = None
            last_err = ""
            for attempt in range(3):
                if attempt > 0:
                    wait_ms = 1400 if "429" in last_err else (550 + attempt * 250 if "503" in last_err else 280)
                    await asyncio.sleep(wait_ms / 1000.0)
                acc, err = await create_real_garena_account(
                    reg, name_prefix, password_prefix, natural_delay
                )
                if acc:
                    created = acc
                    break
                last_err = err or ""
                if "429" in last_err:
                    rate_limited = True
                    break
            if created:
                accounts.append(created)
                exclude.add(created.account_id)
                if on_progress:
                    on_progress(len(accounts), safe_count, created)
            elif last_err:
                errors.append(last_err)

    await asyncio.gather(*[worker(i) for i in range(concurrency)])

    backfill = 0
    while not rate_limited and len(accounts) < safe_count and backfill < safe_count:
        backfill += 1
        await _jitter_wait(180, 320)
        acc, err = await create_real_garena_account(
            reg, name_prefix, password_prefix, natural_delay
        )
        if acc:
            accounts.append(acc)
            exclude.add(acc.account_id)
            if on_progress:
                on_progress(len(accounts), safe_count, acc)
        elif err:
            errors.append(err)
            if "429" in err:
                rate_limited = True

    if len(accounts) < safe_count:
        recovered = await _login_from_vault(
            reg, safe_count - len(accounts), exclude,
            lambda acc: (accounts.append(acc),
                         on_progress(len(accounts), safe_count, acc) if on_progress else None),
        )
        if recovered and len(accounts) >= safe_count:
            errors.clear()
    if len(accounts) >= safe_count:
        errors.clear()
    elapsed = _time.time() - t0
    if not accounts:
        return {
            "success": False,
            "error": errors[0] if errors else "Garena API did not return any live accounts",
            "total_requested": safe_count, "total_created": 0, "accounts": [],
        }
    return {
        "success": True,
        "total_requested": safe_count,
        "total_created": len(accounts),
        "accounts": [asdict(a) for a in accounts],
        "errors": errors,
        "device_pool_size": len(DEVICE_POOL),
        "ua_pool_size": len(USER_AGENTS_POOL),
        "release_ver": RELEASE_VER,
        "game_version": GAME_VERSION,
        "elapsed_seconds": round(elapsed, 2),
        "throughput_acc_per_sec": round(len(accounts) / elapsed, 2) if elapsed > 0 else len(accounts),
    }


def get_pool_info() -> Dict[str, Any]:
    _verify_runtime_token()
    return {
        "device_pool_size": len(DEVICE_POOL),
        "ua_pool_size": len(USER_AGENTS_POOL),
        "supported_regions": list(REGION_LANG.keys()),
        "release_ver": RELEASE_VER,
        "game_version": GAME_VERSION,
        "rarity_threshold": RARITY_SCORE_THRESHOLD,
    }


# ===========================================================================
#  TERMINAL UI
# ===========================================================================
RARITY_COLOR = {
    "LEGENDARY": C.FUCHSIA,
    "MYTHIC": C.ORANGE,
    "EPIC": C.PINK,
    "RARE": C.AMBER,
    "NORMAL": C.GRAY,
}


def cprint(s: str = "", end: str = "\n") -> None:
    print(s, end=end)


def hr(char: str = "─", color: str = C.DGRAY) -> None:
    w = min(term_width() - 2, 78)
    cprint(f"  {color}{char * w}{C.RST}")


def section(title: str, color: str = C.CYAN) -> None:
    cprint()
    cprint(f"  {color}{C.B}▌ {title}{C.RST}")
    hr("─", C.DGRAY)


def ask(label: str, default: str = "", color: str = C.SKY) -> str:
    prompt = f"  {color}▸{C.RST} {C.WHITE}{label}{C.RST}"
    if default:
        prompt += f" {C.DGRAY}[{default}]{C.RST}"
    prompt += f" {C.CYAN}›{C.RST} "
    try:
        val = input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return default
    return val or default


def ask_int(label: str, default: int, lo: int, hi: int, color: str = C.SKY) -> int:
    while True:
        raw = ask(label, str(default), color)
        try:
            n = int(raw)
            if lo <= n <= hi:
                return n
            cprint(f"  {C.RED}✗ Must be between {lo} and {hi}{C.RST}")
        except ValueError:
            cprint(f"  {C.RED}✗ Enter a number{C.RST}")


def ask_choice(label: str, options: List[str], default_index: int = 0,
               color: str = C.SKY) -> str:
    cprint()
    cprint(f"  {color}{C.B}{label}{C.RST}")
    for i, opt in enumerate(options, 1):
        marker = f"{C.LIME}●{C.RST}" if (i - 1) == default_index else f"{C.DGRAY}○{C.RST}"
        cprint(f"    {marker} {C.WHITE}[{i}]{C.RST} {opt}")
    while True:
        raw = ask("Select", str(default_index + 1), color)
        try:
            n = int(raw)
            if 1 <= n <= len(options):
                return options[n - 1]
            cprint(f"  {C.RED}✗ Choose 1–{len(options)}{C.RST}")
        except ValueError:
            cprint(f"  {C.RED}✗ Enter a number{C.RST}")


def ask_yes_no(label: str, default: bool = True) -> bool:
    d = "Y/n" if default else "y/N"
    raw = ask(f"{label} {C.DGRAY}[{d}]{C.RST}", "", C.SKY).lower()
    if not raw:
        return default
    return raw in ("y", "yes", "1", "true")


SPINNER_FRAMES = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]


async def animate_banner(seconds: float = 1.8) -> None:
    if not _sys.stdout.isatty():
        return
    frames = 28
    delay = seconds / frames
    for i in range(frames):
        clear()
        pulse = (i % 6) < 3
        _sys.stdout.write("\033[H" + banner_frame(i * 1.3, pulse=pulse) + "\n")
        _sys.stdout.flush()
        await asyncio.sleep(delay)
    clear()
    _sys.stdout.write("\033[H" + banner_frame(0, pulse=True) + "\n")
    _sys.stdout.flush()


async def animate_loading(text: str, seconds: float = 1.2) -> None:
    if not _sys.stdout.isatty():
        await asyncio.sleep(seconds)
        return
    frames = max(6, int(seconds / 0.06))
    for i in range(frames):
        sp = SPINNER_FRAMES[i % len(SPINNER_FRAMES)]
        _sys.stdout.write(f"\r  {C.MAGENTA}{sp}{C.RST} {C.WHITE}{text}{C.RST}   ")
        _sys.stdout.flush()
        await asyncio.sleep(0.06)
    _sys.stdout.write("\r" + " " * (len(text) + 12) + "\r")
    _sys.stdout.flush()


def _bar(progress: float, width: int = 34) -> str:
    progress = max(0.0, min(1.0, progress))
    filled = int(round(progress * width))
    if filled <= 0:
        fill = ""
    else:
        grad = [C.CYAN, C.SKY, C.BLUE, C.INDIGO, C.PURPLE, C.MAGENTA, C.FUCHSIA, C.PINK]
        seg = []
        for j in range(filled):
            col = grad[min(int((j / max(1, width - 1)) * (len(grad) - 1)), len(grad) - 1)]
            seg.append(f"{col}█{C.RST}")
        fill = "".join(seg)
    empty = f"{C.DGRAY}{'░' * (width - filled)}{C.RST}"
    return f"{fill}{empty}"


class ProgressUI:
    def __init__(self, total: int):
        self.total = total
        self.done = 0
        self.t0 = _time.time()
        self._last_line_len = 0
        self._anim_task: Optional[asyncio.Task] = None
        self._status = "Initializing..."
        self._running = False

    def start(self):
        self._running = True
        self._anim_task = asyncio.create_task(self._animate())

    async def _animate(self):
        idx = 0
        while self._running:
            p = self.done / max(1, self.total)
            elapsed = _time.time() - self.t0
            sp = SPINNER_FRAMES[idx % len(SPINNER_FRAMES)]
            idx += 1
            line = (
                f"  {sp} {C.WHITE}{self._status}{C.RST}  "
                f"{_bar(p)}  "
                f"{C.LIME}{self.done}{C.RST}/{C.WHITE}{self.total}{C.RST}  "
                f"{C.DGRAY}{elapsed:5.1f}s{C.RST}"
            )
            pad = max(0, self._last_line_len - len(line))
            _sys.stdout.write("\r" + line + " " * pad)
            _sys.stdout.flush()
            self._last_line_len = len(line)
            await asyncio.sleep(0.08)

    def update(self, done: int, status: Optional[str] = None):
        self.done = done
        if status:
            self._status = status

    async def stop(self, final_status: Optional[str] = None):
        self._running = False
        if self._anim_task:
            try:
                await self._anim_task
            except Exception:
                pass
        if final_status:
            self._status = final_status
        _sys.stdout.write("\r" + " " * (self._last_line_len + 2) + "\r")
        _sys.stdout.flush()


def print_account_card(acc: Dict[str, Any], idx: int) -> None:
    rarity = acc.get("rarity", "NORMAL")
    rc = RARITY_COLOR.get(rarity, C.GRAY)
    score = acc.get("rarity_score", 0)
    cprint()
    cprint(f"  {C.DGRAY}┌{'─' * 66}{C.RST}")
    cprint(f"  {C.DGRAY}│{C.RST} {C.B}#{idx}{C.RST}  {C.WHITE}{acc.get('name', '?')}{C.RST}  "
           f"{rc}◆ {rarity}{C.RST} {C.DGRAY}{f'({score})' if score else ''}{C.RST}")
    cprint(f"  {C.DGRAY}│{C.RST} {C.GRAY}Account ID{C.RST}  {C.CYAN}{acc.get('account_id', '?')}{C.RST}   "
           f"{C.GRAY}Region{C.RST} {C.AMBER}{acc.get('region', '?')}{C.RST}")
    cprint(f"  {C.DGRAY}│{C.RST} {C.GRAY}UID{C.RST}         {C.WHITE}{acc.get('uid', '?')}{C.RST}")
    cprint(f"  {C.DGRAY}│{C.RST} {C.GRAY}Password{C.RST}    {C.WHITE}{acc.get('password', '?')}{C.RST}")
    cprint(f"  {C.DGRAY}│{C.RST} {C.GRAY}Device{C.RST}      {C.SKY}{acc.get('device_model', '?')}{C.RST}")
    if acc.get("rarity_reason"):
        cprint(f"  {C.DGRAY}│{C.RST} {C.GRAY}Patterns{C.RST}    {C.PURPLE}{acc.get('rarity_reason')}{C.RST}")
    cprint(f"  {C.DGRAY}└{'─' * 66}{C.RST}")


def print_credits_line(acc: Dict[str, Any]) -> None:
    cprint(f"    {C.DGRAY}UID:Pass ›{C.RST} "
           f"{C.GREEN}{acc.get('uid', '?')}:{acc.get('password', '?')}{C.RST}")


def menu_header() -> None:
    cprint()
    cprint(f"  {C.CYAN}{C.B}◆ MAIN MENU{C.RST}")
    hr("─", C.DGRAY)


def show_pool_info() -> None:
    info = get_pool_info()
    stats = get_vault_stats()
    section("ENGINE STATUS", C.CYAN)
    cprint(f"  {C.GRAY}Device Pool   {C.RST}{C.WHITE}{info['device_pool_size']} attested profiles{C.RST}")
    cprint(f"  {C.GRAY}UA Pool       {C.RST}{C.WHITE}{info['ua_pool_size']} matched MSDK UAs{C.RST}")
    cprint(f"  {C.GRAY}Release       {C.RST}{C.AMBER}{info['release_ver']}{C.RST}")
    cprint(f"  {C.GRAY}Game Version  {C.RST}{C.LIME}{info['game_version']}{C.RST}")
    cprint(f"  {C.GRAY}Regions       {C.RST}{C.SKY}{', '.join(info['supported_regions'])}{C.RST}")
    cprint(f"  {C.GRAY}Vault         {C.RST}{C.WHITE}{stats['count']} cached accounts{C.RST}")
    if stats["regions"]:
        cprint(f"  {C.DGRAY}              {_json.dumps(stats['regions'])}{C.RST}")
    cprint(f"  {C.GRAY}License       {C.RST}{C.LIME}✓ verified{C.RST}  {C.DGRAY}(v{_CREDIT_VERSION}){C.RST}")


async def run_generate() -> None:
    section("GENERATE GUEST ACCOUNTS", C.MAGENTA)

    regions = list(REGION_LANG.keys())
    region = ask_choice(
        "Select region:",
        [f"{r}  ({REGION_LANG[r]})" for r in regions],
        default_index=regions.index("BD") if "BD" in regions else 0,
        color=C.CYAN,
    ).split()[0]

    count = ask_int("How many accounts? (1–50)", 4, 1, 50, C.CYAN)
    name_prefix = ask("Name prefix", "BCF", C.CYAN)
    pass_prefix = ask("Password prefix", "BCFpass", C.CYAN)
    natural = ask_yes_no("Use natural human-like delays? (slower, safer)", True)

    cprint()
    await animate_loading("Initializing protocol engine...", 0.9)
    await animate_loading(f"Preparing {count} {region} guest slots...", 0.7)

    progress = ProgressUI(count)
    progress.start()

    def on_progress(done: int, total: int, acc: GeneratedAccount):
        rarity = acc.rarity
        progress.update(done, f"Minted {rarity} › {acc.account_id}")

    try:
        result = await generate_batch(
            count=count,
            name_prefix=name_prefix,
            password_prefix=pass_prefix,
            region=region,
            on_progress=on_progress,
            natural_delay=natural,
        )
    finally:
        await progress.stop("Done.")

    cprint()
    if not result.get("success"):
        cprint(f"  {C.RED}✗ {result.get('error', 'Generation failed')}{C.RST}")
        return

    cprint()
    hr("═", C.MINT)
    cprint(f"  {C.LIME}{C.B}✓ GENERATION COMPLETE{C.RST}")
    cprint(f"  {C.GRAY}Created {C.WHITE}{result['total_created']}{C.GRAY} / {result['total_requested']}  "
           f"·  {result['elapsed_seconds']}s  "
           f"·  {result['throughput_acc_per_sec']} acc/sec{C.RST}")
    hr("═", C.MINT)

    accounts = result["accounts"]
    for i, acc in enumerate(accounts, 1):
        print_account_card(acc, i)
        print_credits_line(acc)

    rarities: Dict[str, int] = {}
    for a in accounts:
        rarities[a["rarity"]] = rarities.get(a["rarity"], 0) + 1
    cprint()
    cprint(f"  {C.GRAY}Rarity breakdown:{C.RST}")
    for r, n in sorted(rarities.items(), key=lambda x: -x[1]):
        cprint(f"    {RARITY_COLOR.get(r, C.GRAY)}◆ {r}{C.RST}  {C.WHITE}× {n}{C.RST}")

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    fname = f"bcf_accounts_{region}_{ts}.json"
    try:
        with open(fname, "w", encoding="utf-8") as f:
            _json.dump(accounts, f, indent=2)
        cprint()
        cprint(f"  {C.LIME}✓ Saved to {C.WHITE}{fname}{C.RST}")
    except Exception as e:
        cprint(f"  {C.AMBER}⚠ Could not save file: {e}{C.RST}")


def run_vault_view() -> None:
    section("VAULT", C.AMBER)
    vault = _load_vault()
    if not vault:
        cprint(f"  {C.GRAY}Vault is empty. Generate an account first.{C.RST}")
        return
    cprint(f"  {C.WHITE}{len(vault)} cached account(s){C.RST}\n")
    for i, v in enumerate(vault[-20:], 1):
        cprint(f"  {C.DGRAY}{i:>2}.{C.RST} {C.CYAN}{v['account_id']}{C.RST}  "
               f"{C.WHITE}{v['name']}{C.RST}  "
               f"{C.AMBER}{v['region']}{C.RST}  "
               f"{C.DGRAY}uid={v['uid']}{C.RST}")
    if len(vault) > 20:
        cprint(f"  {C.DGRAY}... and {len(vault) - 20} more{C.RST}")


def run_vault_clear() -> None:
    section("CLEAR VAULT", C.RED)
    if not ask_yes_no("Delete all cached vault accounts?", False):
        cprint(f"  {C.GRAY}Cancelled.{C.RST}")
        return
    n = clear_vault()
    cprint(f"  {C.LIME}✓ Cleared {n} account(s).{C.RST}")


# ===========================================================================
#  ENTRY POINT
# ===========================================================================
async def main() -> None:
    _verify_runtime_token()
    clear()
    await animate_banner(1.8)

    while True:
        menu_header()
        cprint(f"  {C.LIME}1{C.RST}  {C.WHITE}Generate guest accounts{C.RST}")
        cprint(f"  {C.AMBER}2{C.RST}  {C.WHITE}View vault{C.RST}")
        cprint(f"  {C.RED}3{C.RST}  {C.WHITE}Clear vault{C.RST}")
        cprint(f"  {C.SKY}4{C.RST}  {C.WHITE}Engine status{C.RST}")
        cprint(f"  {C.DGRAY}5{C.RST}  {C.WHITE}Exit{C.RST}")
        cprint()
        choice = ask("Choose", "1", C.CYAN)

        if choice == "1":
            await run_generate()
            cprint()
            input(f"  {C.DGRAY}Press Enter to return to menu...{C.RST}")
            clear()
            await animate_banner(0.8)
        elif choice == "2":
            run_vault_view()
            cprint()
            input(f"  {C.DGRAY}Press Enter to continue...{C.RST}")
            clear()
            await animate_banner(0.8)
        elif choice == "3":
            run_vault_clear()
            cprint()
            input(f"  {C.DGRAY}Press Enter to continue...{C.RST}")
            clear()
            await animate_banner(0.8)
        elif choice == "4":
            show_pool_info()
            cprint()
            input(f"  {C.DGRAY}Press Enter to continue...{C.RST}")
            clear()
            await animate_banner(0.8)
        elif choice == "5" or choice.lower() in ("q", "quit", "exit"):
            cprint()
            cprint(f"  {C.PINK}{C.B}BCF{C.RST} {C.GRAY}— Goodbye.{C.RST}")
            cprint(f"  {C.DGRAY}Owner {C.FUCHSIA}{_CREDIT_OWNER}{C.DGRAY}  ·  {C.SKY}{_CREDIT_CHANNEL}{C.RST}\n")
            return
        else:
            cprint(f"  {C.RED}✗ Invalid choice{C.RST}")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print(f"\n\n  {C.PINK}BCF{C.RST} {C.GRAY}— Interrupted. Bye.{C.RST}\n")
        _sys.exit(0)
