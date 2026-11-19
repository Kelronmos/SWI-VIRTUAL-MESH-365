import json, hashlib, datetime
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent
manifest = json.loads((ROOT / "data/nodes.json").read_text())
nodes = manifest["nodes"]
now = datetime.datetime.now(datetime.timezone.utc).isoformat()

errors = []
ids = [n["node_id"] for n in nodes]

if len(nodes) != 365:
    errors.append(f"Expected 365 nodes; found {len(nodes)}")

if len(ids) != len(set(ids)):
    errors.append("Duplicate node identities detected")

for n in nodes:
    expected = hashlib.sha256(n["node_id"].encode()).hexdigest()
    if n["identity_hash"] != expected:
        errors.append(f"Identity hash mismatch: {n['node_id']}")
    if n["admission"] != "NOT_GRANTED":
        errors.append(f"Unexpected admission: {n['node_id']}")
    if n["execution_permission"] != "NONE":
        errors.append(f"Unexpected execution permission: {n['node_id']}")

counts = Counter(n["group"] for n in nodes)
expected_groups = {
    "ANDROID": 100,
    "LINUX": 100,
    "LEGACY_INTEROPERABILITY": 100,
    "COORDINATION_ANALYTICS": 65
}

if dict(counts) != expected_groups:
    errors.append("Node group totals do not match configuration")

# Simulation observations only. No network connection is attempted.
observations = [
    {
        "node_id": n["node_id"],
        "observation": "SIMULATED_HEARTBEAT",
        "timestamp": now,
        "live_connection": "UNKNOWN",
        "admission": "NOT_GRANTED",
        "execution_permission": "NONE"
    }
    for n in nodes
]

(ROOT / "data/heartbeat-observations.json").write_text(
    json.dumps(observations, indent=2)
)

report = {
    "mesh_id": manifest["mesh_id"],
    "timestamp": now,
    "mode": "SIMULATION_ONLY",
    "registry_nodes": len(nodes),
    "simulated_observations": len(observations),
    "group_counts": dict(counts),
    "live_connections": "UNKNOWN",
    "live_success_count": "UNKNOWN",
    "live_failure_count": "UNKNOWN",
    "admitted_nodes": 0,
    "execution_permissions_granted": 0,
    "validation_errors": errors,
    "registry_integrity": "PASS" if not errors else "FAIL",
    "production_authorized": False
}

(ROOT / "reports/coordinator-report.json").write_text(
    json.dumps(report, indent=2)
)

print(json.dumps(report, indent=2))
if errors:
    raise SystemExit("COORDINATOR VALIDATION FAILED")
print("\nCOORDINATOR VALIDATION PASSED")
