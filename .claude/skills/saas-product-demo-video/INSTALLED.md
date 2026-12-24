# Install notes

Source: https://github.com/noamdorr/saas-product-demo-video (commit c93c00f, v2.2.0, MIT license, see LICENSE).
Copied from `skills/saas-product-demo-video/` in that repo, unmodified apart from this file and LICENSE.

## Running in Claude Code cloud sessions

- Install the Python dependency for beat detection: `pip install librosa`.
- Remotion's own browser download (remotion.media) is blocked. Render with the
  preinstalled full Chromium instead of the headless shell, which does not
  trust the session's proxy certificate:
  `npx remotion render Master out/master.mp4 --browser-executable=/opt/pw-browsers/chromium`
  (same flag for `remotion still`).
- The sample sound effects on remotion.media are blocked too; supply sound files locally.
