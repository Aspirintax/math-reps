# Math Reps offline edition

This repository is the offline copy of Brett's Math Reps app, served by GitHub Pages at
https://aspirintax.github.io/math-reps/ and installed on his iPad home screen.

The source of truth is the Claude-hosted Math Reps artifact
(slug 3920bd54-e8af-4f17-a26b-cc4a86e09bec, https://claude.ai/artifact/849zAxscHxU9JyFHhGdngs).

Whenever Math Reps changes, update this repository too:
1. Get the artifact's current index.html (claude-artifacts read_file with paths ["index.html"]) and save it, e.g. /tmp/math-reps.html.
2. From the repo root: `python3 tools/build-offline.py /tmp/math-reps.html`
   (rebuilds index.html with the offline-only pieces and bumps the cache version in sw.js).
3. Open index.html in a browser to check it loads with no errors, then commit and push to main.
   Installed copies pick the update up the next time they open with internet, or right away with the
   "Check for update" button at the top (it compares window.BUILD in the page with the version in sw.js).

Offline handwriting: tools/hw.js (reader) and tools/hw-model.json (small digit network, MNIST + R) are injected
by the build script. The reader learns the writer's own handwriting in browser storage (key mathreps-hw);
never clear that key.

Never put progress-wiping changes in: progress lives in the device's browser storage
(keys mathreps, mathreps-prog, mathreps-kid2), and backups use the "Back up progress" button.
