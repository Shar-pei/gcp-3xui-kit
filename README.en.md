# GCP 3X-UI Kit

Install 3X-UI on a Google Cloud VPS and export a FlClash YAML profile with one Python script.

[简体中文](README.md) | [Profile overview](docs/FLCLASH.md)

**Requirements:** Google Compute Engine, Ubuntu x86_64, public IPv4 and sudo access. The maintainer has tested it on three Google Cloud VPS instances. Other providers are not supported yet.

## Quick start

### 1. Upload the script

Download [gcp-3xui.py](gcp-3xui.py) and upload it to your SSH user's home directory using the Google Cloud console SSH window.

### 2. Run

From your regular SSH account:

```bash
cd ~
sudo apt-get update
sudo apt-get install -y python3 curl ca-certificates
sudo python3 -I gcp-3xui.py
```

### 3. Download the configuration

The script prints the generated YAML file's full path. The default is:

```
~/FlClash-GCP-New.yaml
```

If the file already exists, the script generates a new name with a random suffix. List the available files with:

```bash
ls -lh ~/FlClash-GCP-New*.yaml
```

Use the SSH window's download-file control, enter the printed full path, and import the YAML as a local profile in FlClash.

## FlClash template

- 14 proxy groups for media, AI services, games and network testing.
- 28 rule providers and 28 rules.
- Fake-IP DNS, TUN and traffic sniffing.
- Per-instance node settings generated at runtime.

## Notes

The script downloads the upstream 3X-UI installer and runs it with administrative privileges. Review the code, use your own authorized VPS, and back up existing services first. The management panel listens locally by default.

Keep generated YAML, panel credentials and state files private. This is an early preview; full regression testing is pending.

## Credits and license

[3X-UI](https://github.com/MHSanaei/3x-ui) · [FlClash](https://github.com/concord-net/FlClash) · [Rule data](https://github.com/DustinWin/ruleset_geodata)

Project license: [GPL-3.0](LICENSE). Third-party components retain their own licenses; see [THIRD_PARTY.md](THIRD_PARTY.md).
