# Security Policy — Archiet Guard

## Zero-Telemetry & Local Execution Guarantee

`archiet-guard` (the open-core CLI in this repository) runs **100% locally** inside your developer workstation or CI runner:
* **Zero outbound network calls**
* **Zero source-code or specification telemetry**
* **No external API keys required**

Your specifications, business rules, and source repositories never leave your environment.

## Supported Versions

| Version | Supported |
| :--- | :--- |
| `0.1.x` | Yes |

## Reporting a Vulnerability

If you discover a security issue in `archiet-guard`, please **do not** open a public GitHub issue with exploit details. Email **[security@archiet.ai](mailto:security@archiet.ai)** with:
* A description of the vulnerability and affected version
* Minimal reproduction steps

We acknowledge reports within **2 business days** and coordinate fixes prior to public disclosure.
