# Simulator deployment

`.github/workflows/pages-simulator.yml` runs on `main`, manual dispatch and pull requests. It checks out the triggering commit, installs dependencies, regenerates canonical resources, runs lint/typecheck/unit/browser checks, builds `simulator/dist`, uploads only that directory as a Pages artifact and deploys it with the official Pages actions. Playwright browser execution is available in CI; the AndroidHarness Node runtime cannot execute Playwright because its platform is `android`.

Repository settings must use **Settings → Pages → Build and deployment → Source → GitHub Actions**. Deployment is restricted to `main`; no `gh-pages` branch is used. The Vite base path is `/MISSASI/`, so the project-site URL is <https://smokydastona.github.io/MISSASI/>.
