import request from "supertest";
import { beforeEach, describe, expect, it } from "vitest";
import type { AiClient } from "../src/ai.js";
import { AiError } from "../src/ai.js";
import { createApp, redact } from "../src/app.js";
import { config } from "../src/config.js";
import { MemoryStore } from "../src/store.js";

const result = { score: 75, category: "very_high", evidence: [{ code: "GUARANTEED_RETURNS" }, { code: "OFFICIAL_RBI_ALERT" }] };
let store: MemoryStore, seen: Record<string, unknown>[], aiDown: boolean, app: ReturnType<typeof createApp>;
let ocrSeen: { size: number; type: string }[] = [];
const ai: AiClient = {
  analyze: async (b) => { if (aiDown) throw new AiError(502, "down"); seen.push(b); return result; },
  ocr: async (img, type) => { if (aiDown) throw new AiError(502, "down"); ocrSeen.push({ size: img.length, type }); return { text: "Guaranteed 5% daily returns", languages: ["eng"] }; },
  health: async () => !aiDown,
};
const cfg = { ...config, adminEmails: ["admin@example.com"], historyDays: 30, staticDir: "" };

async function signUp(email = "user@example.com") {
  const r = await request(app).post("/api/auth/register").send({ email, password: "correct horse", name: "Test" });
  return r.body.token as string;
}

beforeEach(() => { store = new MemoryStore(); seen = []; ocrSeen = []; aiDown = false; app = createApp(cfg, store, ai); });

describe("auth", () => {
  it("registers, logs in and rejects duplicates and wrong passwords", async () => {
    const token = await signUp();
    expect((await request(app).get("/api/me").set("authorization", `Bearer ${token}`)).body.user.email).toBe("user@example.com");
    expect((await request(app).post("/api/auth/register").send({ email: "USER@example.com", password: "correct horse" })).status).toBe(409);
    expect((await request(app).post("/api/auth/login").send({ email: "user@example.com", password: "nope" })).status).toBe(401);
    expect((await request(app).post("/api/auth/login").send({ email: "user@example.com", password: "correct horse" })).body.token).toBeTruthy();
    expect((await request(app).post("/api/auth/register").send({ email: "x@example.com", password: "short" })).status).toBe(400);
    expect(store.users[0].passwordHash).not.toContain("correct");
  });
});

describe("analyze", () => {
  it("forwards to the AI service and saves only for signed-in users", async () => {
    const anon = await request(app).post("/api/analyze").send({ text: "Guaranteed 5% daily" });
    expect(anon.body.score).toBe(75); expect(anon.body.saved).toBeNull();
    const token = await signUp();
    const mine = await request(app).post("/api/analyze").set("authorization", `Bearer ${token}`).send({ text: "Guaranteed 5% daily", pin: "1234" });
    expect(mine.body.saved).toBeTruthy();
    expect(seen[1]).not.toHaveProperty("pin");                // unknown fields never reach the AI service
    expect(seen[1]).toMatchObject({ run_network_checks: true, language: "en" });
    const list = await request(app).get("/api/history").set("authorization", `Bearer ${token}`);
    expect(list.body.checks).toHaveLength(1); expect(list.body.checks[0].codes).toContain("OFFICIAL_RBI_ALERT");
    expect(list.body.checks[0]).not.toHaveProperty("result");
    const one = await request(app).get(`/api/history/${mine.body.saved}`).set("authorization", `Bearer ${token}`);
    expect(one.body.result.score).toBe(75);
  });

  it("does not save when asked not to, and hides OTP digits in saved text", async () => {
    const token = await signUp();
    await request(app).post("/api/analyze").set("authorization", `Bearer ${token}`).send({ text: "hi", save: false });
    expect(store.checksList).toHaveLength(0);
    await request(app).post("/api/analyze").set("authorization", `Bearer ${token}`).send({ text: "He asked my OTP 482913 and PIN: 4321" });
    expect(store.checksList[0].input.text).toBe("He asked my OTP •••••• and PIN: ••••");
    expect(redact("call 9876543210 today")).toBe("call 9876543210 today");
  });

  it("validates input and reports AI failures", async () => {
    expect((await request(app).post("/api/analyze").send({ text: 5 })).status).toBe(400);
    expect((await request(app).post("/api/analyze").set("content-type", "application/json").send("{bad")).status).toBe(400);
    aiDown = true;
    expect((await request(app).post("/api/analyze").send({ text: "x" })).status).toBe(502);
    expect((await request(app).get("/api/health")).body).toMatchObject({ status: "ok", ai: "unreachable" });
  });
});

describe("history privacy", () => {
  it("lets users see and delete only their own checks", async () => {
    const a = await signUp("a@example.com"), b = await signUp("b@example.com");
    const id = (await request(app).post("/api/analyze").set("authorization", `Bearer ${a}`).send({ text: "x" })).body.saved;
    expect((await request(app).get(`/api/history/${id}`).set("authorization", `Bearer ${b}`)).status).toBe(404);
    expect((await request(app).delete(`/api/history/${id}`).set("authorization", `Bearer ${b}`)).status).toBe(404);
    expect((await request(app).delete(`/api/history/${id}`).set("authorization", `Bearer ${a}`)).status).toBe(204);
    expect((await request(app).get("/api/history")).status).toBe(401);
  });

  it("drops checks once they expire", async () => {
    const token = await signUp();
    await request(app).post("/api/analyze").set("authorization", `Bearer ${token}`).send({ text: "x" });
    store.checksList[0].expiresAt = new Date(Date.now() - 1000);
    expect((await request(app).get("/api/history").set("authorization", `Bearer ${token}`)).body.checks).toHaveLength(0);
  });
});

describe("feedback and admin", () => {
  it("collects feedback and limits the dashboard to admins", async () => {
    const user = await signUp(), admin = await signUp("admin@example.com");
    expect((await request(app).post("/api/feedback").send({ verdict: "scam", note: "Lost money" })).status).toBe(201);
    expect((await request(app).post("/api/feedback").send({ verdict: "maybe" })).status).toBe(400);
    expect((await request(app).get("/api/admin/stats").set("authorization", `Bearer ${user}`)).status).toBe(403);
    await request(app).post("/api/analyze").set("authorization", `Bearer ${user}`).send({ text: "x" });
    const stats = (await request(app).get("/api/admin/stats").set("authorization", `Bearer ${admin}`)).body;
    expect(stats).toMatchObject({ users: 2, checks: 1, byCategory: { very_high: 1 }, reports: { open: 1 } });
    const fb = (await request(app).get("/api/admin/feedback?status=open").set("authorization", `Bearer ${admin}`)).body.feedback;
    const done = await request(app).patch(`/api/admin/feedback/${fb[0].id}`).set("authorization", `Bearer ${admin}`).send({ status: "reviewed" });
    expect(done.body.status).toBe("reviewed");
  });
});

describe("share to InvestGuard", () => {
  it("reads a shared screenshot without storing it, and rejects other files", async () => {
    const png = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a, 1, 2, 3]);
    const r = await request(app).post("/api/ocr").set("content-type", "image/png").send(png);
    expect(r.status).toBe(200);
    expect(r.body.text).toContain("Guaranteed");
    expect(ocrSeen).toEqual([{ size: png.length, type: "image/png" }]);
    expect(store.checksList.length).toBe(0);
    expect((await request(app).post("/api/ocr").set("content-type", "application/pdf").send(Buffer.from("%PDF-1.4"))).status).toBe(415);
    aiDown = true;
    expect((await request(app).post("/api/ocr").set("content-type", "image/png").send(png)).status).toBe(502);
  });

  it("sends a share that arrives before the app's service worker to the checker", async () => {
    const r = await request(app).post("/share");
    expect(r.status).toBe(303);
    expect(r.headers.location).toBe("/?shared=1#check");
  });
});
