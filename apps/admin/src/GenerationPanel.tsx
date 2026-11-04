import { useEffect, useState } from "react";
import { AdminAPI } from "./api";
type GenerationJob = {
  id: string;
  state: string;
  revision: number;
  attempts: number;
  result_asset_id?: string;
  error_code?: string;
  brief: Record<string, unknown>;
};
export function GenerationPanel({ api }: { api: AdminAPI }) {
  const [jobs, setJobs] = useState<GenerationJob[]>([]),
    [text, setText] = useState(""),
    [reason, setReason] = useState("");
  const [message, setMessage] = useState(""),
    [busy, setBusy] = useState(false);
  async function load() {
    const data = await api.call<GenerationJob[] | { jobs: GenerationJob[] }>(
      "/v1/admin/generation-jobs",
    );
    setJobs(Array.isArray(data) ? data : data.jobs);
  }
  async function run(action: () => Promise<void>) {
    setBusy(true);
    setMessage("");
    try {
      await action();
    } catch (error) {
      setMessage(
        error instanceof Error ? error.message : "Generation request failed.",
      );
    } finally {
      setBusy(false);
    }
  }
  useEffect(() => {
    void run(load);
  }, [api]);
  return (
    <section>
      <div className="toolbar">
        <h2>Generation jobs</h2>
        <button disabled={busy} onClick={() => void run(load)}>
          Refresh jobs
        </button>
      </div>
      <p>
        Submit a versioned curriculum brief, then have an authorized publisher
        approve the job. Workers generate drafts for validation and human
        review; they cannot publish.
      </p>
      <div role="status" aria-live="polite">
        {busy ? "Working…" : message}
      </div>
      <label>
        GenerationBrief JSON
        <textarea
          rows={9}
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder={
            '{"id":"brief-1","version":1,"sense_id":"sense-id","usage_pattern_id":"pattern-id","skill":"reading","scenario":"...","allowed_lexeme_ids":[],"prerequisite_ids":[],"max_characters":200,"source_license":"original-authorized"}'
          }
        />
      </label>
      <button
        disabled={busy || !text.trim()}
        onClick={() =>
          void run(async () => {
            const brief = JSON.parse(text);
            brief.approved_job_id =
              brief.approved_job_id || crypto.randomUUID();
            await api.call("/v1/admin/generation-jobs", "POST", { brief });
            setText("");
            await load();
            setMessage("Job submitted. Approval is still required.");
          })
        }
      >
        Submit generation brief
      </button>
      <label>
        Approval reason
        <input value={reason} onChange={(e) => setReason(e.target.value)} />
      </label>
      <ul>
        {jobs.map((job) => (
          <li key={job.id}>
            <h3>{job.id}</h3>
            <p>
              {job.state} · attempts {job.attempts} · revision {job.revision}
            </p>
            {job.error_code && <p>Issue: {job.error_code}</p>}
            {job.result_asset_id && <p>Draft asset: {job.result_asset_id}</p>}
            <details>
              <summary>Versioned brief</summary>
              <pre>{JSON.stringify(job.brief, null, 2)}</pre>
            </details>
            <button
              disabled={
                busy ||
                !reason.trim() ||
                !["draft", "awaiting_approval", "pending_approval"].includes(
                  job.state,
                )
              }
              onClick={() =>
                void run(async () => {
                  await api.call(
                    `/v1/admin/generation-jobs/${encodeURIComponent(job.id)}/approve`,
                    "POST",
                    { expected_revision: job.revision, reason },
                  );
                  await load();
                  setMessage("Approved job queued.");
                })
              }
            >
              Approve generation
            </button>
          </li>
        ))}
      </ul>
      {!jobs.length && <p>No generation jobs.</p>}
    </section>
  );
}
