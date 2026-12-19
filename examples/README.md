# Examples

Generate any of them from the repository root with `python guard.py example <name> <out.json>`. All are test models, not confirmed by any
person.

- **business**: orders, invoices and payments. Shows separation of duties by person, a daily payment limit, read
  rules, field hiding, a cross-field rule and a deadline.
- **platform**: a network connection handshake, signed container releases, schema migrations and secrets. Shows that
  nothing in the method is specific to business software, and a watchdog rule.
- **browser**: an AI agent driving a browser. Shows a gateway that decides from the call's own data (no typing into
  password fields), and a page executor that classifies elements itself.
