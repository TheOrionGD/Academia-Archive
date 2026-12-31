#!/usr/bin/env python3
"""Cryptographic release bundle signer and verifier (Ed25519).

Generates SHA256SUMS for target artifacts, signs the manifest with an Ed25519
private key (from WALMERKLX_SIGNING_KEY_PEM / --key-file, or an ephemeral key
for local/CI smoke verification with --ephemeral), and verifies the signature
and every artifact digest.

Note: For GA production releases, supply a KMS/HSM-backed signing key or run
the Sigstore/OIDC Cosign signing steps in .github/workflows/release-slsa.yml.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def collect_artifacts(paths: List[Path]) -> Dict[str, str]:
    digests: Dict[str, str] = {}
    for p in paths:
        if not p.is_file():
            raise FileNotFoundError(f"Artifact not found: {p}")
        digests[p.as_posix()] = sha256_file(p)
    return dict(sorted(digests.items()))


def load_or_generate_key(key_file: Path | None, ephemeral: bool) -> tuple[Ed25519PrivateKey, str]:
    env_pem = os.getenv("WALMERKLX_SIGNING_KEY_PEM", "").strip()
    if env_pem:
        key = serialization.load_pem_private_key(env_pem.encode("utf-8"), password=None)
        if not isinstance(key, Ed25519PrivateKey):
            raise ValueError("WALMERKLX_SIGNING_KEY_PEM must be an Ed25519 private key")
        return key, "env:WALMERKLX_SIGNING_KEY_PEM"
    if key_file is not None:
        key = serialization.load_pem_private_key(key_file.read_bytes(), password=None)
        if not isinstance(key, Ed25519PrivateKey):
            raise ValueError(f"{key_file} must be an Ed25519 private key")
        return key, f"file:{key_file.name}"
    if ephemeral:
        return Ed25519PrivateKey.generate(), "ephemeral:local-verification"
    raise RuntimeError(
        "No signing key supplied. Provide WALMERKLX_SIGNING_KEY_PEM, --key-file, or --ephemeral."
    )


def sign_bundle(
    artifacts: List[Path],
    out_dir: Path,
    *,
    key_file: Path | None = None,
    ephemeral: bool = False,
) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    digests = collect_artifacts(artifacts)

    manifest = {
        "schema": "walmerklx-release-manifest/v1",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "algorithm": "Ed25519",
        "artifacts": digests,
    }
    manifest_bytes = json.dumps(manifest, sort_keys=True, indent=2).encode("utf-8")

    priv_key, key_source = load_or_generate_key(key_file, ephemeral)
    signature = priv_key.sign(manifest_bytes)
    pub_pem = priv_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )

    sums_lines = [f"{digest}  {name}" for name, digest in digests.items()]
    (out_dir / "SHA256SUMS").write_text("\n".join(sums_lines) + "\n", encoding="utf-8")
    (out_dir / "release_manifest.json").write_bytes(manifest_bytes)
    (out_dir / "release_manifest.sig").write_bytes(signature)
    (out_dir / "release_pubkey.pem").write_bytes(pub_pem)

    meta = {
        "key_source": key_source,
        "artifact_count": len(digests),
        "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
    }
    meta_path = out_dir / "signature_metadata.json"
    meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return meta_path


def verify_bundle(bundle_dir: Path, *, repo_root: Path | None = None) -> tuple[bool, str]:
    manifest_path = bundle_dir / "release_manifest.json"
    sig_path = bundle_dir / "release_manifest.sig"
    pub_path = bundle_dir / "release_pubkey.pem"

    for required in (manifest_path, sig_path, pub_path):
        if not required.is_file():
            return False, f"Missing required bundle file: {required.name}"

    manifest_bytes = manifest_path.read_bytes()
    signature = sig_path.read_bytes()
    pub_key = serialization.load_pem_public_key(pub_path.read_bytes())
    if not isinstance(pub_key, Ed25519PublicKey):
        return False, "Public key is not an Ed25519 key"

    try:
        pub_key.verify(signature, manifest_bytes)
    except InvalidSignature:
        return False, "Ed25519 signature verification FAILED"

    manifest = json.loads(manifest_bytes.decode("utf-8"))
    base = repo_root or Path.cwd()
    for rel_path, expected_digest in manifest.get("artifacts", {}).items():
        target = Path(rel_path)
        if not target.is_absolute():
            target = base / rel_path
        if not target.is_file():
            return False, f"Signed artifact missing: {rel_path}"
        actual = sha256_file(target)
        if actual != expected_digest:
            return False, f"Digest mismatch for {rel_path}: expected {expected_digest}, got {actual}"

    return True, f"Verified Ed25519 signature and {len(manifest.get('artifacts', {}))} artifact digests"


def main() -> int:
    parser = argparse.ArgumentParser(description="Sign or verify a Walmerklx release bundle with Ed25519.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_sign = sub.add_parser("sign", help="Create and sign a release manifest")
    p_sign.add_argument("--out-dir", type=Path, required=True)
    p_sign.add_argument("--key-file", type=Path, default=None)
    p_sign.add_argument("--ephemeral", action="store_true")
    p_sign.add_argument("artifacts", nargs="+", type=Path)

    p_verify = sub.add_parser("verify", help="Verify an existing signed release bundle")
    p_verify.add_argument("--bundle-dir", type=Path, required=True)
    p_verify.add_argument("--repo-root", type=Path, default=None)

    args = parser.parse_args()
    if args.cmd == "sign":
        meta_path = sign_bundle(
            args.artifacts,
            args.out_dir,
            key_file=args.key_file,
            ephemeral=args.ephemeral,
        )
        print(f"[SignBundle] SIGNED -> {meta_path}")
        return 0

    ok, msg = verify_bundle(args.bundle_dir, repo_root=args.repo_root)
    print(f"[VerifyBundle] {'PASS' if ok else 'FAIL'} | {msg}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
