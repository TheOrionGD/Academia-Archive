# Walmerklx Zero-Trust Mesh Certificate Authority & Identity Registry

This directory contains the root Certificate Authority (CA) and cryptographic workload identities (mTLS X.509 SVIDs, RSA-2048 keypairs, and W3C DIDs) for all agents and subagents in the Walmerklx multi-agent mesh.

## PKI Hierarchy
- **Root CA**: [`ca_cert.pem`](file:///O:/PROJECTS/Walmerklx/walmerklx_system/certs/ca_cert.pem) (RSA 4096-bit, Self-Signed)
- **Private Key**: `ca_key.pem`
- **Total Workload Identities**: 92
  - 8 Swarm Roots (`trifecta_agent`, `finance_agent`, `medical_agent`, `cyber_defense_agent`, `devsecops_agent`, `legal_agent`, `ecommerce_agent`, `smart_city_agent`)
  - 80 Subagent Workloads
  - 3 Mesh Infrastructure & Proxy Nodes (`Walmerklx_Sidecar_1`, `Walmerklx_Interceptor`, `TestAgent`)

## Directory Layout
Each workload identity folder contains:
- `did.txt`: Persistent Decentralized Identifier (`did:Walmerklx:<hex>`)
- `agent_key.pem`: RSA-2048 private key in PEM format
- `agent_cert.pem`: X.509 certificate signed by Walmerklx Local CA
- `metadata.json`: Workload metadata, role description, and SHA-256 certificate fingerprint

## Verification & Auto-Renewal
All certificates are issued with 365-day validity and automatically renew upon expiration when loaded through `IdentityManager` in `Mesh/src/mesh/identity.py`.

To regenerate or verify all certificates at any time, run:
```bash
python scripts/generate_all_agent_certs.py
```
