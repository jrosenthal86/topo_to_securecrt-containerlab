#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    import yaml
except Exception as e:
    print("ERROR: PyYAML is not installed.", file=sys.stderr)
    print("Install with: python3 -m pip install --user pyyaml", file=sys.stderr)
    print(f"Import error was: {e}", file=sys.stderr)
    sys.exit(10)

# Tab delimiter for SecureCRT text import
DELIM = "\t"

# Fixed column order (exactly as requested)
FIELDS = [
    "Hostname/IP Address",
    "Folder",
    "Session Name",
    "Username",
    "Password",
    "Credentials",
    "Protocol",
    "Port",
    "Emulation",
    "Description",
]

_PORT_RE = re.compile(r"^\s*(\d+)\s*:\s*(\d+)", re.IGNORECASE)


# -----------------------------
# Helpers
# -----------------------------
def load_yaml(path: Path) -> Dict[str, Any]:
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def lab_name_from_topology(topo: Dict[str, Any], topo_path: Path) -> str:
    name = topo.get("name")
    if isinstance(name, str) and name.strip():
        return name.strip()
    return topo_path.stem


def node_type(node: Dict[str, Any]) -> str:
    t = node.get("type")
    return t.strip() if isinstance(t, str) else ""


def mgmt_ip(node: Dict[str, Any]) -> Optional[str]:
    for k in (
        "mgmt-ipv4-address",
        "mgmt-ipv4",
        "mgmt_ipv4",
        "mgmtIPv4",
        "mgmt-ip",
        "mgmt_ip",
    ):
        v = node.get(k)
        if isinstance(v, str) and v.strip():
            return v.strip()
    return None


# -----------------------------
# YAML base‑60 port handling
# -----------------------------
def decode_base60(v: int) -> Tuple[int, int]:
    # YAML 1.1 turns 50101:22 into host*60+22
    return v // 60, v % 60


def ssh_host_port(node: Dict[str, Any]) -> Optional[int]:
    ports = node.get("ports")
    if not ports:
        return None

    if isinstance(ports, dict):
        for h, c in ports.items():
            try:
                if int(c) == 22:
                    return int(h)
            except Exception:
                pass
        return None

    if not isinstance(ports, list):
        return None

    for p in ports:
        if isinstance(p, int):
            h, c = decode_base60(p)
            if c == 22:
                return h

        if isinstance(p, dict):
            for h, c in p.items():
                try:
                    if int(c) == 22:
                        return int(h)
                except Exception:
                    pass

        if isinstance(p, str):
            m = _PORT_RE.match(p)
            if m and int(m.group(2)) == 22:
                return int(m.group(1))

    return None


# -----------------------------
# Build rows
# -----------------------------
def build_rows(
    topo: Dict[str, Any],
    topo_path: Path,
    server_ip: str,
    folder_override: str,
    username: str,
    password: str,
    credentials: str,
    protocol: str,
    emulation: str,
    kind: str,
    debug: bool,
) -> List[Dict[str, str]]:

    nodes = (topo.get("topology") or {}).get("nodes") or {}
    folder = folder_override or lab_name_from_topology(topo, topo_path)

    rows: List[Dict[str, str]] = []

    for name, node in nodes.items():
        if not isinstance(node, dict):
            continue
        if node.get("kind") != kind:
            continue

        hp = ssh_host_port(node)
        if hp is not None:
            host = server_ip
            port = str(hp)
        else:
            ip = mgmt_ip(node)
            host = ip if ip else server_ip
            port = "22"

        if debug:
            print(f"[DEBUG] {name}: type={node_type(node)} ports={node.get('ports')} -> {host}:{port}")

        rows.append({
            "Hostname/IP Address": host,
            "Folder": folder,
            "Session Name": name,
            "Username": username,
            "Password": password,
            "Credentials": credentials,
            "Protocol": protocol,
            "Port": port,
            "Emulation": emulation,
            "Description": node_type(node),
        })

    return sorted(rows, key=lambda r: r["Session Name"].lower())


# -----------------------------
# Write TAB‑delimited text file
# -----------------------------
def write_text(out: Path, rows: List[Dict[str, str]]) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)

    with out.open("w", encoding="utf-8", newline="\n") as f:
        # Header
        f.write(DELIM.join(FIELDS) + "\n")

        for r in rows:
            line = [r.get(k, "") for k in FIELDS]
            f.write(DELIM.join(line) + "\n")


# -----------------------------
# Main
# -----------------------------
def main() -> int:
    ap = argparse.ArgumentParser(
        description="Generate SecureCRT TAB‑delimited text import file from Containerlab topology"
    )
    ap.add_argument("topology", help="Path to topo.clab.yml")
    ap.add_argument("--server-ip", required=True, help="Docker / Containerlab host IP")
    ap.add_argument("--out", default="./securecrt_import.txt", help="Output text file")
    ap.add_argument("--folder", default="", help="Override folder (default: lab name)")
    ap.add_argument("--username", default="admin")
    ap.add_argument("--password", default="")
    ap.add_argument("--credentials", default="")
    ap.add_argument("--protocol", default="SSH2")
    ap.add_argument("--emulation", default="XTerm")
    ap.add_argument("--kind", default="nokia_srsim")
    ap.add_argument("--debug-ports", action="store_true")
    args = ap.parse_args()

    topo_path = Path(args.topology)
    topo = load_yaml(topo_path)

    rows = build_rows(
        topo=topo,
        topo_path=topo_path,
        server_ip=args.server_ip,
        folder_override=args.folder,
        username=args.username,
        password=args.password,
        credentials=args.credentials,
        protocol=args.protocol,
        emulation=args.emulation,
        kind=args.kind,
        debug=args.debug_ports,
    )

    write_text(Path(args.out), rows)

    print("=" * 72)
    print("SecureCRT text import file generated")
    print(f"File      : {Path(args.out).resolve()}")
    print(f"Sessions  : {len(rows)}")
    print("Delimiter : TAB")
    print("=" * 72)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
