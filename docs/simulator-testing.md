# Simulator testing

The simulator checks are run from `simulator/`:

```bash
npm ci
npm run lint
npm run typecheck
npm test
npm run build
npm run test:browser
```

Unit tests exercise reducer transitions, companion pairing, controls, persistence, themes, manifests, scenarios and laboratories. Browser tests exercise shared-session navigation and local theme persistence. Playwright browser binaries are installed by CI; AndroidHarness itself cannot launch Playwright because its Node platform is `android`, so browser tests must run in CI or a supported desktop runner.
