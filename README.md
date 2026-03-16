# SecureCRT Session Import Generator (Containerlab)

This tool generates a **tab‑delimited text file** that can be imported directly into  
**SecureCRT → Tools → Import Settings from Text File…** (SecureCRT 9.2+).

It is designed for **Containerlab‑based labs** and automates the creation of SecureCRT
sessions from a `topo.clab.yml` topology file.

---

## 🚀 Quick Start

```bash
python3 -u script.py topo.clab.yml \
  --server-ip 192.168.0.129 \
  --password 'NokiaSros1!' \
  --out securecrt_import.txt
``
Then in SecureCRT:

Tools → Import Settings from Text File…
Select securecrt_import.txt
Choose Tab as the delimiter
Select the import fields
Finish

What this script does:

Reads a Containerlab topology file (topo.clab.yml)
Extracts nodes of a given kind (default: nokia_srsim)
Determines the correct SSH hostname and port for each node
Writes a TAB‑delimited text file compatible with SecureCRT’s Text Import Wizard
Automatically:

Sets the SecureCRT Folder to the lab name
Sets Description to the node’s type
Handles YAML quirks such as base‑60 port parsing (e.g. 50101:22)

Output format
The output is a TAB‑delimited text file (default: securecrt_import.txt).
The file always contains the following columns in this exact order:

Hostname/IP Address
Folder
Session Name
Username
Password
Credentials
Protocol
Port
Emulation
Description

All columns are present even if some values are empty.
This allows repeated imports without rearranging fields.

Folder naming (lab name)
The SecureCRT Folder is automatically derived from the topology’s top‑level name:

name: my_lab_name

Override this behavior if needed:

--folder My_Custom_Lab

Description field (node type)

nodes:
  R01:
    kind: nokia_srsim
    type: sr-1
``
Result in SecureCRT:

Description = sr-1

How SSH Hostname and Port are determined

For each node matching the selected kind (default: nokia_srsim), the script applies:
1) Published SSH port (HOST:22)

ports:
  - 50101:22

2) Management IP

mgmt-ipv4: 10.167.69.2

Hostname/IP Address → management IP

If neither is present:

Hostname/IP Address → --server-ip
Port → 22

Requirements:
Python 3.9+
PyYAML

Install PyYAML:
python3 -m pip install --user pyyaml

Commands to run the script:

Basic usage:

python3 -u securecrt_import.py topo.clab.yml \
  --server-ip 192.168.0.129 \
  --password 'NokiaSros1!' \
  --out securecrt_import.txt

Override SecureCRT folder name:

python3 -u securecrt_import.py topo.clab.yml \
  --server-ip 192.168.0.129 \
  --password 'NokiaSros1!' \
  --folder My_Custom_Lab \
  --out securecrt_import.txt

Enable debug output (recommended)

python3 -u securecrt_import.py topo.clab.yml \
  --server-ip 192.168.0.129 \
  --password 'NokiaSros1!' \
  --out securecrt_import.txt \
  --debug-ports

Change node kind filter

python3 -u securecrt_import.py topo.clab.yml \
  --server-ip 192.168.0.129 \
  --password 'NokiaSros1!' \
  --kind nokia_sros \
  --out securecrt_import.txt


