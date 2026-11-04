# Editorial console

Run the backend at `127.0.0.1:8000`, then `npm ci && npm run dev` here. Vite proxies `/v1` to the backend. Open the local URL and enter a short-lived OIDC access token with the required roles. Development only: the backend's explicit development identity format can be used. Tokens remain in memory; never save a token to project files. Production deployment must serve over HTTPS behind the configured identity provider.

The content library imports draft Asset JSON, shows immutable text/question evidence/provenance, validates, records human editorial review, publishes and withdraws/quarantines. Server authorization and the qualified reviewer role are decisive; a checkbox is not an approval credential. Publishers use the server's stored review of the exact version. Demo publication is disabled in the interface and rejected by the server.

The disputes tab requires support access; corrected evidence additionally requires assessment reviewer access. A correction is sent as the complete WritingEvidence contract, never an arbitrary client-computed score. Retained evidence reads are audited. Other fields and outcomes remain server controlled.

`npm run build` runs TypeScript and Vite; `npm test` checks request/error behavior and editorial checklist validation. These checks do not substitute for browser journeys or qualified human content review.

The Vocabulary metadata tab searches the canonical catalog and imports complete frequency/framework source manifests alongside lexical entries. The server forces source-rights validation for deployed environments; client JSON cannot disable it. The Introductions tab imports dedicated teaching examples and exposes qualified review, publication and withdrawal without reusing assessed passages. The disputes tab supports explicit invalidation as well as a corrected writing assessment; both require assessment-reviewer authority and replay downstream progress.

Validation issue codes are displayed when an asset needs repair. A valid draft does not imply qualified language review. Publication permits only `content/` audio object keys; learner recordings must never be republished as curriculum audio. The guarded structural tone key is a test-only exception.
