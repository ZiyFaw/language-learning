/* Actual local API/browser regression. The session role augmentation below is UI-only;
 * it never grants backend review authority or represents qualified human review. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { randomUUID, createHash } = require('node:crypto');
const { chromium, request } = require(process.env.PLAYWRIGHT_MODULE ||
  '/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');

const apiURL = process.env.ADMIN_API_URL || 'http://127.0.0.1:8000';
const uiURL = process.env.ADMIN_UI_URL || 'http://127.0.0.1:5173';
for (const value of [apiURL, uiURL]) {
  const url = new URL(value);
  assert(['127.0.0.1', 'localhost', '[::1]'].includes(url.hostname), 'Local fixtures only');
}
const reportPath = process.env.ADMIN_BROWSER_REPORT ||
  path.resolve(__dirname, '../../../artifacts/admin-browser.json');
const token = 'dev:qa-admin';
const report = {
  started_at: new Date().toISOString(), passed: false, checks: [],
  fixture: 'synthetic demo introductions and structural tones; not Mandarin review',
  ui_only_role_augmentation: 'mandarin_reviewer; backend remains unmodified',
};
let stage = 'setup', browser, api, page;
const ids = [randomUUID(), randomUUID()];
const check = (name) => report.checks.push(name);
async function eventually(predicate) {
  const deadline = Date.now() + 15_000;
  while (!(await predicate())) {
    assert(Date.now() < deadline, 'Condition deadline exceeded');
    await new Promise(resolve => setTimeout(resolve, 50));
  }
}
async function post(endpoint, data) {
  return api.post(endpoint, { data, headers: { 'Idempotency-Key': randomUUID() } });
}
async function introductions() {
  const response = await api.get('/v1/admin/introductions');
  assert.equal(response.status(), 200);
  return response.json();
}
async function main() {
  api = await request.newContext({ baseURL: apiURL, timeout: 30_000,
    extraHTTPHeaders: { Authorization: `Bearer ${token}` } });
  stage = 'real_session_authority';
  const sessionResponse = await api.get('/v1/admin/session');
  assert.equal(sessionResponse.status(), 200);
  const session = await sessionResponse.json();
  assert(!session.roles.includes('mandarin_reviewer'));
  for (const role of ['editor', 'reviewer', 'publisher']) assert(session.roles.includes(role));
  check('real_development_session_lacks_qualified_role');

  stage = 'structural_audio_fixture';
  let audioKey = process.env.ADMIN_AUDIO_KEY;
  if (!audioKey) {
    const tone = await api.get('/v1/test-media/tone-v1.wav');
    assert.equal(tone.status(), 200);
    assert.equal(tone.headers()['x-content-notice'], 'Structural audio test, not Mandarin');
    const bytes = await tone.body();
    const uploaded = await api.post('/v1/admin/media', { data: bytes,
      headers: { 'Content-Type': 'audio/wav', 'Idempotency-Key': randomUUID() } });
    assert.equal(uploaded.status(), 200);
    const receipt = await uploaded.json();
    assert.equal(receipt.checksum, createHash('sha256').update(bytes).digest('hex'));
    audioKey = receipt.audio_key;
  }
  assert(audioKey.startsWith('content/'));
  const assetsResponse = await api.get('/v1/admin/assets');
  assert.equal(assetsResponse.status(), 200);
  const assets = await assetsResponse.json();
  assert(Array.isArray(assets), 'Actual editorial assets endpoint returns an array');
  const senseID = process.env.ADMIN_SENSE_ID || assets.find(asset => typeof asset.sense_id === 'string')?.sense_id;
  assert(typeof senseID === 'string' && senseID.length, 'Existing fixture sense required');
  stage = 'import_demo_introductions';
  // Withdrawn versions still occupy the immutable (sense_id, version) key.
  // Inspect every status so repeated runs reserve fresh versions as well.
  const existing = (await introductions()).filter(item => item.sense_id === senseID);
  const maximumVersion = existing.reduce((maximum, item) => {
    assert(Number.isSafeInteger(item.version) && item.version >= 1);
    return Math.max(maximum, item.version);
  }, 0);
  const versions = ids.map((_, index) => maximumVersion + index + 1);
  assert(versions.every(Number.isSafeInteger));
  for (const [index, id] of ids.entries()) {
    const response = await post('/v1/admin/introductions', {
      id, sense_id: senseID, version: versions[index],
      example: `Synthetic browser fixture ${id}; not Mandarin teaching content.`,
      pronunciation_audio_key: audioKey, demo: true,
      provenance: { source: 'synthetic-browser-regression', license: 'project-development-only' },
    });
    assert.equal(response.status(), 200);
  }
  const before = (await introductions()).filter(item => ids.includes(item.id));
  assert.equal(before.length, 2);
  for (const item of before) {
    assert.equal(item.pronunciation_audio_key, audioKey);
    assert.equal(item.provenance.source, 'synthetic-browser-regression');
    assert.equal(item.review, null);
  }
  check('actual_api_returns_immutable_review_metadata');

  browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH || '/usr/bin/chromium',
    headless: true, args: ['--no-sandbox'] });
  page = await browser.newPage();
  page.setDefaultTimeout(15_000);
  let pageErrors = 0, blockedPosts = 0, credentialedMediaRequests = 0;
  page.on('pageerror', () => pageErrors++);
  page.on('request', req => {
    if (req.resourceType() === 'media' && req.headers().authorization) credentialedMediaRequests++;
    if (req.method() === 'POST' && new URL(req.url()).pathname === `/v1/admin/introductions/${ids[1]}/review`)
      blockedPosts++;
  });
  await page.route('**/v1/admin/session', async route => {
    // ONLY this displayed session response changes. All mutations reach the real API.
    const response = await route.fetch();
    assert.equal(response.status(), 200);
    const body = await response.json();
    await route.fulfill({ response, json: { ...body, roles: [...body.roles, 'mandarin_reviewer'] } });
  });
  stage = 'browser_connect';
  await page.goto(uiURL);
  await page.getByLabel('OIDC ID token').fill(token);
  await page.getByRole('button', { name: 'Connect', exact: true }).click();
  await page.getByRole('button', { name: 'Introductions', exact: true }).click();
  const panel = page.locator('section').filter({ has: page.getByRole('heading', { name: 'Dedicated introductions', exact: true }) }).first();
  const cards = ids.map((id, index) => panel.locator('li').filter({ has: page.getByRole('heading', { name: `${id} · v${versions[index]}`, exact: true }) }));
  await cards[1].waitFor();
  const reason = panel.getByLabel('Findings or withdrawal reason');
  stage = 'confirmation_cannot_authorize_other_version';
  await reason.fill('Synthetic browser guard regression; no qualified review performed.');
  await cards[0].getByRole('checkbox').check();
  assert.equal(await cards[1].getByRole('checkbox').isChecked(), false);
  await eventually(async () => cards[1].getByRole('button', { name: 'review introduction', exact: true }).isEnabled());
  await cards[1].getByRole('button', { name: 'review introduction', exact: true }).click();
  await eventually(async () => (await panel.getByRole('status').first().textContent()).includes('Confirm the qualified review and reviewer identity.'));
  assert.equal(blockedPosts, 0);
  const unchanged = (await introductions()).find(item => item.id === ids[1]);
  assert.equal(unchanged.status, before.find(item => item.id === ids[1]).status);
  assert.equal(unchanged.revision, before.find(item => item.id === ids[1]).revision);
  check('A_confirmation_cannot_send_B_review_or_mutate_B');
  await cards[1].getByRole('checkbox').check();
  assert.equal(await cards[0].getByRole('checkbox').isChecked(), false);
  check('selecting_B_clears_A_confirmation');

  stage = 'real_backend_rejects_ui_only_role';
  const denied = page.waitForResponse(response => new URL(response.url()).pathname === `/v1/admin/introductions/${ids[1]}/review` && response.request().method() === 'POST');
  await cards[1].getByRole('button', { name: 'review introduction', exact: true }).click();
  assert.equal((await denied).status(), 403);
  await eventually(async () => (await panel.getByRole('status').first().textContent()).includes('forbidden'));
  assert.equal((await introductions()).find(item => item.id === ids[1]).status, 'draft');
  check('confirmed_UI_review_still_rejected_403_by_real_backend');

  stage = 'metadata_and_audio_preview';
  await cards[0].locator('summary').click();
  const metadata = JSON.parse(await cards[0].locator('pre').textContent());
  assert.equal(metadata.checksum, before.find(item => item.id === ids[0]).checksum);
  assert.equal(metadata.provenance.source, 'synthetic-browser-regression');
  assert.equal(metadata.pronunciation_audio_key, audioKey);
  assert.equal(metadata.review, null);
  const descriptorResponse = page.waitForResponse(response => new URL(response.url()).pathname.startsWith('/v1/admin/media/content/'));
  await cards[0].getByRole('button', { name: 'Load audio preview', exact: true }).click();
  const descriptor = await descriptorResponse;
  assert.equal(descriptor.status(), 200);
  const descriptorBody = await descriptor.json();
  await cards[0].locator('audio[controls]').waitFor();
  assert.equal(await cards[0].locator('audio').getAttribute('src'), new URL(descriptorBody.url).href);
  await eventually(async () => cards[0].locator('audio').evaluate(audio => audio.readyState >= 1));
  assert.equal(credentialedMediaRequests, 0);
  check('browser_shows_metadata_and_loads_audio_without_forwarding_bearer_token');

  stage = 'publication_and_learner_guards';
  assert.equal(await cards[0].getByRole('button', { name: 'publish introduction', exact: true }).isDisabled(), true);
  const publish = await post(`/v1/admin/introductions/${ids[0]}/publish`, {
    expected_revision: before.find(item => item.id === ids[0]).revision, reason: 'Synthetic demo guard regression',
  });
  assert.equal(publish.status(), 422);
  const learner = await api.get('/v1/admin/introductions', { headers: { Authorization: `Bearer dev:browser-learner-${randomUUID()}` } });
  assert.equal(learner.status(), 403);
  const afterPublish = (await introductions()).find(item => item.id === ids[0]);
  assert.equal(afterPublish.status, 'draft');
  assert.equal(afterPublish.revision, before.find(item => item.id === ids[0]).revision);
  check('demo_publish_disabled_and_real_API_422_without_mutation');
  check('learner_editorial_list_rejected_403');

  stage = 'successful_action_clears_fields';
  await cards[0].getByRole('checkbox').check();
  const withdrawal = page.waitForResponse(response => new URL(response.url()).pathname === `/v1/admin/introductions/${ids[0]}/withdraw` && response.request().method() === 'POST');
  await cards[0].getByRole('button', { name: 'withdraw introduction', exact: true }).click();
  assert.equal((await withdrawal).status(), 200);
  await eventually(async () => (await panel.getByRole('status').first().textContent()).includes('Introduction withdraw saved.'));
  assert.equal(await reason.inputValue(), '');
  for (const card of cards) assert.equal(await card.getByRole('checkbox').isChecked(), false);
  const withdrawn = (await introductions()).find(item => item.id === ids[0]);
  assert.equal(withdrawn.status, 'withdrawn');
  assert.equal(withdrawn.revision, before.find(item => item.id === ids[0]).revision + 1);
  check('actual_successful_withdrawal_clears_reason_and_confirmation');
  assert.equal(pageErrors, 0);
  check('zero_browser_page_errors');
  report.passed = true;
}
main().catch(() => {
  // Deliberately omit exception text, request bodies, URLs, tokens and content.
  report.failed_stage = stage;
  process.exitCode = 1;
}).finally(async () => {
  // Retire only this run's synthetic drafts; immutable records remain auditable.
  if (api) {
    try {
      const rows = await introductions();
      for (const item of rows.filter(row => ids.includes(row.id) && row.status !== 'withdrawn')) {
        const result = await post(`/v1/admin/introductions/${item.id}/withdraw`, {
          expected_revision: item.revision, reason: 'Retire synthetic browser regression fixture',
        });
        assert.equal(result.status(), 200);
      }
      report.fixtures_retired = true;
    } catch {
      report.fixtures_retired = false;
      report.passed = false;
      process.exitCode = 1;
    }
  }
  if (browser) await browser.close();
  if (api) await api.dispose();
  report.finished_at = new Date().toISOString();
  fs.mkdirSync(path.dirname(reportPath), { recursive: true });
  fs.writeFileSync(reportPath, `${JSON.stringify(report, null, 2)}\n`);
  console.log(JSON.stringify(report));
});
