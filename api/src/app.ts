import bcrypt from "bcryptjs";
import cors from "cors";
import express, { type NextFunction, type Request, type Response } from "express";
import rateLimit from "express-rate-limit";
import helmet from "helmet";
import jwt from "jsonwebtoken";
import { z } from "zod";
import { AiError, type AiClient } from "./ai.js";
import type { Config } from "./config.js";
import type { Store, User } from "./store.js";

type Authed = Request & { user?: User };

const Analyze = z.object({
  text: z.string().max(5000).default(""),
  upi_id: z.string().max(100).nullish(), url: z.string().max(2048).nullish(),
  app_name: z.string().max(120).nullish(), app_publisher: z.string().max(120).nullish(), advisor_name: z.string().max(120).nullish(),
  language: z.enum(["en", "hi", "te"]).default("en"),
  phone_number: z.string().max(32).nullish(), cnap_name: z.string().max(80).nullish(), saved_number: z.string().max(32).nullish(),
  claimed_identity: z.enum(["bank", "regulator", "police", "broker", "company", "known", "unknown"]).nullish(),
  call_text: z.string().max(3000).default(""),
  source: z.enum(["qr", "image", "share"]).nullish(),
  user_checks: z.array(z.object({ portal: z.enum(["sebi_check", "ncrp"]), result: z.enum(["found", "not_found", "unsure"]), checked_at: z.string().max(40).optional() })).max(4).default([]),
  run_network_checks: z.boolean().default(true),
  save: z.boolean().default(true),
});   // unknown fields (a PIN, an OTP, anything else) are dropped, never stored or forwarded
const Register = z.object({ email: z.string().email().max(160).transform((s) => s.toLowerCase()), password: z.string().min(8).max(200), name: z.string().max(80).default("") });
const Login = z.object({ email: z.string().email().transform((s) => s.toLowerCase()), password: z.string().min(1).max(200) });
const Feedback = z.object({ checkId: z.string().max(60).nullish(), verdict: z.enum(["scam", "not_scam", "unsure"]), note: z.string().max(1000).default("") });

/** Hides digits typed after OTP, PIN, CVV or password, in case someone pastes them into a message. */
export const redact = (s: string) => s.replace(/\b(otp|pin|cvv|password|passcode)\b([^\d\n]{0,15})(\d[\d\s-]{2,10}\d)/gi, (_m, w, mid, d) => w + mid + d.replace(/\d/g, "•"));

const publicUser = (u: User) => ({ id: u.id, email: u.email, name: u.name, role: u.role });

export function createApp(cfg: Config, store: Store, ai: AiClient) {
  const app = express();
  app.disable("x-powered-by");
  app.use(helmet({ contentSecurityPolicy: false }));   // the static site sets its own policy; the API answers JSON only
  if (cfg.corsOrigins.length) app.use("/api", cors({ origin: cfg.corsOrigins }));
  app.use(express.json({ limit: "64kb" }));

  const sign = (u: User) => jwt.sign({ sub: u.id, role: u.role }, cfg.jwtSecret, { expiresIn: "7d" });
  const optionalAuth = async (req: Authed, _res: Response, next: NextFunction) => {
    const h = req.headers.authorization;
    if (h?.startsWith("Bearer ")) {
      try { const p = jwt.verify(h.slice(7), cfg.jwtSecret) as { sub: string }; req.user = (await store.userById(p.sub)) ?? undefined; } catch { /* treated as signed out */ }
    }
    next();
  };
  const needAuth = (req: Authed, res: Response, next: NextFunction) => (req.user ? next() : res.status(401).json({ error: "Sign in first" }));
  const needAdmin = (req: Authed, res: Response, next: NextFunction) => (req.user?.role === "admin" ? next() : res.status(403).json({ error: "Admins only" }));
  const wrap = (fn: (req: Authed, res: Response) => Promise<unknown>) => (req: Authed, res: Response, next: NextFunction) => fn(req, res).catch(next);
  const bad = (res: Response, e: z.ZodError) => res.status(400).json({ error: "Invalid input", fields: e.issues.map((i) => i.path.join(".")) });

  const authLimit = rateLimit({ windowMs: 15 * 60_000, limit: 30, standardHeaders: "draft-7", legacyHeaders: false });
  const analyzeLimit = rateLimit({ windowMs: 60_000, limit: 30, standardHeaders: "draft-7", legacyHeaders: false });
  app.use("/api", optionalAuth);

  app.get("/api/health", wrap(async (_req, res) => res.json({ status: "ok", ai: (await ai.health()) ? "ok" : "unreachable", storage: store.constructor.name })));

  app.post("/api/auth/register", authLimit, wrap(async (req, res) => {
    const p = Register.safeParse(req.body); if (!p.success) return bad(res, p.error);
    if (await store.userByEmail(p.data.email)) return res.status(409).json({ error: "This email already has an account" });
    const role = cfg.adminEmails.includes(p.data.email) ? "admin" : "user";
    const u = await store.addUser({ email: p.data.email, name: p.data.name, role, passwordHash: await bcrypt.hash(p.data.password, 10) });
    res.status(201).json({ token: sign(u), user: publicUser(u) });
  }));
  app.post("/api/auth/login", authLimit, wrap(async (req, res) => {
    const p = Login.safeParse(req.body); if (!p.success) return bad(res, p.error);
    const u = await store.userByEmail(p.data.email);
    if (!u || !(await bcrypt.compare(p.data.password, u.passwordHash))) return res.status(401).json({ error: "Wrong email or password" });
    res.json({ token: sign(u), user: publicUser(u) });
  }));
  app.get("/api/me", needAuth, (req: Authed, res) => res.json({ user: publicUser(req.user!) }));

  app.post("/api/analyze", analyzeLimit, wrap(async (req, res) => {
    const p = Analyze.safeParse(req.body); if (!p.success) return bad(res, p.error);
    const { save, ...input } = p.data;
    try {
      const result = await ai.analyze(input);
      let saved: string | null = null;
      if (req.user && save) {
        const stored = { ...input, text: redact(input.text), call_text: redact(input.call_text) };
        const c = await store.addCheck({ userId: req.user.id, input: stored, score: result.score, category: result.category, codes: (result.evidence ?? []).map((e: { code: string }) => e.code), result, expiresAt: new Date(Date.now() + cfg.historyDays * 86_400_000) });
        saved = c.id;
      }
      res.json({ ...result, saved });
    } catch (e) {
      if (e instanceof AiError) return res.status(e.status).json({ error: e.message });
      throw e;
    }
  }));

  app.get("/api/history", needAuth, wrap(async (req, res) => res.json({ checks: (await store.checksFor(req.user!.id, 50)).map(({ result, ...c }) => c), keptForDays: cfg.historyDays })));
  app.get("/api/history/:id", needAuth, wrap(async (req, res) => {
    const c = await store.check(req.params.id);
    return c && c.userId === req.user!.id ? res.json(c) : res.status(404).json({ error: "Not found" });
  }));
  app.delete("/api/history/:id", needAuth, wrap(async (req, res) => ((await store.deleteCheck(req.user!.id, req.params.id)) ? res.status(204).end() : res.status(404).json({ error: "Not found" }))));
  app.delete("/api/history", needAuth, wrap(async (req, res) => res.json({ deleted: await store.deleteChecks(req.user!.id) })));

  // Screenshot OCR for "Share to InvestGuard": the image goes to the AI service and is never stored.
  const imageBody = express.raw({ type: ["image/png", "image/jpeg", "image/webp"], limit: "5mb" });
  app.post("/api/ocr", analyzeLimit, imageBody, wrap(async (req, res) => {
    if (!Buffer.isBuffer(req.body) || !req.body.length) return res.status(415).json({ error: "Send a PNG, JPEG or WebP image" });
    try { res.json(await ai.ocr(req.body, String(req.headers["content-type"]))); }
    catch (e) { if (e instanceof AiError) return res.status(e.status).json({ error: e.message }); throw e; }
  }));

  app.post("/api/feedback", analyzeLimit, wrap(async (req, res) => {
    const p = Feedback.safeParse(req.body); if (!p.success) return bad(res, p.error);
    const r = await store.addReport({ userId: req.user?.id ?? null, checkId: p.data.checkId ?? null, verdict: p.data.verdict, note: p.data.note });
    res.status(201).json({ id: r.id });
  }));

  app.get("/api/admin/stats", needAuth, needAdmin, wrap(async (_req, res) => res.json(await store.stats(new Date(Date.now() - 7 * 86_400_000)))));
  app.get("/api/admin/feedback", needAuth, needAdmin, wrap(async (req, res) => {
    const s = req.query.status; const status = s === "open" || s === "reviewed" || s === "dismissed" ? s : undefined;
    res.json({ feedback: await store.reports(status) });
  }));
  app.patch("/api/admin/feedback/:id", needAuth, needAdmin, wrap(async (req, res) => {
    const p = z.object({ status: z.enum(["open", "reviewed", "dismissed"]) }).safeParse(req.body); if (!p.success) return bad(res, p.error);
    const r = await store.setReportStatus(req.params.id, p.data.status);
    return r ? res.json(r) : res.status(404).json({ error: "Not found" });
  }));

  // The installed app's service worker answers shares itself; this only catches a share that arrives before it is running.
  app.post("/share", (_req, res) => res.redirect(303, "/?shared=1#check"));
  if (cfg.staticDir) app.use(express.static(cfg.staticDir, { extensions: ["html"], maxAge: "1h" }));
  app.use("/api", (_req, res) => res.status(404).json({ error: "Not found" }));
  app.use((err: unknown, _req: Request, res: Response, _next: NextFunction) => {
    if ((err as { type?: string }).type === "entity.too.large") return res.status(413).json({ error: "Too large" });
    if ((err as { type?: string }).type === "entity.parse.failed") return res.status(400).json({ error: "Invalid JSON" });
    console.error(err); res.status(500).json({ error: "Something went wrong" });
  });
  return app;
}
