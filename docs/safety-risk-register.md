# Homework Helper — Safety and Risk Register

**Draft version:** 1.0  
**Last reviewed:** 6 December 2026  
**Status:** Pre-launch working document. Not a legal opinion, formal privacy impact assessment, security audit or certification.

This register identifies material risks for an AI homework assistant that may be used by school students, including children. Risk levels are preliminary qualitative ratings and must be validated by the operator before release.

## Risk ratings

- **Critical:** could cause serious harm, legal exposure or a launch-blocking failure; must be addressed before public release.
- **High:** significant likelihood or impact; requires a documented mitigation and owner.
- **Medium:** manageable with controls and monitoring.
- **Low:** limited foreseeable impact, still monitored.

## Risk register

| Risk | Initial level | Potential impact | Required controls / launch action |
|---|---|---|---|
| Child privacy and collection of identifying information | Critical | Children disclose names, school, contact details, photos, disability/health or family information | Minimise collection; prominent warnings; no unnecessary accounts; assess applicable child privacy laws and app-store rules; complete privacy impact assessment; define lawful basis/consent and deletion process; test data flows |
| Invalid or absent parental consent / age assurance | Critical | Children use the service without required parent/carer authorisation or safeguards | Do not treat the local checkbox as verified parental consent; decide target ages and jurisdictions; obtain legal advice; implement required age/parental controls before child-directed public launch |
| Harmful, sexual, violent or otherwise unsuitable AI output | Critical | A child receives distressing or dangerous content | Add layered input/output safety controls and provider safety settings; test abuse cases; provide clear exit/reporting route; establish human incident escalation; block high-risk use cases |
| Incorrect educational answers / hallucinations | High | Student learns or submits incorrect information | Label output as AI-generated; encourage verification; add examples and feedback; regression-test common subjects; never present as authoritative |
| Self-harm, abuse, crisis or emergency disclosures | Critical | User relies on app instead of urgent human support | Explicitly state app is not monitored or emergency service; provide locally appropriate crisis directions; define safeguarding escalation; never promise live monitoring |
| Sensitive data sent to Gemini or hosting provider | Critical | Third-party processing, retention or disclosure beyond user expectations | Map all data flows; review provider terms, settings and regions; minimise prompt data; publish accurate retention disclosures; assess contractual and privacy requirements |
| Unknown server logs and retention | Critical | Operator cannot accurately answer deletion/access questions | Inspect actual hosting logs, proxy logs, backups and provider retention; document retention periods and deletion process; do not claim no retention until verified |
| API key theft, quota abuse or unexpected bills | High | Service outage, financial loss, unauthorised use | Keep key server-side; rotate secrets; configure provider quotas/budget alerts; add per-IP/device rate limits and request limits; monitor usage; create incident playbook |
| Prompt injection / malicious input | High | AI ignores tutor constraints or produces unsafe content | Treat all user input as untrusted; constrain output and tools; do not expose secrets or privileged actions; test prompt-injection and jailbreak cases |
| Uploads or screen capture expose private information | High | Personal messages, accounts, health records or third-party data are captured | Clear warnings; user-controlled picker; single-frame capture; local OCR; review extracted text before submit; avoid storing files; test mobile behaviour |
| OCR errors | Medium | Incorrect question or equation is sent to AI | Require user review and editing; show text before submission; provide manual entry fallback |
| Cybersecurity vulnerabilities and dependency compromise | High | Data exposure, service compromise or supply-chain attack | Dependency scanning; pinned/maintained dependencies; security headers; patch schedule; access controls; secret scanning; vulnerability response |
| Denial of service / scraping | High | Service unavailable and costs rise | Add production-grade rate limiting, quotas, abuse detection, request size/time limits and monitoring; test load |
| Cross-origin and API abuse | High | Untrusted sites call API or consume quota | Maintain strict CORS allowlist; validate origins; never rely on CORS as authentication; rate limit independently |
| Third-party script / CDN compromise | High | Tesseract CDN script could be altered or unavailable | Self-host or pin with integrity protection; monitor dependency changes; document external scripts and vendor access |
| Accessibility and inclusion failures | Medium | Students with disability or assistive technology cannot use app safely/effectively | Test keyboard, screen readers, zoom, contrast, plain language and mobile layouts; obtain user testing |
| Academic integrity misuse | Medium | Students submit copied work or violate school policy | Tutor-first prompts; hints/quiz modes; explain responsible use; remind users to follow school rules |
| Copyright and unauthorised uploads | Medium | User uploads copyrighted or confidential work | Tell users only to submit material they are authorised to use; assess takedown and complaint process |
| Legal / consumer law / misleading claims | High | Terms or marketing overstate safety, accuracy or compliance | Legal review of terms, privacy, marketing and disclaimers; do not claim certified, safe for children or legally compliant without evidence |
| Store rejection / children's category obligations | High | Apple/Google reject app or require changes | Review current Apple and Google policies, target-age declarations, data safety labels, SDK disclosures, parental gates, moderation and native-app value before submission |
| Incident response failure | High | Breach or child-safety incident is not contained or escalated | Name responsible operator; establish monitored contact, incident triage, evidence preservation, notification obligations and escalation drills |
| Misleading consent screen | High | User thinks checkbox is a legal waiver or parent consent proof | State acceptance is a local acknowledgement only; version policies; provide links; do not waive non-excludable rights; obtain separate verified consent if legally required |

## Current product facts to verify

The repository currently indicates:

- A typed question is sent to the FastAPI backend and forwarded to Google's Gemini API.
- OCR for an uploaded image runs in the browser; extracted text is submitted only when the user sends the question.
- Screen capture is user-initiated and the current code captures one frame for local OCR, not continuous streaming.
- The app currently has no user accounts and no saved chat-history feature.
- The current app does not provide an in-app safety report workflow or live human moderation.
- The privacy notice does not yet establish actual hosting-provider log retention, Gemini retention settings, backup deletion, or a complete data-subject request workflow.
- The first-use acknowledgement is stored locally in browser storage and is not an identity or age check.

These facts must be checked against the deployed build and vendor configuration before relying on them.

## Launch blockers — do not publicly launch to children until closed

- [ ] Identify the operator's legal name, business/contact address where required, and monitored privacy/safeguarding contact.
- [ ] Decide target age groups and countries; obtain specialist legal/privacy advice for each market.
- [ ] Complete a privacy impact assessment and child-safety risk assessment.
- [ ] Map every data flow: browser, hosting provider, logs, Gemini, CDN/OCR, backups and monitoring.
- [ ] Confirm provider terms, data processing settings, data region and retention periods.
- [ ] Publish accurate collection, use, disclosure, retention, access, correction and deletion information.
- [ ] Decide and implement required parental consent and age assurance. The local acceptance checkbox is not enough where verified consent is required.
- [ ] Add robust input/output safety filters and test child-safety scenarios, prompt injection and harmful content.
- [ ] Establish an abuse/safety reporting channel and a documented, staffed escalation process.
- [ ] Implement production rate limiting, quotas, budget alerts, monitoring and abuse response.
- [ ] Review third-party scripts and dependencies; pin or self-host critical browser code where practical.
- [ ] Complete accessibility, security and penetration testing.
- [ ] Complete Apple App Store and Google Play policy review, privacy labels/data safety declarations and store listing checks.
- [ ] Have qualified legal counsel review policies, terms, disclaimers, marketing and jurisdiction-specific obligations.

## Operational ownership

The operator must assign a named person to own each control, set a due date, record evidence of completion and re-review this register after material changes, incidents, new AI models, new vendors or changes to target age groups. Unresolved Critical risks are launch blockers.

## Incident response minimum

1. Protect users first; suspend affected functionality if ongoing harm or exposure is possible.
2. Preserve relevant technical evidence securely and limit access.
3. Revoke or rotate exposed credentials and contain unauthorised access.
4. Assess whether personal information or child-safety information was exposed.
5. Obtain legal/privacy advice on notification and reporting duties and meet applicable deadlines.
6. Communicate clearly with affected users/parents/guardians where required.
7. Document root cause, corrective action and lessons learned; update this register.

## Review and approval

**Prepared for:** Homework Helper project  
**Approved by operator:** Not yet approved  
**Legal/privacy review:** Not yet completed  
**Next review:** Before any public or child-directed launch
