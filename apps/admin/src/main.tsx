import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { AdminAPI, Asset, Report, validateReview } from "./api";
import "./style.css";
import { GenerationPanel } from "./GenerationPanel";
import { CatalogPanel } from "./CatalogPanel";
import { IntroductionsPanel } from "./IntroductionsPanel";
import { AudioPreview } from "./AudioPreview";
import { AudioUploadPanel } from "./AudioUploadPanel";
function App() {
  const [token, setToken] = useState(""),
    [api, setAPI] = useState<AdminAPI | null>(null);
  if (!api)
    return (
      <main className="signin">
        <h1>Editorial console</h1>
        <p>
          Review content, manage publication, and investigate assessment
          disputes.
        </p>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            setAPI(new AdminAPI(token));
            setToken("");
          }}
        >
          <label>
            OIDC ID token
            <input
              autoComplete="off"
              type="password"
              value={token}
              onChange={(e) => setToken(e.target.value)}
              required
            />
          </label>
          <button>Connect</button>
        </form>
        <p>
          Tokens stay in memory and are cleared on sign out. Roles are enforced
          by the API.
        </p>
      </main>
    );
  return <EditorialConsole api={api} onSignOut={() => setAPI(null)} />;
}
function EditorialConsole({
  api,
  onSignOut,
}: {
  api: AdminAPI;
  onSignOut: () => void;
}) {
  const [assets, setAssets] = useState<Asset[]>([]),
    [reports, setReports] = useState<Report[]>([]),
    [selected, setSelected] = useState<Asset | null>(null);
  const [message, setMessage] = useState(""),
    [busy, setBusy] = useState(false),
    [reason, setReason] = useState(""),
    [reviewer, setReviewer] = useState("");
  const [reviewId, setReviewId] = useState(() => crypto.randomUUID());
  const [checks, setChecks] = useState<Record<string, boolean>>({}),
    [importText, setImportText] = useState(""),
    [tab, setTab] = useState("assets");
  const [correction, setCorrection] = useState(""),
    [filter, setFilter] = useState("all");
  const [invalidate, setInvalidate] = useState(false);
  const [roles, setRoles] = useState<string[]>([]);
  async function reload() {
    if (!api || ["generation", "catalog", "introductions"].includes(tab))
      return;
    if (tab === "reports") {
      setReports(await api.reports());
      return;
    }
    const a = await api.assets();
    setAssets(a);
    if (selected) setSelected(a.find((x) => x.id === selected.id) ?? null);
  }
  async function run(action: () => Promise<void>) {
    setBusy(true);
    setMessage("");
    try {
      await action();
    } catch (e) {
      setMessage(e instanceof Error ? e.message : "Request failed.");
    } finally {
      setBusy(false);
    }
  }
  useEffect(() => {
    if (api)
      void run(async () => {
        const session = await api.session();
        setReviewer(session.actor_id);
        setRoles(session.roles);
        await reload();
      });
  }, [api, tab]);
  function canAct(action: string): boolean {
    const permission: Record<string, string> = {
      validate: "editor",
      review: "reviewer",
      publish: "publisher",
      withdraw: "publisher",
      quarantine: "support",
    };
    return (
      roles.includes(permission[action]) &&
      (action !== "review" || roles.includes("mandarin_reviewer"))
    );
  }
  async function act(action: string) {
    if (!api || !selected) return;
    const a = selected;
    if (action === "review") {
      const errors = validateReview(a, checks, reviewer);
      if (errors.length) {
        setMessage(errors.join(" "));
        return;
      }
    }
    if (!reason.trim()) {
      setMessage("Enter findings or a reason for the audit trail.");
      return;
    }
    const review = {
      id: reviewId,
      asset_id: a.id,
      version: a.version,
      checksum: a.checksum,
      reviewer_id: reviewer,
      reviewer_kind: "qualified_human",
      decision: "approve",
      naturalness: !!checks.naturalness,
      intended_sense: !!checks.intended_sense,
      level: !!checks.level,
      question_evidence: !!checks.question_evidence,
      audio_checked: !!checks.audio_checked,
      findings: reason,
    };
    await run(async () => {
      const result = await api.call<{ validation_errors?: string[] }>(
        `/v1/admin/assets/${encodeURIComponent(a.id)}/${action}`,
        "POST",
        {
          expected_revision: a.revision ?? a.version,
          reason,
          ...(action === "review" ? { review } : {}),
        },
      );
      await reload();
      setMessage(
        result.validation_errors?.length
          ? `Validation needs changes: ${result.validation_errors.join(", ")}`
          : `Action ${action} saved.`,
      );
    });
  }

  return (
    <>
      <header>
        <strong>Language learning · Editorial console</strong>
        <button onClick={onSignOut}>Sign out</button>
      </header>
      <main>
        <div className="toolbar">
          <h1>Content operations</h1>
          <button disabled={busy} onClick={() => void run(reload)}>
            Refresh
          </button>
        </div>
        <p>
          Production publication requires qualified human Mandarin review of the
          exact asset version. Development demos remain isolated.
        </p>
        <p>
          Granted operator roles:{" "}
          {roles.length ? roles.join(", ") : "Verifying session…"}
        </p>
        <div role="status" aria-live="polite" className="status">
          {busy ? "Working…" : message}
        </div>
        <nav aria-label="Operations">
          <button
            aria-pressed={tab === "catalog"}
            onClick={() => setTab("catalog")}
          >
            Vocabulary metadata
          </button>
          <button
            aria-pressed={tab === "introductions"}
            onClick={() => setTab("introductions")}
          >
            Introductions
          </button>
          <button
            aria-pressed={tab === "assets"}
            onClick={() => setTab("assets")}
          >
            Content library ({assets.length})
          </button>
          <button
            aria-pressed={tab === "generation"}
            onClick={() => setTab("generation")}
          >
            Generation jobs
          </button>
          <button
            aria-pressed={tab === "reports"}
            onClick={() => setTab("reports")}
          >
            Assessment disputes ({reports.length})
          </button>
        </nav>
        {tab === "catalog" ? (
          <CatalogPanel api={api} />
        ) : tab === "introductions" ? (
          <IntroductionsPanel api={api} reviewerID={reviewer} roles={roles} />
        ) : tab === "generation" ? (
          <GenerationPanel api={api} />
        ) : tab === "assets" ? (
          <>
            <div className="toolbar">
              <h2>Versioned assets</h2>
              <label>
                Status
                <select
                  value={filter}
                  onChange={(e) => setFilter(e.target.value)}
                >
                  {[
                    "all",
                    "draft",
                    "validated",
                    "reviewed",
                    "published",
                    "withdrawn",
                  ].map((s) => (
                    <option key={s}>{s}</option>
                  ))}
                </select>
              </label>
            </div>
            <div className="columns">
              <section aria-label="Asset list">
                <ul className="assets">
                  {assets
                    .filter((a) => filter === "all" || a.status === filter)
                    .map((a) => (
                      <li key={a.id}>
                        <button
                          className={selected?.id === a.id ? "selected" : ""}
                          onClick={() => {
                            setSelected(a);
                            setReviewId(crypto.randomUUID());
                            setChecks({});
                            setReason("");
                          }}
                        >
                          <strong>{a.id}</strong>
                          <span>
                            {a.skill} · v{a.version} · {a.status}
                          </span>
                          {a.demo && <em>Unreviewed development demo</em>}
                        </button>
                      </li>
                    ))}
                </ul>
                {!assets.length && (
                  <p>
                    No assets loaded. Import a versioned candidate to begin.
                  </p>
                )}
              </section>
              <section className="detail" aria-label="Asset detail">
                {selected ? (
                  <>
                    <h2>{selected.id}</h2>
                    <p>
                      {selected.skill} · {selected.sense_id} · family{" "}
                      {selected.family_id}
                    </p>
                    <p className="passage" lang="zh-Hans">
                      {selected.text}
                    </p>
                    <AudioPreview
                      key={selected.id}
                      api={api}
                      audioKey={selected.audio_key}
                    />
                    <details>
                      <summary>Question evidence and answer keys</summary>
                      {selected.questions.map((q) => (
                        <div key={q.id}>
                          <h3>{q.prompt}</h3>
                          <p>
                            Base question language: {q.base_language ?? "en"}
                          </p>
                          <ol>
                            {q.options.map((o, i) => (
                              <li key={i}>
                                {o}
                                {q.answer === i ? " — answer" : ""}
                              </li>
                            ))}
                          </ol>
                          <p>
                            Evidence: {q.evidence.text} ({q.evidence.start}–
                            {q.evidence.end}, UTF-16)
                          </p>
                          {Object.entries(q.localized_versions ?? {}).map(
                            ([language, localized]) => (
                              <div key={language} lang={language}>
                                <h4>
                                  {language}: {localized.prompt}
                                </h4>
                                <ol>
                                  {localized.options.map((option, index) => (
                                    <li key={index}>
                                      {option}
                                      {q.answer === index ? " — answer" : ""}
                                    </li>
                                  ))}
                                </ol>
                              </div>
                            ),
                          )}
                        </div>
                      ))}
                    </details>
                    <details>
                      <summary>
                        Complete immutable instructional payload
                      </summary>
                      <pre>{JSON.stringify(selected, null, 2)}</pre>
                    </details>
                    <details>
                      <summary>Provenance and checksum</summary>
                      <pre>
                        {JSON.stringify(
                          {
                            checksum: selected.checksum,
                            provenance: selected.provenance,
                            audio_key: selected.audio_key,
                          },
                          null,
                          2,
                        )}
                      </pre>
                    </details>
                    <fieldset>
                      <legend>Human editorial review</legend>
                      <label>
                        Reviewer account ID
                        <input value={reviewer} readOnly />
                      </label>
                      {[
                        "naturalness",
                        "intended_sense",
                        "level",
                        "question_evidence",
                        "audio_checked",
                      ].map((key) => (
                        <label className="check" key={key}>
                          <input
                            type="checkbox"
                            checked={!!checks[key]}
                            onChange={(e) =>
                              setChecks({ ...checks, [key]: e.target.checked })
                            }
                          />
                          {key.replaceAll("_", " ")}
                        </label>
                      ))}
                      <label>
                        Findings / reason
                        <textarea
                          value={reason}
                          onChange={(e) => setReason(e.target.value)}
                        />
                      </label>
                    </fieldset>
                    <div className="actions">
                      {[
                        "validate",
                        "review",
                        "publish",
                        "withdraw",
                        "quarantine",
                      ].map((action) => (
                        <button
                          disabled={
                            busy ||
                            !canAct(action) ||
                            (action === "publish" && selected.demo)
                          }
                          title={
                            !canAct(action)
                              ? "This action requires additional operator permissions."
                              : undefined
                          }
                          key={action}
                          onClick={() => void act(action)}
                        >
                          {action}
                        </button>
                      ))}
                    </div>
                  </>
                ) : (
                  <p>Select an asset to inspect its content and evidence.</p>
                )}
              </section>
            </div>
            <section>
              <h2>Import candidate</h2>
              <AudioUploadPanel api={api} />
              <p>
                Paste a complete Asset JSON object. Importing does not approve
                it.
              </p>
              <label>
                Asset JSON
                <textarea
                  rows={8}
                  value={importText}
                  onChange={(e) => setImportText(e.target.value)}
                />
              </label>
              <button
                disabled={
                  busy || !importText.trim() || !roles.includes("editor")
                }
                onClick={() =>
                  void run(async () => {
                    await api.call("/v1/admin/assets/import", "POST", {
                      asset: JSON.parse(importText),
                    });
                    setImportText("");
                    await reload();
                    setMessage("Draft imported.");
                  })
                }
              >
                Import draft
              </button>
            </section>
          </>
        ) : (
          <section>
            <h2>Assessment disputes</h2>
            <p>
              Inspect retained evidence only for an authorized support purpose.
              Corrections preserve the original assessment and replay canonical
              progress.
            </p>
            <label className="check">
              <input
                type="checkbox"
                checked={invalidate}
                onChange={(event) => setInvalidate(event.target.checked)}
              />
              Invalidate the assessment instead of assigning a corrected grade.
              Preserve its evidence and replay affected progress.
            </label>
            <label>
              Corrected WritingEvidence JSON (optional)
              <textarea
                value={correction}
                disabled={invalidate}
                onChange={(e) => setCorrection(e.target.value)}
              />
            </label>
            <label>
              Resolution reason
              <textarea
                value={reason}
                onChange={(e) => setReason(e.target.value)}
              />
            </label>
            <ul>
              {reports.map((r) => (
                <li key={r.id}>
                  <h3>{r.id}</h3>
                  <p>
                    {r.kind} · {r.state ?? r.status} · {r.reason}
                  </p>
                  <button
                    disabled={busy}
                    onClick={() =>
                      void run(async () => {
                        const details = await api.call(
                          `/v1/admin/reports/${encodeURIComponent(r.id)}`,
                        );
                        setMessage(JSON.stringify(details));
                      })
                    }
                  >
                    Inspect retained evidence
                  </button>
                  <button
                    disabled={
                      busy ||
                      !reason.trim() ||
                      !roles.includes("support") ||
                      ((invalidate || !!correction.trim()) &&
                        !roles.includes("assessment_reviewer"))
                    }
                    onClick={() =>
                      void run(async () => {
                        await api.call(
                          `/v1/admin/reports/${encodeURIComponent(r.id)}/resolve`,
                          "POST",
                          {
                            expected_revision: r.revision ?? 0,
                            reason,
                            invalidate,
                            ...(correction.trim() && !invalidate
                              ? { corrected_evidence: JSON.parse(correction) }
                              : {}),
                          },
                        );
                        await reload();
                        setMessage("Resolution recorded.");
                      })
                    }
                  >
                    Resolve dispute
                  </button>
                </li>
              ))}
            </ul>
            {!reports.length && <p>No open disputes.</p>}
          </section>
        )}
      </main>
    </>
  );
}
createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
