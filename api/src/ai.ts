import type { Config } from "./config.js";

export interface AiClient {
  analyze(body: Record<string, unknown>): Promise<Record<string, any>>;
  ocr(image: Buffer, type: string): Promise<{ text: string; languages?: string[]; error?: string }>;
  health(): Promise<boolean>;
}

export class AiError extends Error { constructor(public status: number, message: string) { super(message); } }

/** Calls the internal Python AI service with the shared service key. */
export function httpAi(cfg: Config, fetchImpl: typeof fetch = fetch): AiClient {
  const headers = { "content-type": "application/json", "x-service-key": cfg.aiKey };
  return {
    async analyze(body) {
      let res: Response;
      try { res = await fetchImpl(`${cfg.aiUrl}/analyze`, { method: "POST", headers, body: JSON.stringify(body), signal: AbortSignal.timeout(20000) }); }
      catch { throw new AiError(502, "The analysis service is not reachable"); }
      if (res.status === 422) throw new AiError(422, "Add a message, UPI ID, website, app, advisor or phone number");
      if (!res.ok) throw new AiError(502, "The analysis service failed");
      return (await res.json()) as Record<string, any>;
    },
    async ocr(image, type) {
      const form = new FormData();
      form.append("file", new Blob([new Uint8Array(image)], { type }), "screenshot");
      let res: Response;
      try { res = await fetchImpl(`${cfg.aiUrl}/ocr`, { method: "POST", headers: { "x-service-key": cfg.aiKey }, body: form, signal: AbortSignal.timeout(30000) }); }
      catch { throw new AiError(502, "The screenshot reader is not reachable"); }
      if (res.status === 422) throw new AiError(422, "Send a PNG, JPEG or WebP image under 5 MB");
      if (!res.ok) throw new AiError(502, "The screenshot reader failed");
      return (await res.json()) as { text: string; languages?: string[]; error?: string };
    },
    async health() {
      try { return (await fetchImpl(`${cfg.aiUrl}/health`, { signal: AbortSignal.timeout(3000) })).ok; } catch { return false; }
    },
  };
}
