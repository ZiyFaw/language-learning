# Test the 50-entry starter package on iPhone

The Debug app's **Starter practice** opens the existing `e000601–e000650` package from PR #68. It contains an introduction and listening, reading, speaking, and writing material for each entry, with generated Mandarin MP3s included in the repository. The backend serves these files directly, so starting it does not require an import, a content PR checkout, or a speech-service account.

## Start the Windows backend

Use your existing development clone, Docker Desktop, and `uv`. Stop the old API with Ctrl+C, then run these commands from the repository folder in PowerShell:

```powershell
git switch main
git pull --ff-only
.\scripts\ops\windows_free_test_backend.ps1
```

Keep the window open. The helper installs the pinned Python environment, verifies all 50 entries and their audio checksums, starts the local database and storage services, applies migrations, seeds the existing demo, and serves the API on port 8000. It enables `DEV_STARTER_CONTENT=true` automatically, including when your existing `.env` predates the starter package. Existing development account data is retained.

Starter practice works without the assessment worker. For the original app's mock conversation and writing flows, also run this in a second PowerShell window:

```powershell
.\scripts\ops\windows_free_test_backend.ps1 -Worker
```

The helper expects the local database URL from `.env.example`. If it reports a different database URL, use a development clone configured with that example. Do not point it at a deployed database.

## Build and install the updated iPhone app

1. Connect Windows and iPhone to the same private Wi-Fi network. Run `ipconfig` and find the Wi-Fi adapter's IPv4 address, such as `192.168.1.20`.
2. On the phone, open `http://192.168.1.20:8000/health/live` in Safari, substituting your address. If it does not respond, check the backend window, Windows Firewall's private-network permission for Python, and Wi-Fi client isolation.
3. In GitHub Actions, wait for **CI** on the updated `main` commit to succeed, then run **Free iPhone test build** on `main`. Enter `http://192.168.1.20:8000` as `api_base_url`. The address is embedded in the build; use your PC's Wi-Fi address, rather than `127.0.0.1` or `0.0.0.0`.
4. Download the new unsigned IPA artifact and sign/install it using the same Windows method that worked for your current app.
5. Open the app, allow local-network access, and choose **Use local development account** with `learner-1` or your existing development account. Open **Starter practice** and select an entry.

An older installed app cannot show the new starter screens; install the updated build once. If the PC's IP address changes later, rebuild with the new address or restore the address used by the installed build.

## What to try

- **Listening:** play the generated MP3, answer the single question, and inspect feedback.
- **Reading:** read the passage, answer the single question, and inspect feedback.
- **Speaking:** use the authored situation and goal, record a response, play it back, and compare with the reference after responding.
- **Writing:** write to the authored task, then compare the response with the reference and rubric.

Each module can open independently in this rehearsal. Speaking and writing use self-review; they do not require a paid AI service. The original app's separate assessment flows still use deterministic mocks under this helper. Rehearsal completion does not award formal mastery or modify the normal cycle requirements.

The package preserves draft and pending-review labels. Entries `e000606`, `e000607`, and `e000618` are marked quarantined because their content review remains unresolved. The other 47 entries are the default practice set. All listening clips are synthetic development audio.

## Check availability

From another PowerShell window while the backend is running:

```powershell
$headers = @{ Authorization = 'Bearer dev:learner-1' }
Invoke-RestMethod -Uri 'http://127.0.0.1:8000/v1/dev/starter' -Headers $headers
```

The response should contain the starter entries. A 404 usually means the old backend is still running or `DEV_STARTER_CONTENT` was not enabled. Restart with the helper above. A package verification error before startup means files are missing or changed; update the checkout and rerun the check:

```powershell
uv run python scripts/content/build_dev_starter.py --check
```

For manual macOS/Linux development, load `.env.example` as described in the root README, retain `APP_ENV=development`, `AUTH_MODE=development`, `DEMO_CONTENT=true`, and `DEV_STARTER_CONTENT=true`, then start the usual API. The starter flag is rejected outside development/test or without demo content. Release iOS builds omit the starter entry point.
