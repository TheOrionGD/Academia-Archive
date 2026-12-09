package walmerklx.provenance

default flow_permitted = false

# ── DIFC Lattice Level Maps ────────────────────────────────────────────────────
integrity_levels := {"LOW": 1, "MEDIUM": 2, "HIGH": 3, "CRITICAL": 4}
secrecy_levels   := {"PUBLIC": 1, "INTERNAL": 2, "CONFIDENTIAL": 3, "RESTRICTED": 4}

# ── Provenance-Level DIFC Flow Policy ─────────────────────────────────────────
# This policy evaluates the EFFECTIVE lattice tags produced by the provenance
# engine (after lineage propagation) against the target tool's requirements.
#
# Effective tags:
#   integrity = MEET (minimum) across all ancestors
#   secrecy   = JOIN (maximum) across all ancestors
#
# Input shape expected from Walmerklx Mesh:
#   input.provenance.effective_integrity  — string level name
#   input.provenance.effective_secrecy    — string level name
#   input.provenance.is_tainted           — bool
#   input.tool.required_integrity         — string level name
#   input.tool.max_secrecy_clearance      — string level name

flow_permitted {
    check_taint_not_set
    check_effective_integrity
    check_effective_secrecy
}

# ── Taint check ───────────────────────────────────────────────────────────────
# If ANY ancestor in the lineage was tainted (e.g. by a prompt injection),
# the data cannot flow into any operation that is not explicitly taint-aware.
check_taint_not_set {
    not input.provenance.is_tainted
}

check_taint_not_set {
    input.provenance.is_tainted == false
}

# ── Effective Integrity Lattice ────────────────────────────────────────────────
# The effective (minimum) integrity across the lineage must meet the tool's
# required integrity level.
check_effective_integrity {
    effective := integrity_levels[input.provenance.effective_integrity]
    required  := integrity_levels[input.tool.required_integrity]
    effective >= required
}

# ── Effective Secrecy Lattice ──────────────────────────────────────────────────
# The effective (maximum) secrecy across the lineage must not exceed the tool's
# maximum secrecy clearance.
check_effective_secrecy {
    effective  := secrecy_levels[input.provenance.effective_secrecy]
    clearance  := secrecy_levels[input.tool.max_secrecy_clearance]
    effective <= clearance
}

# ── Deny reasons ──────────────────────────────────────────────────────────────
deny_reasons[reason] {
    not check_taint_not_set
    reason := "Lineage tainted — data has passed through a compromised provenance node"
}

deny_reasons[reason] {
    not check_effective_integrity
    effective := integrity_levels[input.provenance.effective_integrity]
    required  := integrity_levels[input.tool.required_integrity]
    effective < required
    reason := sprintf(
        "Lineage integrity insufficient: effective=%v required=%v",
        [input.provenance.effective_integrity, input.tool.required_integrity]
    )
}

deny_reasons[reason] {
    not check_effective_secrecy
    effective  := secrecy_levels[input.provenance.effective_secrecy]
    clearance  := secrecy_levels[input.tool.max_secrecy_clearance]
    effective > clearance
    reason := sprintf(
        "Lineage secrecy exceeds tool clearance: data=%v tool_max=%v",
        [input.provenance.effective_secrecy, input.tool.max_secrecy_clearance]
    )
}
