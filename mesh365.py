import json, uuid, hashlib, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONFIG = json.loads((ROOT / "config/mesh.json").read_text())
NOW = datetime.datetime.now(datetime.timezone.utc).isoformat()

nodes = []
for group, count in CONFIG["node_groups"].items():
    for i in range(1, count + 1):
        identity = f"{group}-{i:03d}"
        nodes.append({
            "node_id": identity,
            "identity_hash": hashlib.sha256(identity.encode()).hexdigest(),
            "group": group,
            "mode": "SIMULATED",
            "admission": "NOT_GRANTED",
            "heartbeat": "NOT_TESTED",
            "execution_permission": "NONE",
            "timestamp": NOW
        })

manifest = {
    "mesh_id": CONFIG["mesh_id"],
    "mode": CONFIG["mode"],
    "created_at": NOW,
    "node_count": len(nodes),
    "nodes": nodes,
    "security_boundary": {
        "external_network_access": False,
        "consequential_execution": False,
        "production_authorized": False
    }
}

out = ROOT / "data/nodes.json"
out.write_text(json.dumps(manifest, indent=2))

summary = {
    "mesh_id": CONFIG["mesh_id"],
    "timestamp": NOW,
    "mode": "SIMULATION",
    "total_logical_nodes": len(nodes),
    "groups": CONFIG["node_groups"],
    "admitted_nodes": 0,
    "successful_live_connections": "UNKNOWN",
    "failed_live_connections": "UNKNOWN",
    "production_authorized": False,
    "result": "VIRTUAL_NODE_MANIFEST_CREATED"
}

report = ROOT / "reports/initial-report.json"
report.write_text(json.dumps(summary, indent=2))

print(json.dumps(summary, indent=2))
print("\nManifest:", out)
print("Report:", report)
