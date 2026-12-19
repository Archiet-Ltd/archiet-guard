# Contributing to Archiet Guard

Thank you for contributing to **Archiet Guard** (Apache-2.0).

## Standards
* **License:** All contributions are licensed under the **Apache License, Version 2.0** (`LICENSE`).
* **Sign-Off (DCO):** Please include a `Signed-off-by: Name <email>` trailer in commits (`git commit -s`).
* **One Test Per Rule:** Every behavioral change or bug fix must include a unit test in `tests/` and pass:
  ```bash
  python -m unittest discover -s tests -v
  ```
* **Zero Network / Telemetry:** `archiet-guard` CLI commands must remain offline-capable with zero outbound telemetry.

## Enterprise Support & Pilots
For commercial multi-stack code generation, counterfactual switch-off audits, or custom enterprise integrations, contact **Archiet LTD** via **[https://ifiok.archiet.ai/guard](https://ifiok.archiet.ai/guard)**.
