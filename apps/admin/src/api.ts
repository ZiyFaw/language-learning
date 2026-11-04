export type Asset = {
  id: string;
  version: number;
  revision?: number;
  family_id: string;
  skill: string;
  sense_id: string;
  text: string;
  status: string;
  demo: boolean;
  checksum: string;
  audio_key?: string | null;
  provenance: Record<string, string>;
  questions: {
    id: string;
    prompt: string;
    options: string[];
    answer: number;
    evidence: { start: number; end: number; text: string };
    tests_target: boolean;
  }[];
};
export type Report = {
  id: string;
  kind?: string;
  status?: string;
  state?: string;
  reason?: string;
  assessment_id?: string;
  revision?: number;
};
export class APIError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
  }
}
export class AdminAPI {
  private pending = new Map<string, string>();
  constructor(
    private token: string,
    private base = "",
  ) {}
  async call<T>(
    path: string,
    method = "GET",
    body?: unknown,
    operationId?: string,
  ): Promise<T> {
    const payload = body === undefined ? undefined : JSON.stringify(body);
    const signature = JSON.stringify([path, method, payload]);
    const key =
      method === "GET"
        ? undefined
        : (operationId ?? this.pending.get(signature) ?? crypto.randomUUID());
    if (key) this.pending.set(signature, key);
    const response = await fetch(this.base + path, {
      method,
      headers: {
        Authorization: `Bearer ${this.token}`,
        ...(body === undefined ? {} : { "Content-Type": "application/json" }),
        ...(method === "GET" ? {} : { "Idempotency-Key": key! }),
      },
      body: payload,
      signal: AbortSignal.timeout(30_000),
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      if (response.status < 500) this.pending.delete(signature);
      throw new APIError(
        response.status,
        String(
          data.message ??
            data.detail?.message ??
            data.detail ??
            `Request failed (${response.status})`,
        ),
      );
    }
    this.pending.delete(signature);
    return data as T;
  }
  async assets(): Promise<Asset[]> {
    const data = await this.call<Asset[] | { assets: Asset[] }>(
      "/v1/admin/assets",
    );
    return Array.isArray(data) ? data : data.assets;
  }
  async reports(): Promise<Report[]> {
    const data = await this.call<Report[] | { reports: Report[] }>(
      "/v1/admin/reports",
    );
    return Array.isArray(data) ? data : data.reports;
  }
}
export function validateReview(
  asset: Asset,
  fields: Record<string, boolean>,
  reviewer: string,
): string[] {
  const errors = [];
  if (!reviewer.trim()) errors.push("Reviewer identity is required.");
  for (const field of [
    "naturalness",
    "intended_sense",
    "level",
    "question_evidence",
  ])
    if (!fields[field])
      errors.push(`Complete ${field.replaceAll("_", " ")} review.`);
  if (asset.skill === "listening" && !fields.audio_checked)
    errors.push("Complete audio quality review.");
  return errors;
}
