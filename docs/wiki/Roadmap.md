# Project Roadmap

This is a working roadmap, not a promise that a feature has shipped. Update status only after code and tests confirm it.

## Current foundation

- [x] FastAPI and Gemini question flow.
- [x] Four guided study modes.
- [x] Browser-side OCR for images.
- [x] User-selected one-frame screen OCR.
- [x] Progressive Web App shell.
- [x] Basic automated tests and GitHub Actions.
- [x] Draft safety, privacy, and user-guide documents.
- [ ] Publish the separate GitHub Wiki pages.
- [ ] Complete and verify root security reporting policy and private reporting configuration.

## Before public launch

- [ ] Configure and verify a monitored security and safeguarding contact.
- [ ] Complete privacy and child-safety impact assessments and legal review.
- [ ] Verify hosting, Gemini, CDN and backup data retention.
- [ ] Add production-grade rate limiting, quotas, cost alerts and abuse monitoring.
- [ ] Add a properly staffed safety reporting and incident escalation process.
- [ ] Conduct accessibility, security and performance testing on real devices.
- [ ] Complete store privacy disclosures, signing and review requirements.

## Performance work

- [ ] Load OCR code only when needed and reuse its worker.
- [ ] Resize very large OCR inputs before processing.
- [ ] Tune layouts and touch targets for phones and tablets.
- [ ] Run repeatable tests on lower-powered phones, iPads and desktop browsers.
