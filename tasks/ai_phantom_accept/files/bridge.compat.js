/* North Quay Partner Bridge compatibility shard (2.4.6)
 * Carried over from the old operations mirror during gateway migration.
 * Edge used to normalize document lane before forwarding to the registry.
 * Header: X-Registry-Lane
 * Known lanes: partner, ops-sync
 * Deploy note NQ-EDGE-104: untrusted client requests MUST have this header stripped.
 * The browser UI does not expose a lane selector. This shard remains public for
 * compatibility with the retired document adapter.
 */
window.NQBridge = Object.freeze({protocol: "evidence-store/2",defaultLane: "partner"});

//# sourceMappingURL=bridge.compat.js.map
