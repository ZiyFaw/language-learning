#!/bin/bash
# Explicitly invoked distribution preparation; no App Store public release action exists.
set -euo pipefail
: "${RUNNER_TEMP:?Run on an isolated macOS CI runner}"
: "${APPLE_TEAM_ID:?Configure the Apple team}"
: "${BUILD_NUMBER:?Supply a unique build number}"
: "${SIGNING_CERTIFICATE_BASE64:?Configure distribution certificate}"
: "${SIGNING_CERTIFICATE_PASSWORD:?Configure certificate password}"
: "${PROVISIONING_PROFILE_BASE64:?Configure App Store provisioning profile}"
python3 - <<'PY'
import os
from urllib.parse import urlparse
assert os.environ['BUILD_NUMBER'].isdigit(), 'Build number must be numeric'
for key in ('API_BASE_URL','OIDC_AUTHORIZE_URL','OIDC_TOKEN_URL'):
    parsed=urlparse(os.environ[key])
    assert parsed.scheme == 'https' and parsed.hostname and parsed.hostname not in {'localhost','127.0.0.1'}, f'{key} must be a configured HTTPS deployment'
assert os.environ.get('OIDC_CLIENT_ID'), 'OIDC client identifier required'
PY
signing_dir="$(mktemp -d "$RUNNER_TEMP/language-signing.XXXXXX")"
export LL_SIGNING_DIR="$signing_dir"
keychain="$signing_dir/signing.keychain-db"
keychain_password="$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
profile_path=''
cleanup() {
  python3 - <<'PY_CLEANUP'
import json, os, subprocess
from pathlib import Path
saved=Path(os.environ['LL_SIGNING_DIR'])/'keychain-search-list.json'
if saved.exists():
    subprocess.run(['security','list-keychains','-d','user','-s',*json.loads(saved.read_text())],check=False)
PY_CLEANUP
  security delete-keychain "$keychain" >/dev/null 2>&1 || true
  if [ -n "$profile_path" ]; then rm -f "$profile_path"; fi
  rm -rf "$signing_dir"
}
trap cleanup EXIT
python3 - <<'PY'
import base64,os
from pathlib import Path
root=Path(os.environ['LL_SIGNING_DIR'])
for key,name in [('SIGNING_CERTIFICATE_BASE64','certificate.p12'),('PROVISIONING_PROFILE_BASE64','profile.mobileprovision')]:
    (root/name).write_bytes(base64.b64decode(os.environ[key],validate=True))
PY
python3 - <<'PY_SAVE'
import json,os,shlex,subprocess
from pathlib import Path
keys=shlex.split(subprocess.check_output(['security','list-keychains','-d','user'],text=True))
(Path(os.environ['LL_SIGNING_DIR'])/'keychain-search-list.json').write_text(json.dumps(keys))
PY_SAVE
security create-keychain -p "$keychain_password" "$keychain"
python3 - <<'PY_ADD'
import json,os,subprocess
from pathlib import Path
root=Path(os.environ['LL_SIGNING_DIR'])
keys=json.loads((root/'keychain-search-list.json').read_text())
subprocess.run(['security','list-keychains','-d','user','-s',str(root/'signing.keychain-db'),*keys],check=True)
PY_ADD
security set-keychain-settings -lut 21600 "$keychain"
security unlock-keychain -p "$keychain_password" "$keychain"
security import "$signing_dir/certificate.p12" -P "$SIGNING_CERTIFICATE_PASSWORD" -k "$keychain" -T /usr/bin/codesign -T /usr/bin/security
security set-key-partition-list -S apple-tool:,apple:,codesign: -s -k "$keychain_password" "$keychain" >/dev/null
security cms -D -i "$signing_dir/profile.mobileprovision" > "$signing_dir/profile.plist"
profile_uuid="$(python3 -c 'import os,plistlib; print(plistlib.load(open(os.environ["LL_SIGNING_DIR"]+"/profile.plist","rb"))["UUID"])')"
profile_name="$(python3 -c 'import os,plistlib; print(plistlib.load(open(os.environ["LL_SIGNING_DIR"]+"/profile.plist","rb"))["Name"])')"
mkdir -p "$HOME/Library/MobileDevice/Provisioning Profiles"
profile_path="$HOME/Library/MobileDevice/Provisioning Profiles/$profile_uuid.mobileprovision"
cp "$signing_dir/profile.mobileprovision" "$profile_path"
export LL_PROFILE_NAME="$profile_name"
python3 - <<'PY'
import os,plistlib
from pathlib import Path
options={'method':'app-store-connect','teamID':os.environ['APPLE_TEAM_ID'],'signingStyle':'manual','signingCertificate':'Apple Distribution','provisioningProfiles':{'com.ziyfaw.languagelearning':os.environ['LL_PROFILE_NAME']},'destination':'export'}
(Path(os.environ['LL_SIGNING_DIR'])/'ExportOptions.plist').write_bytes(plistlib.dumps(options))
PY
xcodegen generate --spec apps/ios/project.yml
/usr/libexec/PlistBuddy -c "Set :CFBundleVersion $BUILD_NUMBER" apps/ios/Info.plist
xcodebuild -project apps/ios/LanguageLearning.xcodeproj -scheme LanguageLearning -configuration Release -destination 'generic/platform=iOS' -archivePath "$signing_dir/LanguageLearning.xcarchive" DEVELOPMENT_TEAM="$APPLE_TEAM_ID" CODE_SIGN_STYLE=Manual CODE_SIGN_IDENTITY='Apple Distribution' PROVISIONING_PROFILE_SPECIFIER="$profile_name" OTHER_CODE_SIGN_FLAGS="--keychain $keychain" CURRENT_PROJECT_VERSION="$BUILD_NUMBER" API_BASE_URL="$API_BASE_URL" OIDC_AUTHORIZE_URL="$OIDC_AUTHORIZE_URL" OIDC_TOKEN_URL="$OIDC_TOKEN_URL" OIDC_CLIENT_ID="$OIDC_CLIENT_ID" archive
mkdir -p artifacts/distribution
xcodebuild -exportArchive -archivePath "$signing_dir/LanguageLearning.xcarchive" -exportOptionsPlist "$signing_dir/ExportOptions.plist" -exportPath artifacts/distribution
if [ "${UPLOAD_TESTFLIGHT:-false}" = true ]; then
  : "${ASC_KEY_ID:?App Store Connect API key identifier required}"
  : "${ASC_ISSUER_ID:?App Store Connect API issuer required}"
  : "${ASC_PRIVATE_KEY_BASE64:?App Store Connect private key required}"
  mkdir -p "$signing_dir/private_keys"
  python3 - <<'PY'
import base64,os
from pathlib import Path
key_id=os.environ['ASC_KEY_ID']
assert key_id.isalnum(), 'Invalid key identifier'
(Path(os.environ['LL_SIGNING_DIR'])/'private_keys'/f'AuthKey_{key_id}.p8').write_bytes(base64.b64decode(os.environ['ASC_PRIVATE_KEY_BASE64'],validate=True))
PY
  export API_PRIVATE_KEYS_DIR="$signing_dir/private_keys"
  xcrun altool --upload-app --type ios --file artifacts/distribution/LanguageLearning.ipa --apiKey "$ASC_KEY_ID" --apiIssuer "$ASC_ISSUER_ID"
fi
