import { useEffect, useState } from "react";
import { AdminAPI } from "./api";

type Lexeme = {
  id: string;
  form: string;
  language: string;
  pronunciations: string[];
  senses: { id: string; meaning: string; usage_patterns: string[] }[];
  frequency: {
    dataset: string;
    version: string;
    rank: number;
    source: string;
    license: string;
  }[];
  classifications: {
    framework: string;
    edition: string;
    level: string | null;
    source: string;
  }[];
  provenance: Record<string, string>;
};

export function CatalogPanel({ api }: { api: AdminAPI }) {
  const [entries, setEntries] = useState<Lexeme[]>([]);
  const [source, setSource] = useState("");
  const [query, setQuery] = useState("");
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");

  async function run(action: () => Promise<void>) {
    setBusy(true);
    setMessage("");
    try {
      await action();
    } catch (error) {
      setMessage(
        error instanceof Error ? error.message : "Catalog operation failed.",
      );
    } finally {
      setBusy(false);
    }
  }
  async function load() {
    setEntries(
      await api.call<Lexeme[]>(`/v1/catalog?q=${encodeURIComponent(query)}`),
    );
  }
  useEffect(() => {
    void run(load);
  }, [api]);

  return (
    <section>
      <h2>Vocabulary and source metadata</h2>
      <p>
        Stable lexical and sense IDs survive spelling and rank changes.
        Frequency versions and HSK editions remain separate. Production imports
        require reviewed source rights and full source manifests.
      </p>
      <div role="status" aria-live="polite">
        {busy ? "Working…" : message}
      </div>
      <form
        onSubmit={(event) => {
          event.preventDefault();
          void run(load);
        }}
      >
        <label>
          Search characters, pinyin or translation
          <input
            value={query}
            onChange={(event) => setQuery(event.target.value)}
          />
        </label>
        <button disabled={busy}>Search catalog</button>
      </form>
      <ul>
        {entries.map((entry) => (
          <li key={entry.id}>
            <h3>
              {entry.form}{" "}
              <small>
                {entry.id} · {entry.language}
              </small>
            </h3>
            <p>{entry.pronunciations.join(" · ")}</p>
            <ul>
              {entry.senses.map((sense) => (
                <li key={sense.id}>
                  {sense.meaning} · {sense.id}
                </li>
              ))}
            </ul>
            <details>
              <summary>Frequency, classification and provenance</summary>
              <pre>
                {JSON.stringify(
                  {
                    frequency: entry.frequency,
                    classifications: entry.classifications,
                    provenance: entry.provenance,
                  },
                  null,
                  2,
                )}
              </pre>
            </details>
          </li>
        ))}
      </ul>
      {!entries.length && <p>No matching lexical entries.</p>}
      <h3>Import versioned catalog metadata</h3>
      <p>
        Submit entries with <code>frequency_datasets</code> and{" "}
        <code>frameworks</code> source manifests. Preserve attribution, corpus
        period, normalization and tokenizer versions. The server determines
        production rights requirements; this form cannot waive them.
      </p>
      <label>
        Catalog import JSON
        <textarea
          rows={12}
          value={source}
          onChange={(event) => setSource(event.target.value)}
          placeholder={'{"entries":[],"frequency_datasets":[],"frameworks":[]}'}
        />
      </label>
      <button
        disabled={busy || !source.trim()}
        onClick={() =>
          void run(async () => {
            const payload = JSON.parse(source);
            await api.call("/v1/admin/catalog/import", "POST", payload);
            setSource("");
            await load();
            setMessage(
              "Catalog metadata imported. No learning mastery was awarded.",
            );
          })
        }
      >
        Import catalog metadata
      </button>
    </section>
  );
}
