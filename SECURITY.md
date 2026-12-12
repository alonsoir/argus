# Security Policy

aRGus NDR is a **research artifact, not a production system** (see the [README](README.md)). It is developed by a
single maintainer, on a best-effort basis. Security reports are nonetheless welcome and taken seriously: the project
exists to protect hospitals and other civilian critical infrastructure, and a weakness in a defensive tool is worse
than no tool at all.

## Supported Versions

There are no maintained release branches. Security fixes land only on `main`; the `pre-release-*` tags are snapshots
and are not patched.

| Version                          | Supported          |
| -------------------------------- | ------------------ |
| `main` (latest commit)           | :white_check_mark: |
| any `pre-release-*` tag or older | :x:                |

## Reporting a Vulnerability

**Please do not report security vulnerabilities through public GitHub issues, pull requests or discussions.**

Report them privately through GitHub's private vulnerability reporting:

1. Go to the [Security tab](https://github.com/alonsoir/argus/security) of this repository.
2. Click **"Report a vulnerability"** (or open
   [a new draft advisory](https://github.com/alonsoir/argus/security/advisories/new) directly).
3. Fill in the form. Only the maintainer can see it.

Please include as much of the following as you can:

- the component and file(s) affected (for example `sniffer`, `ml-detector`, `firewall-acl-agent`, the etcd-server,
  the provisioning scripts or the `Vagrantfile`), and the commit you tested;
- the type of issue (for example memory corruption, command injection, authentication or authorization bypass, key
  or secret exposure, a check that can be skipped, a third-party artifact installed without verification);
- step-by-step instructions to reproduce it, ideally in the lab (`vagrant up`), with any proof-of-concept code,
  packet captures or configuration needed;
- the impact as you understand it: what an attacker can do, and from where (the monitored network, a lab VM, the
  host).

### Proposing a fix

If you want to contribute a fix, propose it **inside the private advisory**: GitHub lets you create a temporary
private fork from the advisory and open a pull request there. The fix is reviewed in private and merged into `main`
when the advisory is published. Please do not open a public pull request for an undisclosed vulnerability.

### What to expect

- **Acknowledgement**: within 7 days of the report.
- **Assessment**: the maintainer reproduces the issue in the lab and tells you whether it is accepted, with the
  reasoning. Findings are measured, not voted: a report is accepted when it can be reproduced.
- **Fix**: accepted issues are fixed on `main` with a test that fails before the fix and passes after it, and the fix
  goes through the project's full quality gate (EMECAS) before it is merged.
- **Disclosure**: coordinated. The advisory is published once the fix is on `main`, or 90 days after the report,
  whichever comes first, unless we agree on a different date. You will be credited in the advisory unless you prefer
  not to be.
- If a report is declined, you will be told why. You are free to disclose a declined report.

## Scope

In scope: the code in this repository (the pipeline components, the shared libraries, the adapters, the control-plane
services, the Makefile and the provisioning scripts), and the way it fetches and verifies third-party software.

Out of scope, or known and documented:

- **Lab-only credentials and defaults** used by the Vagrant lab and its development targets (for example the Vault
  development token or Vagrant's own SSH setup). They exist to make the lab reproducible; reports about them are
  welcome only if they show that a lab-only secret can reach a production build.
- **Vulnerabilities in third-party software** (Debian, Suricata, Zeek, Wazuh, Falco, Vault, etcd, libbpf, ONNX
  Runtime and the rest). Please report those to their maintainers. Reports about how aRGus *installs or uses* them are
  in scope.
- **Exceptions already documented** in the README, such as the Vagrant base box, which has no checksum because Debian
  publishes none.
- Findings from automated scanners without a demonstrated path to exploitation.

## Safe harbor

Research done in good faith against your own copy of the lab, following this policy, is welcome. Do not test against
systems you do not own or are not authorized to test, and do not access, modify or destroy other people's data.
