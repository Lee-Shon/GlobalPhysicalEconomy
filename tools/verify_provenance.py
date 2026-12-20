#!/usr/bin/env python3
"""Verify GPE1-* HMAC-SHA256 provenance trace codes using the author's local private key.

NOTE: The private key is NEVER distributed in the public release.
Usage (author local verification):
    python3 tools/verify_provenance.py --key /path/to/your_local_secret.key --tag "factory:TELECOM_SMARTPHONE" --code "GPE1-XXXXXXXXXXXX"
"""
import argparse
import hashlib
import hmac
from pathlib import Path


def compute_code(secret_key: str, tag: str) -> str:
    mac = hmac.new(secret_key.encode("utf-8"), tag.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"GPE1-{mac[:12].upper()}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--key", type=Path, required=True, help="Path to local private HMAC secret key")
    parser.add_argument("--tag", required=True, help="Canonical record tag, e.g. 'factory:TELECOM_SMARTPHONE'")
    parser.add_argument("--code", help="Observed GPE1-... trace code to verify")
    args = parser.parse_args()

    secret = args.key.read_text(encoding="utf-8").strip()
    expected = compute_code(secret, args.tag)
    if args.code:
        ok = hmac.compare_digest(expected, args.code.strip().upper())
        print(f"match={ok} expected={expected} observed={args.code.strip().upper()}")
        return 0 if ok else 1
    print(expected)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
