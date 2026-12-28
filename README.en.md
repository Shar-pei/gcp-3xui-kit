# GCP 3X-UI Kit

A small VPS configuration management project for Google Compute Engine and Ubuntu amd64, with a Python entry point and an embedded FlClash configuration template.

[简体中文](README.md) · [Template overview](docs/FLCLASH.md) · [Usage and safety](docs/USAGE.md)

**Status: v0.1.0 early preview.** Python syntax, YAML structure and key placeholder fields have been checked statically. The maintainer reports real-instance testing on three Google Cloud VPS instances. Other cloud providers and independent regression testing have not yet been validated. This is not an official Google, 3X-UI or FlClash project.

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
