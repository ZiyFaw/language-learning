import { useEffect, useState } from "react";
import { AdminAPI } from "./api";
import { AudioPreview } from "./AudioPreview";
import { AudioUploadPanel } from "./AudioUploadPanel";

type Introduction = {
  id: string;
  sense_id: string;
  version: number;
  example: string;
  status: string;
  revision: number;
  checksum: string;
  demo: boolean;
  pronunciation_audio_key?: string | null;
  provenance?: Record<string, unknown>;
  review?: Record<string, unknown> | null;
};

export function IntroductionsPanel({
  api,
  reviewerID,
  roles,
}: {
  api: AdminAPI;
  reviewerID: string;
  roles: string[];
}) {
  const [items, setItems] = useState<Introduction[]>([]);
  const [source, setSource] = useState("");
  const [reason, setReason] = useState("");
  const [approvedVersion, setApprovedVersion] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  async function load() {
    setItems(await api.call<Introduction[]>("/v1/admin/introductions"));
  }
  async function run(action: () => Promise<void>) {
    setBusy(true);
    setMessage("");
    try {
      await action();
    } catch (error) {
      setMessage(
        error instanceof Error
          ? error.message
          : "Introduction operation failed.",
      );
    } finally {
      setBusy(false);
    }
  }
  useEffect(() => {
    void run(load);
  }, [api]);
  async function action(item: Introduction, operation: string) {
    if (!reason.trim()) {
      setMessage("A review finding or withdrawal reason is required.");
      return;
    }
    if (
      operation === "review" &&
      (approvedVersion !== `${item.id}:${item.checksum}` || !reviewerID.trim())
    ) {
      setMessage("Confirm the qualified review and reviewer identity.");
      return;
    }
    await run(async () => {
      await api.call(
        `/v1/admin/introductions/${encodeURIComponent(item.id)}/${operation}`,
        "POST",
        {
          expected_revision: item.revision,
          reason,
          ...(operation === "review"
            ? {
                review: {
                  reviewer_id: reviewerID,
                  checksum: item.checksum,
                  approved: true,
                  findings: reason,
                },
              }
            : {}),
        },
      );
      setApprovedVersion(null);
      setReason("");
      await load();
      setMessage(`Introduction ${operation} saved.`);
    });
  }
  return (
    <section>
      <div className="toolbar">
        <h2>Dedicated introductions</h2>
        <button disabled={busy} onClick={() => void run(load)}>
          Refresh introductions
        </button>
      </div>
      <p>
        Introduction examples teach the target before assessment and must not
        reuse an assessed passage. Viewing an introduction records exposure
        only. Qualified Mandarin review and publication roles are enforced by
        the server.
      </p>
      <div role="status" aria-live="polite">
        {busy ? "Working…" : message}
      </div>
      <fieldset>
        <legend>Editorial action details</legend>
        <label>
          Reviewer account ID
          <input value={reviewerID} readOnly />
        </label>
        <label>
          Findings or withdrawal reason
          <textarea
            value={reason}
            onChange={(event) => setReason(event.target.value)}
          />
        </label>
      </fieldset>
      <ul>
        {items.map((item) => (
          <li key={item.id}>
            <h3>
              {item.id} · v{item.version}
            </h3>
            <p>
              {item.status} · {item.sense_id}
              {item.demo ? " · Unreviewed development demo" : ""}
            </p>
            <p className="passage">{item.example}</p>
            <AudioPreview api={api} audioKey={item.pronunciation_audio_key} />
            <details>
              <summary>
                Provenance, immutable checksum, and prior review
              </summary>
              <pre>{JSON.stringify(item, null, 2)}</pre>
            </details>
            <label className="check">
              <input
                type="checkbox"
                checked={approvedVersion === `${item.id}:${item.checksum}`}
                onChange={(event) =>
                  setApprovedVersion(
                    event.target.checked ? `${item.id}:${item.checksum}` : null,
                  )
                }
              />
              I have completed the qualified human review of {item.id} v
              {item.version}, including its attached audio and source rights.
            </label>
            <div className="actions">
              {["review", "publish", "withdraw"].map((operation) => (
                <button
                  key={operation}
                  disabled={
                    busy ||
                    (operation === "publish" && item.demo) ||
                    (operation === "review"
                      ? !roles.includes("reviewer") ||
                        !roles.includes("mandarin_reviewer")
                      : !roles.includes("publisher"))
                  }
                  onClick={() => void action(item, operation)}
                >
                  {operation} introduction
                </button>
              ))}
            </div>
          </li>
        ))}
      </ul>
      {!items.length && (
        <p>No dedicated introduction versions are available.</p>
      )}
      <h3>Import a new introduction version</h3>
      <AudioUploadPanel api={api} />
      <label>
        Introduction JSON
        <textarea
          rows={9}
          value={source}
          onChange={(event) => setSource(event.target.value)}
          placeholder={
            '{"id":"intro-version-id","sense_id":"sense-id","version":1,"example":"...","demo":false,"provenance":{"source":"...","license":"..."}}'
          }
        />
      </label>
      <button
        disabled={busy || !source.trim() || !roles.includes("editor")}
        onClick={() =>
          void run(async () => {
            await api.call(
              "/v1/admin/introductions",
              "POST",
              JSON.parse(source),
            );
            setSource("");
            await load();
            setMessage("Introduction draft imported; review remains required.");
          })
        }
      >
        Import introduction draft
      </button>
    </section>
  );
}
