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
});
