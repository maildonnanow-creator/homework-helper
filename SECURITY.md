# Security Policy

Homework Helper takes security reports seriously. This project is maintained as a public repository and may be used by students. Please report suspected vulnerabilities responsibly and protect users' information.

## Supported versions

Security fixes are currently intended for the latest code on the `main` branch. Older commits and unmaintained forks are not guaranteed to receive fixes.

## Report a vulnerability privately

**Do not publish vulnerability details, exploit code, screenshots containing personal information, or a working attack in a public GitHub issue, discussion, pull request, or social post.**

1. Open this repository's **Security** tab.
2. If **Report a vulnerability** / private vulnerability reporting is available, use it to submit a private report to the maintainers.
3. Include the affected page or component, impact, steps to reproduce using a safe test account or test data, and any suggested mitigation.
4. Do not include real students' names, school details, passwords, API keys, private messages, medical information, or other personal data.

If private vulnerability reporting is not available, do not post the vulnerability itself publicly. Contact the repository owner through the verified contact method on their GitHub profile and ask for a private security-reporting channel. **A dedicated monitored security email/contact has not yet been configured for this project.** This must be completed before public launch.

## What to include

- A short description and potential impact.
- The affected URL, file, dependency or commit, if known.
- Clear reproduction steps using non-production test data.
- The version, browser or device involved.
- Any practical mitigation you recommend.

Please allow the maintainer reasonable time to investigate and coordinate a fix before public disclosure. Do not access, alter, download or retain other people's data; do not disrupt the service; and do not test against real students or other users.

## Scope and limitations

This policy covers the Homework Helper source code and project-controlled configuration. Third-party services such as Google Gemini, hosting providers, app stores, browsers and CDNs have their own security reporting processes; report their vulnerabilities through their respective official channels.

The project currently has no published response-time guarantee or staffed 24/7 security team. A report is not an emergency response channel. If an incident is actively exposing user data, use the provider's urgent security process as well as notifying the project maintainer.

## Maintainer checklist

Before public launch, the operator must:
- Enable GitHub private vulnerability reporting for this repository, if eligible.
- Configure a dedicated monitored security contact and publish it here.
- Assign a security response owner and define triage/response targets.
- Review dependency alerts, secrets, access permissions and incident procedures regularly.
- Document how affected users will be notified when required.
