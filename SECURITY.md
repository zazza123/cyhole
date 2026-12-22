# Security policy

## Supported versions

Security fixes are released for the latest version only.

| Version | Supported |
|---|---|
| latest | ✅ |
| older | ❌ |

## Reporting a vulnerability

**Do not report security vulnerabilities in public issues, discussions or pull
requests.**

Report them privately through either channel:

- **GitHub Security Advisories** (preferred): the
  [*Report a vulnerability*](https://github.com/zazza123/cyhole/security/advisories/new)
  button in the Security tab of this repository.
- **Email**: `andrea.zanini@andromedalabs.io`, with the subject
  `[cyhole][security] <short description>`.

Please include:

- what the issue is and what an attacker could achieve with it;
- steps to reproduce, or a proof of concept;
- the affected cyhole version, Python version and interaction;
- a suggested mitigation, if you have one.

**Do not include a working API key**, yours or anyone else's: replace it with a
placeholder.

cyhole handles your API keys, and some of its requests move value: a way to
**expose a key** — in an error message, a log or a URL that cyhole prints — or
to **send a request somewhere other than the API it names** is a security issue
and belongs here. A vulnerability of the API itself belongs to its provider.

## What happens next

- An acknowledgement within **7 days**.
- A fix or a mitigation plan within **30 days**, depending on severity and
  complexity.
- A disclosure date agreed with you before any advisory or release notes are
  published.

Thank you for helping keep cyhole and its users safe.
