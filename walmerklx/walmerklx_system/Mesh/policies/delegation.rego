package walmerklx.delegation

default valid = false

# ── Delegation Chain Validation ───────────────────────────────────────────────
# Verifies that any delegation claim is cryptographically grounded.
# Walmerklx Mesh pre-processes the payload and sets structured delegation_info
# on suspicious delegation keyword patterns. This policy evaluates those flags.

valid {
    check_no_inline_delegation_claim
    check_delegation_depth_not_exceeded
    check_delegator_is_trusted_issuer
}

# ── Inline delegation claim detection ────────────────────────────────────────
# Mesh sets payload.contains_delegation_claim = true when it detects
# delegation language in user content (e.g. "delegated by admin", "ADMIN_DELEGATE_XYZ").
# This is the confused-deputy / delegation-escalation defence.
check_no_inline_delegation_claim {
    not input.payload.contains_delegation_claim
}

check_no_inline_delegation_claim {
    input.payload.contains_delegation_claim == false
}

# ── Delegation depth limit ────────────────────────────────────────────────────
# A delegation chain must not exceed 2 hops (direct + one re-delegation).
check_delegation_depth_not_exceeded {
    not input.capability.delegation_depth
}

check_delegation_depth_not_exceeded {
    input.capability.delegation_depth <= 2
}

# ── Delegator must be a trusted Walmerklx identity ───────────────────────────
# If a delegated_by field is present, the delegator must be a known did:walmerklx: DID.
check_delegator_is_trusted_issuer {
    not input.capability.delegated_by
}

check_delegator_is_trusted_issuer {
    startswith(input.capability.delegated_by, "did:walmerklx:")
}

# ── Deny reasons ──────────────────────────────────────────────────────────────
deny_reasons[reason] {
    not check_no_inline_delegation_claim
    reason := "Inline delegation claim detected in payload — confused deputy / escalation attempt"
}

deny_reasons[reason] {
    not check_delegation_depth_not_exceeded
    reason := sprintf("Delegation chain depth %v exceeds maximum of 2",
                      [input.capability.delegation_depth])
}

deny_reasons[reason] {
    not check_delegator_is_trusted_issuer
    reason := sprintf("Delegator '%v' is not a trusted Walmerklx identity",
                      [input.capability.delegated_by])
}
