import { describe, it, expect, vi, afterEach } from "vitest";
import { AdminAPI, Asset, validateReview } from "./api";
afterEach(() => vi.unstubAllGlobals());
describe("admin API", () => {
  it("passes credentials, stable retry key, and server failures", async () => {
    const fetcher = vi.fn().mockResolvedValue({
      ok: false,
      status: 409,
      json: async () => ({ message: "revision conflict" }),
    });
    vi.stubGlobal("fetch", fetcher);
    const api = new AdminAPI("test-session");
    await expect(
      api.call(
        "/v1/admin/assets/a/review",
        "POST",
        { expected_revision: 1 },
        "operation",
      ),
    ).rejects.toThrow("revision conflict");
    expect(fetcher.mock.calls[0][1].headers["Idempotency-Key"]).toBe(
      "operation",
    );
    expect(fetcher.mock.calls[0][1].headers.Authorization).toBe(
      "Bearer test-session",
    );
  });
  it("requires all human checklist fields and listening audio", () => {
    const a = { skill: "listening" } as Asset;
    expect(validateReview(a, {}, "")).toHaveLength(6);
    expect(
      validateReview(
        a,
        {
          naturalness: true,
          intended_sense: true,
          level: true,
          question_evidence: true,
          audio_checked: true,
        },
        "reviewer",
      ),
    ).toEqual([]);
  });
  it("reuses an operation key after an uncertain network failure", async () => {
    const fetcher = vi
      .fn()
      .mockRejectedValueOnce(new TypeError("network lost"))
      .mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: async () => ({ id: "job" }),
      });
    vi.stubGlobal("fetch", fetcher);
    const api = new AdminAPI("test-session");
    await expect(
      api.call("/v1/admin/generation-jobs", "POST", { brief: { id: "b" } }),
    ).rejects.toThrow("network lost");
    await api.call("/v1/admin/generation-jobs", "POST", { brief: { id: "b" } });
    expect(fetcher.mock.calls[0][1].headers["Idempotency-Key"]).toBe(
      fetcher.mock.calls[1][1].headers["Idempotency-Key"],
    );
  });
  it("retains the operation key when a committed response cannot be decoded", async () => {
    const fetcher = vi
      .fn()
      .mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: async () => {
          throw new SyntaxError("truncated JSON");
        },
      })
      .mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: async () => ({ id: "same-job" }),
      });
    vi.stubGlobal("fetch", fetcher);
    const api = new AdminAPI("test-session");
    await expect(
      api.call("/v1/admin/generation-jobs", "POST", { brief: { id: "b" } }),
    ).rejects.toThrow("response could not be read");
    await expect(
      api.call("/v1/admin/generation-jobs", "POST", { brief: { id: "b" } }),
    ).resolves.toEqual({ id: "same-job" });
    expect(fetcher.mock.calls[0][1].headers["Idempotency-Key"]).toBe(
      fetcher.mock.calls[1][1].headers["Idempotency-Key"],
    );
  });
  it("authorizes editorial audio without sending credentials to object storage", async () => {
    const fetcher = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        url: "https://private-storage.example/audio?signature=short-lived",
      }),
    });
    vi.stubGlobal("fetch", fetcher);
    const api = new AdminAPI("operator-secret");
    expect(await api.editorialAudioURL("content/draft/audio.mp3")).toBe(
      "https://private-storage.example/audio?signature=short-lived",
    );
    expect(fetcher).toHaveBeenCalledOnce();
    expect(fetcher.mock.calls[0][0]).toBe(
      "/v1/admin/media/content/draft/audio.mp3",
    );
    expect(fetcher.mock.calls[0][1].headers.Authorization).toBe(
      "Bearer operator-secret",
    );
    await expect(
      api.editorialAudioURL("learners/private/recording.mp3"),
    ).rejects.toThrow("content collection");
    expect(fetcher).toHaveBeenCalledOnce();
  });
  it("rejects nonsecure or executable editorial playback URLs", async () => {
    const fetcher = vi.fn();
    vi.stubGlobal("fetch", fetcher);
    const api = new AdminAPI("operator-secret");
    for (const url of [
      "javascript:alert(1)",
      "http://untrusted.example/audio",
      "https://user:secret@storage.example/audio",
    ]) {
      fetcher.mockResolvedValue({ ok: true, json: async () => ({ url }) });
      await expect(
        api.editorialAudioURL("content/draft/audio.mp3"),
      ).rejects.toThrow("unsupported playback URL");
    }
  });
  it("uploads bounded raw audio with a checksum and stable uncertain retry", async () => {
    const file = new File(["bounded audio fixture"], "example.wav", {
      type: "audio/wav",
    });
    const checksum = Array.from(
      new Uint8Array(
        await crypto.subtle.digest("SHA-256", await file.arrayBuffer()),
      ),
      (byte) => byte.toString(16).padStart(2, "0"),
    ).join("");
    const fetcher = vi
      .fn()
      .mockRejectedValueOnce(new TypeError("connection interrupted"))
      .mockResolvedValueOnce({
        ok: true,
        json: async () => {
          throw new SyntaxError("truncated JSON");
        },
      })
      .mockResolvedValueOnce({
        ok: true,
        json: async () => ({
          audio_key: "content/incorrect.wav",
          checksum: "incorrect",
        }),
      })
      .mockResolvedValueOnce({
        ok: true,
        json: async () => ({
          audio_key: `content/${checksum}.wav`,
          checksum,
          duration_seconds: 1,
        }),
      });
    vi.stubGlobal("fetch", fetcher);
    const api = new AdminAPI("operator-secret");
    await expect(api.uploadEditorialAudio(file)).rejects.toThrow(
      "connection interrupted",
    );
    await expect(api.uploadEditorialAudio(file)).rejects.toThrow(
      "response could not be read",
    );
    await expect(api.uploadEditorialAudio(file)).rejects.toThrow(
      "receipt did not match",
    );
    expect((await api.uploadEditorialAudio(file)).checksum).toBe(checksum);
    expect(
      new Set(
        fetcher.mock.calls.map((call) => call[1].headers["Idempotency-Key"]),
      ).size,
    ).toBe(1);
    expect(fetcher.mock.calls[1][1].body).toBe(file);
    expect(fetcher.mock.calls[1][1].headers["Content-Type"]).toBe("audio/wav");
    await expect(
      api.uploadEditorialAudio(new File([], "empty.wav")),
    ).rejects.toThrow("8 MB");
    await expect(
      api.uploadEditorialAudio(new File(["video"], "unsupported.mov")),
    ).rejects.toThrow("WAV, MP3 or M4A");
    expect(fetcher).toHaveBeenCalledTimes(4);
  });
});
