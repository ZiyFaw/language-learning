# Install offline Mandarin practice on iPhone

Personal practice opens directly on a fresh install. The starter package and Mandarin audio are in the app. Day-to-day practice works with the phone offline and needs no account, Windows backend, worker, or paid AI service.

## Build and install

1. Wait for **CI** to succeed on the commit you want to install. On a branch without a CI run for that commit, run **CI** from its Actions page first.
2. Run **Free iPhone test build** on the same branch. Leave `api_base_url` blank. The workflow checks CI for that exact commit, then builds an unsigned Release app.
3. Download `LanguageLearning-unsigned.ipa` from the workflow artifact. Sign and install it using your existing device-signing method. Signing availability and any profile renewal depend on that method. The artifact is available for three days.

GitHub Actions must be available to the repository for the workflow to produce an artifact. The workflow does not sign the IPA or install it on a device. If you have a Mac, you can also generate the project and run it with your own signing team in Xcode. [Native iOS setup](../../apps/ios/README.md)

## Verify practice on the phone

Turn on Airplane Mode and switch Wi-Fi off, then launch the installed app.

- Play the bundled Mandarin listening clip and answer its question. Read the passage and check the reading question.
- Record and replay a speaking response on the phone, then compare it with the reference. Enter a writing response and open its reference and rubric for self-review.
- Close and relaunch the app. Check that your practice progress and saved work are available.
- In Settings, use **Export practice history** or **Delete personal practice data**. Personal practice stays on the device. Keep any exports you need before deleting the app or its data.

The bundled set contains 50 entries from `e000601–e000650`. Personal practice offers the 47 eligible entries. Entries `e000606`, `e000607`, and `e000618` remain quarantined. The app preserves draft and review labels. All listening clips use synthetic Mandarin audio. Practice completion and self-review carry no formal mastery credit.

## Optional connected development testing

Use the connected Debug app to exercise dev login, server-side cycles, and the mock assessment flows. It also has the server-backed **Starter practice** preview of the same authored set.

### Start the Windows backend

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

### Build and install the connected Debug app

1. Connect Windows and iPhone to the same private Wi-Fi network. Run `ipconfig` and find the Wi-Fi adapter's IPv4 address, such as `192.168.1.20`.
2. On the phone, open `http://192.168.1.20:8000/health/live` in Safari, substituting your address. If it does not respond, check the backend window, Windows Firewall's private-network permission for Python, and Wi-Fi client isolation.
3. In GitHub Actions, wait for **CI** on the commit to succeed, then run **Free iPhone test build** on the same branch. Enter `http://192.168.1.20:8000` as `api_base_url`. The address is embedded in the build; use your PC's Wi-Fi address, rather than `127.0.0.1` or `0.0.0.0`.
4. Download the new unsigned IPA artifact and sign/install it using the same Windows method that worked for your current app.
5. In personal practice Settings, choose **Open connected learning**. Allow local-network access, then choose **Use local development account** with `learner-1` or your existing development account. To rehearse server-served content, open **Starter practice** and select an entry.

Install the updated app to use personal practice and the connected app. If the PC's IP address changes later, rebuild with the new address or restore the address used by the installed build.

### Check connected availability

From another PowerShell window while the backend is running:

```powershell
$headers = @{ Authorization = 'Bearer dev:learner-1' }
Invoke-RestMethod -Uri 'http://127.0.0.1:8000/v1/dev/starter' -Headers $headers
```

The response should contain the starter entries. A 404 usually means the old backend is still running or `DEV_STARTER_CONTENT` was not enabled. Restart with the helper above. A package verification error before startup means files are missing or changed; update the checkout and rerun the check:

```powershell
uv run python scripts/content/build_dev_starter.py --check
```

For manual macOS/Linux development, load `.env.example` as described in the root README, retain `APP_ENV=development`, `AUTH_MODE=development`, `DEMO_CONTENT=true`, and `DEV_STARTER_CONTENT=true`, then start the usual API. The starter flag is rejected outside development/test or without demo content. The server-backed Starter practice entry point is Debug-only. Bundled personal practice is available in Debug and Release.
