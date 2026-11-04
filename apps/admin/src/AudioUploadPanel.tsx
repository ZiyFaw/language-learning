import { useState } from "react";
import { AdminAPI, AudioUpload } from "./api";

export function AudioUploadPanel({ api }: { api: AdminAPI }) {
  const [file, setFile] = useState<File | null>(null);
  const [receipt, setReceipt] = useState<AudioUpload | null>(null);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  return (
    <section aria-label="Upload editorial recording">
      <h3>Attach a recording to a new draft</h3>
      <p>
        Upload a licensed WAV, MP3 or M4A recording of at most two minutes and 8
        MB. Include the returned audio key in a new asset or introduction
        version, preserve its source attribution, and complete human audio
        review before publication.
      </p>
      <label>
        Editorial recording
        <input
          type="file"
          accept=".wav,.mp3,.m4a"
          disabled={busy}
          onChange={(event) => {
            setFile(event.target.files?.[0] ?? null);
            setReceipt(null);
            setMessage("");
          }}
        />
      </label>
      <button
        disabled={busy || !file}
        onClick={async () => {
          if (!file) return;
          setBusy(true);
          setMessage("");
          try {
            setReceipt(await api.uploadEditorialAudio(file));
            setMessage(
              "Recording uploaded. Attach its key to an immutable draft for review.",
            );
          } catch (error) {
            setMessage(
              error instanceof Error ? error.message : "Audio upload failed.",
            );
          } finally {
            setBusy(false);
          }
        }}
      >
        {busy ? "Uploading…" : "Upload recording"}
      </button>
      <div role="status" aria-live="polite">
        {message}
      </div>
      {receipt && <pre>{JSON.stringify(receipt, null, 2)}</pre>}
    </section>
  );
}
