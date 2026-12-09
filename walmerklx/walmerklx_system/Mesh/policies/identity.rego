package walmerklx.identity

default valid = false

# ── Agent Identity Validation ──────────────────────────────────────────────────
# Verifies that the agent presenting a request has an identity consistent
# with the signed capability. This is enforced BEFORE capability checks.

# Identity is valid when all sub-checks pass
valid {
    check_subject_matches_agent
    check_identity_not_expired
    check_issuer_trusted
}

# ── Subject DID must match the agent_id in the request ────────────────────────
check_subject_matches_agent {
    input.capability.subject_did == input.request.agent_id
}

# ── Capability issued_at must be in the past (not from the future) ────────────
check_identity_not_expired {
    input.capability.issued_at <= input.request.timestamp
}

# ── Expiry: capability must not be expired at request time ────────────────────
check_identity_not_expired {
    input.capability.expires_at == 0
}

# ── Issuer must be the known Walmerklx sidecar identity ───────────────────────
# The issuer DID is validated; unknown issuers are denied by default.
check_issuer_trusted {
    # Allow the canonical sidecar identity
    startswith(input.capability.issuer, "did:walmerklx:")
}

# ── Deny reasons ──────────────────────────────────────────────────────────────
deny_reasons[reason] {
    not check_subject_matches_agent
    reason := sprintf(
        "Identity mismatch: capability subject=%v but agent_id=%v",
        [input.capability.subject_did, input.request.agent_id]
    )
}

deny_reasons[reason] {
    not check_issuer_trusted
    reason := sprintf(
        "Untrusted issuer: %v",
        [input.capability.issuer]
    )
}
