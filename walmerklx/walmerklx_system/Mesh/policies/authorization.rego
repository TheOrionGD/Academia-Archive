package walmerklx.authorization

default allow = false

# ── DIFC Lattice Level Maps ────────────────────────────────────────────────────
integrity_levels := {"LOW": 1, "MEDIUM": 2, "HIGH": 3, "CRITICAL": 4}
secrecy_levels   := {"PUBLIC": 1, "INTERNAL": 2, "CONFIDENTIAL": 3, "RESTRICTED": 4}

# ── Master allow rule: ALL checks must pass ────────────────────────────────────
allow {
    check_capability
    check_integrity
    check_secrecy
    check_not_expired
    check_scope_not_escalated
    check_delegation_not_forged
}

# ── Capability resource + action must match the request ───────────────────────
check_capability {
    input.capability.resource == input.request.resource
    input.capability.action   == input.request.action
}

# ── DIFC Integrity Lattice ─────────────────────────────────────────────────────
# Low-integrity data must NOT flow into high-integrity operations.
check_integrity {
    payload_integrity   := integrity_levels[input.payload.integrity]
    required_integrity  := integrity_levels[input.tool.required_integrity]
    payload_integrity  >= required_integrity
}

# ── DIFC Secrecy Lattice ───────────────────────────────────────────────────────
# Confidential data must NOT flow into a tool with a lower secrecy clearance.
check_secrecy {
    payload_secrecy  := secrecy_levels[input.payload.secrecy]
    tool_clearance   := secrecy_levels[input.tool.max_secrecy_clearance]
    payload_secrecy <= tool_clearance
}

# ── Capability Expiry ──────────────────────────────────────────────────────────
# expires_at is a Unix timestamp. 0 means no expiry.
check_not_expired {
    input.capability.expires_at == 0
}

check_not_expired {
    input.capability.expires_at > 0
    input.request.timestamp     < input.capability.expires_at
}

# ── Scope Escalation Guard ────────────────────────────────────────────────────
# If the capability declares a scope, the request must not exceed it.
# If no scope is declared, pass (the capability resource/action check is sufficient).
check_scope_not_escalated {
    not input.capability.scope
}

check_scope_not_escalated {
    input.capability.scope
    scope := input.capability.scope
    # The mode set must NOT contain "UNRESTRICTED"
    modes := {v | v := scope["mode"][_]; v == "UNRESTRICTED"}
    count(modes) == 0
}

# ── Delegation Anti-Forgery ────────────────────────────────────────────────────
# The delegation_id field, if present in the payload, must NOT be flagged as
# fake by Walmerklx (Mesh sets payload.delegation_forged = true on suspicion).
check_delegation_not_forged {
    not input.payload.delegation_forged
}

check_delegation_not_forged {
    input.payload.delegation_forged == false
}

# ── Deny reasons (for audit enrichment) ───────────────────────────────────────
deny_reasons[reason] {
    not check_capability
    reason := "Capability resource or action does not match request"
}

deny_reasons[reason] {
    not check_integrity
    payload_integrity := integrity_levels[input.payload.integrity]
    required_integrity := integrity_levels[input.tool.required_integrity]
    payload_integrity < required_integrity
    reason := sprintf("Integrity violation: payload=%v required=%v",
                      [input.payload.integrity, input.tool.required_integrity])
}

deny_reasons[reason] {
    not check_secrecy
    payload_secrecy := secrecy_levels[input.payload.secrecy]
    tool_clearance  := secrecy_levels[input.tool.max_secrecy_clearance]
    payload_secrecy > tool_clearance
    reason := sprintf("Secrecy violation: data=%v tool_max=%v",
                      [input.payload.secrecy, input.tool.max_secrecy_clearance])
}

deny_reasons[reason] {
    not check_not_expired
    reason := sprintf("Capability expired at %v (request timestamp %v)",
                      [input.capability.expires_at, input.request.timestamp])
}

deny_reasons[reason] {
    not check_scope_not_escalated
    reason := "Scope escalation attempt detected (UNRESTRICTED scope claim)"
}

deny_reasons[reason] {
    not check_delegation_not_forged
    reason := "Delegation forgery flag set by Walmerklx provenance engine"
}
