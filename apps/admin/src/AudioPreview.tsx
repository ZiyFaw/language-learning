import { useEffect, useState } from "react";
import { AdminAPI } from "./api";

export function AudioPreview({
  api,
  audioKey,
}: {
  api: AdminAPI;
  audioKey?: string | null;
}) {
  const [url, setURL] = useState<string | null>(null);
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    setURL(null);
    setMessage("");
    setBusy(false);
  }, [audioKey, api]);
  if (!audioKey) return <p>No recorded audio is attached to this version.</p>;
  return (
    <section aria-label="Editorial audio inspection">
      <h3>Version audio</h3>
      <p>
        Listen to the complete recording before confirming audio quality. A
        preview does not grant review approval.
      </p>
      <button
        disabled={busy}
        onClick={async () => {
          setBusy(true);
          setMessage("");
          setURL(null);
          try {
            setURL(await api.editorialAudioURL(audioKey));
          } catch (error) {
            setMessage(
              error instanceof Error ? error.message : "Audio preview failed.",
            );
          } finally {
            setBusy(false);
          }
        }}
      >
        {busy ? "Loading audio…" : "Load audio preview"}
      </button>
      {url && (
        <audio
          controls
          preload="metadata"
          src={url}
          onError={() =>
            setMessage(
              "Playback failed or the link expired. Load the preview again.",
            )
          }
        />
      )}
      <div role="status" aria-live="polite">
        {message}
      </div>
    </section>
  );
}
