# GCP 3X-UI Kit

A small VPS configuration management project for Google Compute Engine and Ubuntu amd64, with a Python entry point and an embedded FlClash configuration template.

[简体中文](README.md) · [Template overview](docs/FLCLASH.md) · [Usage and safety](docs/USAGE.md)

**Status: v0.1.0 early preview.** Python syntax, YAML structure and key placeholder fields have been checked statically. The maintainer reports real-instance testing on three Google Cloud VPS instances. Other cloud providers and independent regression testing have not yet been validated. This is not an official Google, 3X-UI or FlClash project.


## 🚀 Quick start

**Prerequisites:** An authorized Google Compute Engine Ubuntu amd64 VPS with a public IPv4 address and sudo access. Back up the instance and review the source and [security notes](SECURITY.md) before running the privileged script.

### 1. Download and upload

Download [gcp-3xui.py](gcp-3xui.py) with that filename. In the Google Cloud console SSH window, use its upload-file control to place the script in your regular SSH user's home directory.

### 2. Run the script

Use the original entry point from your regular SSH account (not a root login):

```bash
cd ~
sudo apt-get update
sudo apt-get install -y python3 curl ca-certificates
sudo python3 -I gcp-3xui.py
```

The script prints the generated configuration's full path when it completes.

### 3. Download the generated profile

The default output is `~/FlClash-GCP-New.yaml`. If it already exists, a new filename with a random suffix is used.

```bash
ls -lh ~/FlClash-GCP-New*.yaml
```

Use the SSH window's download-file control and enter the full path printed by the script. Save it on your own device and import it as a local file in FlClash. Keep the generated profile private because it contains real connection information.


## Highlights

- A single Python entry point for organizing VPS installation and client configuration.
- Intended for a privately managed Google Compute Engine instance running Ubuntu amd64.
- The bundled template contains one placeholder node, 14 proxy groups, 28 rule providers and 28 rules, with Fake-IP DNS and TUN configuration.
- Server connection values are placeholders in source and generated at runtime.
- Private outputs must remain local; do not post live credentials, generated profiles, logs or state files.

## Usage boundary

Only use this project on infrastructure and networks that you own or are expressly authorized to administer. Review dependencies, backup the instance and validate in a disposable environment before applying changes. The usage document includes the original script entry point and output-file information.

## Contributing

Open issues with reproducible, redacted information. Do not include live server profiles, secrets, private IP addresses or confidential logs.

Third-party components remain subject to their own licenses. Project-authored code and documentation are available under GPL-3.0; third-party resources remain subject to their own terms. See THIRD_PARTY.md.
