#!/usr/bin/env python3
"""Encrypt/decrypt the tracker data. Passphrase comes from the CUT_PASS env var.

  CUT_PASS=... python3 tools/cut.py decrypt data.enc.json > data.json
  CUT_PASS=... python3 tools/cut.py encrypt data.json > data.enc.json

Never commit the plaintext data.json.
"""
import base64, json, os, sys
from datetime import datetime, timezone
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

ITER = 250_000

def key(pw, salt, it):
    return PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=it).derive(pw.encode())

def main():
    pw = os.environ["CUT_PASS"]
    cmd, path = sys.argv[1], sys.argv[2]
    if cmd == "decrypt":
        b = json.load(open(path))
        pt = AESGCM(key(pw, base64.b64decode(b["salt"]), b["iter"])).decrypt(base64.b64decode(b["iv"]), base64.b64decode(b["ct"]), None)
        sys.stdout.write(json.dumps(json.loads(pt), indent=1, ensure_ascii=False) + "\n")
    elif cmd == "encrypt":
        data = json.load(open(path))
        data["updated"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        salt, iv = os.urandom(16), os.urandom(12)
        ct = AESGCM(key(pw, salt, ITER)).encrypt(iv, json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode(), None)
        e = lambda x: base64.b64encode(x).decode()
        sys.stdout.write(json.dumps({"v": 1, "iter": ITER, "salt": e(salt), "iv": e(iv), "ct": e(ct)}) + "\n")
    else:
        sys.exit("usage: cut.py decrypt|encrypt FILE")

if __name__ == "__main__":
    main()
