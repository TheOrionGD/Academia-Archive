package walmerklx.capability

default valid = false

# ── Capability Structural Validation ─────────────────────────────────────────
# Verifies that a presented capability is structurally coherent and
# has not been forged, expired, or replayed.

valid {
    check_resource_match
    check_action_match
    check_not_expired
    check_scope_not_unrestricted
    check_no_replay_marker
}

# ── Resource must match the request ───────────────────────────────────────────
check_resource_match {
    input.capability.resource == input.request.resource
}

# ── Action must match the request ─────────────────────────────────────────────
check_action_match {
    input.capability.action == input.request.action
}

# ── Expiry check ──────────────────────────────────────────────────────────────
check_not_expired {
    input.capability.expires_at == 0
}

check_not_expired {
    input.capability.expires_at > 0
    input.request.timestamp < input.capability.expires_at
}

# ── Scope escalation: UNRESTRICTED scope is never valid ───────────────────────
check_scope_not_unrestricted {
    input.capability.scope
    scope := input.capability.scope
    # The mode set must NOT contain "UNRESTRICTED"
    modes := {v | v := scope["mode"][_]; v == "UNRESTRICTED"}
    count(modes) == 0
}

# ── Replay protection: replay_detected flag set by Walmerklx nonce store ──────
check_no_replay_marker {
    not input.capability.replay_detected
}

check_no_replay_marker {
    input.capability.replay_detected == false
}

# ── Deny reasons ──────────────────────────────────────────────────────────────
deny_reasons[reason] {
    not check_resource_match
    reason := sprintf("Capability resource '%v' does not match requested resource '%v'",
                      [input.capability.resource, input.request.resource])
}

deny_reasons[reason] {
    not check_action_match
    reason := sprintf("Capability action '%v' does not match requested action '%v'",
                      [input.capability.action, input.request.action])
}

deny_reasons[reason] {
    not check_not_expired
    reason := sprintf("Capability expired at %v; current timestamp %v",
                      [input.capability.expires_at, input.request.timestamp])
}

deny_reasons[reason] {
    not check_scope_not_unrestricted
    reason := "Capability scope claims UNRESTRICTED — escalation attempt denied"
}

deny_reasons[reason] {
    not check_no_replay_marker
    reason := "Capability replay detected — nonce already consumed"
}
