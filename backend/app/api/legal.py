"""Public legal and consent disclosures served directly from the application origin."""

from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter(tags=["legal"])

_PAGE_STYLE = """
  body {
    margin: 0;
    background: #0c0d0f;
    color: #f3f1ec;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    line-height: 1.65;
  }
  main {
    max-width: 720px;
    margin: 0 auto;
    padding: 48px 20px 64px;
  }
  .eyebrow {
    font-size: 12px;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #e2a84b;
    margin: 0 0 10px;
  }
  h1 {
    font-size: 32px;
    line-height: 1.2;
    margin: 0 0 20px;
  }
  h2 {
    font-size: 18px;
    margin: 28px 0 8px;
    color: #ffffff;
  }
  p, li {
    color: #c8c5bd;
    font-size: 15px;
  }
  a {
    color: #e2a84b;
  }
  .nav {
    margin-top: 36px;
    padding-top: 20px;
    border-top: 1px solid #262930;
    font-size: 14px;
  }
"""


@router.get("/privacy", response_class=HTMLResponse, include_in_schema=False)
async def privacy_policy() -> HTMLResponse:
    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Privacy Policy — LensCraft</title>
  <style>{_PAGE_STYLE}</style>
</head>
<body>
  <main>
    <p class="eyebrow">LensCraft</p>
    <h1>Privacy Policy</h1>
    <p>Effective date: November 28, 2026</p>
    <p>
      LensCraft is an autonomous photography Companion built for hobbyists and submitted to the
      Firebase #BuildHybridAI Hackathon. This policy explains what information the app handles when
      you use the web desk or Android client.
    </p>

    <h2>1. Information We Collect</h2>
    <ul>
      <li>
        <strong>Google Account Identity:</strong> When you sign in with Google, LensCraft
        receives your basic profile (account identifier, email address, display name, and avatar
        URL) solely to maintain your photography workspace.
      </li>
      <li>
        <strong>Optional Google Drive Access (<code>drive.file</code>):</strong> Only if you
        explicitly connect Google Drive or choose files via Google Picker, LensCraft accesses only
        the files you select or reviewed outputs written into your <code>LensCraft</code> folder.
      </li>
      <li>
        <strong>Uploaded Shots &amp; Camera Media:</strong> Still images you upload or approve via
        Android Phone Source are stored on configured application storage to compute EXIF/pixel
        measurements, visual Evidence overlays, Shoot Records, Experiments, and downloadable
        Deconstruction stories.
      </li>
    </ul>

    <h2>2. AI &amp; Model Processing</h2>
    <p>
      LensCraft processes your selected Shots with Google Gemini and Firebase AI Logic (on-device
      Gemini Nano when supported, falling back to cloud Gemini protected by Firebase App Check) to
      produce structured photography readings. LensCraft does not sell your images or use them for
      advertising.
    </p>

    <h2>3. Data Retention &amp; Deletion</h2>
    <p>
      You stay in control of your records. Signing out ends your session, disconnecting Google Drive
      revokes stored refresh tokens without deleting your Drive files, and deleting your account
      (via Settings on Android or <code>DELETE /api/account</code>) removes your LensCraft profile,
      Shots, Runs, and stored media.
    </p>

    <h2>4. Contact</h2>
    <p>Questions about this policy can be directed to nishantma05@gmail.com.</p>

    <div class="nav">
      <a href="/login">Back to LensCraft</a> &middot; <a href="/terms">Terms of Service</a>
    </div>
  </main>
</body>
</html>"""
    return HTMLResponse(content=html)


@router.get("/terms", response_class=HTMLResponse, include_in_schema=False)
async def terms_of_service() -> HTMLResponse:
    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Terms of Service — LensCraft</title>
  <style>{_PAGE_STYLE}</style>
</head>
<body>
  <main>
    <p class="eyebrow">LensCraft</p>
    <h1>Terms of Service</h1>
    <p>Effective date: November 28, 2026</p>
    <p>
      By using LensCraft, you retain full copyright and ownership over every Shot you upload,
      capture, keep, or export.
    </p>
    <h2>1. Permitted Use</h2>
    <p>
      Upload only photography media you own or have permission to analyze. Do not upload unlawful or
      abusive content or attempt automated quota exhaustion against public demo endpoints.
    </p>
    <h2>2. Hackathon Service Notice</h2>
    <p>
      LensCraft is provided as-is as an active hackathon engineering preview. Model interpretations
      are structured photography aids, not factual guarantees or artistic grades.
    </p>
    <div class="nav">
      <a href="/login">Back to LensCraft</a> &middot; <a href="/privacy">Privacy Policy</a>
    </div>
  </main>
</body>
</html>"""
    return HTMLResponse(content=html)
