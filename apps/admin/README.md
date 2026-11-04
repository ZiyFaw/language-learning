# Editorial console

Run the backend at `127.0.0.1:8000`, then `npm ci && npm run dev` here. Vite proxies `/v1` to the backend. Open the local URL and enter a short-lived OIDC ID token with the required roles. The backend validates its issuer, signature and client audience, matching the native application's token contract. Development only: the backend's explicit development identity format can be used. Tokens remain in memory; never save a token to project files. Production deployment must serve over HTTPS behind the configured identity provider.

The content library imports draft Asset JSON, shows immutable text/question evidence/provenance, validates, records human editorial review, publishes and withdraws/quarantines. Server authorization and the qualified reviewer role are decisive; a checkbox is not an approval credential. Publishers use the server's stored review of the exact version. Demo publication is disabled in the interface and rejected by the server.

The disputes tab requires support access; corrected evidence additionally requires assessment reviewer access. A correction is sent as the complete WritingEvidence contract, never an arbitrary client-computed score. Retained evidence reads are audited. Other fields and outcomes remain server controlled.

`npm run build` runs TypeScript and Vite; `npm test` checks request/error behavior and editorial checklist validation. These checks do not substitute for browser journeys or qualified human content review.

The Vocabulary metadata tab searches the canonical catalog and imports complete frequency/framework source manifests alongside lexical entries. The server forces source-rights validation for deployed environments; client JSON cannot disable it. The Introductions tab imports dedicated teaching examples and exposes qualified review, publication and withdrawal without reusing assessed passages. The disputes tab supports explicit invalidation as well as a corrected writing assessment; both require assessment-reviewer authority and replay downstream progress.

Validation issue codes are displayed when an asset needs repair. A valid draft does not imply qualified language review. Publication permits only `content/` audio object keys; learner recordings must never be republished as curriculum audio. The guarded structural tone key is a test-only exception.

Draft audio preview obtains a short-lived signed storage URL from the editorial media endpoint. The operator token is sent only to the API, never to the audio object URL. Editors, reviewers, publishers and support can inspect referenced content audio; learner media is excluded. Inspect every localized question variant and the complete immutable payload before review. Introduction inspection includes pronunciation audio, provenance and the saved review. Playback failures and expired links require reloading the preview; successful playback does not complete human review.

The draft import sections include a bounded raw-audio upload. Choose a WAV, MP3 or M4A recording up to 8 MB; the API parses its actual container and enforces the two-minute limit. A SHA-256-checked receipt supplies the content key, checksum and duration. Attach that key to a new asset or introduction version and retain rights attribution. Upload does not publish, approve, or replace an existing version. Uncertain retries reuse the same idempotency key.
