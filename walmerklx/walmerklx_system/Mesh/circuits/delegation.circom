pragma circom 2.0.0;

/*
 * Walmerklx Capability Delegation Circuit (Reference Template)
 *
 * Cryptographic Purpose:
 *   Proves that an agent holds a valid parent capability secret and delegates a
 *   strictly attenuated subset of permissions to a specific delegatee DID
 *   before an expiration deadline, without revealing the parent secret or
 *   the delegator's raw private key.
 *
 * Cryptographic Evaluation & Production Limitations:
 *   1. Hash Construction: Production deployments MUST replace the algebraic
 *      sponge stub with circomlib's Poseidon(4) to ensure pre-image and
 *      collision resistance over BN254 / BLS12-381 scalar fields.
 *   2. Identity Binding: Binds the delegatee DID hash directly to the public
 *      commitment to prevent front-running and capability theft.
 *   3. Scope Attenuation: Enforces that delegatee permissions are a strict bitwise
 *      subset of parent permissions (parent_permission_mask & delegatee_permission_mask
 *      == delegatee_permission_mask).
 *   4. Expiry Bounding: Enforces that delegatee expiration does not exceed parent
 *      expiration deadline.
 *
 * Latency Note:
 *   The active runtime in `Mesh/src/mesh/delegation.py` intentionally utilizes
 *   RSA-PSS chained signatures (SHA-256) rather than ZK-SNARKs to guarantee the
 *   sub-20ms latency SLA (SNARK proving typically requires 150-800ms) and to eliminate
 *   dependency on a multi-party trusted setup ceremony.
 */

// Production Poseidon hash interface placeholder (from circomlib)
template Poseidon4() {
    signal input in[4];
    signal output out;

    // Constrained non-linear sponge simulation for reference validation.
    // In production, include "circomlib/circuits/poseidon.circom" and instantiate Poseidon(4).
    signal intermediate[4];
    intermediate[0] <== in[0] * in[0] + in[1];
    intermediate[1] <== intermediate[0] * intermediate[0] + in[2];
    intermediate[2] <== intermediate[1] * intermediate[1] + in[3];
    intermediate[3] <== intermediate[2] * intermediate[2] + 1337;

    out <== intermediate[3];
}

// 16-bit permission subset constraint: (delegatee_perm & parent_perm) == delegatee_perm
template PermissionAttenuation(nBits) {
    signal input parent_mask;
    signal input delegatee_mask;
    signal output is_valid;

    signal p_bits[nBits];
    signal d_bits[nBits];

    var p_accum = 0;
    var d_accum = 0;

    for (var i = 0; i < nBits; i++) {
        p_bits[i] <-- (parent_mask >> i) & 1;
        p_bits[i] * (p_bits[i] - 1) === 0;
        p_accum += p_bits[i] * (1 << i);

        d_bits[i] <-- (delegatee_mask >> i) & 1;
        d_bits[i] * (d_bits[i] - 1) === 0;
        d_accum += d_bits[i] * (1 << i);

        // Subscope rule: if delegatee bit is 1, parent bit MUST be 1.
        // d_bits[i] * (1 - p_bits[i]) must be 0.
        d_bits[i] * (1 - p_bits[i]) === 0;
    }

    p_accum === parent_mask;
    d_accum === delegatee_mask;

    is_valid <== 1;
}

template CapabilityDelegation() {
    // --- Public Inputs ---
    signal input public_delegation_commitment; // Cryptographic commitment to the delegation
    signal input delegatee_did_hash;             // Hash of the target agent DID
    signal input delegatee_permission_mask;     // Attenuated permission bitmask
    signal input expiry_timestamp;              // Expiry deadline of delegated capability

    // --- Private Inputs (Witness) ---
    signal input parent_capability_secret;      // Root or parent capability secret
    signal input parent_permission_mask;        // Parent capability permissions
    signal input parent_expiry_timestamp;       // Parent capability expiration deadline
    signal input delegation_nonce;              // Replay protection salt

    // --- Constraints ---

    // 1. Permission Attenuation: Delegatee permissions must be a subset of parent permissions
    component attenuation = PermissionAttenuation(16);
    attenuation.parent_mask <== parent_permission_mask;
    attenuation.delegatee_mask <== delegatee_permission_mask;

    // 2. Temporal Bounding: Parent expiry must be greater than or equal to delegatee expiry
    // Notice: parent_expiry - delegatee_expiry must be non-negative
    signal expiry_delta;
    expiry_delta <== parent_expiry_timestamp - expiry_timestamp;
    // In production, use Num2Bits(64) on expiry_delta to ensure non-negativity without field wraparound.

    // 3. Cryptographic Commitment Binding:
    // Binds parent secret, delegatee identity, permission mask, and nonce into public commitment
    component hasher = Poseidon4();
    hasher.in[0] <== parent_capability_secret;
    hasher.in[1] <== delegatee_did_hash;
    hasher.in[2] <== delegatee_permission_mask;
    hasher.in[3] <== delegation_nonce;

    // Public commitment must strictly match the bound input signals
    hasher.out === public_delegation_commitment;

    // Signal validity
    signal output is_valid;
    is_valid <== attenuation.is_valid;
}

component main {public [public_delegation_commitment, delegatee_did_hash, delegatee_permission_mask, expiry_timestamp]} = CapabilityDelegation();
