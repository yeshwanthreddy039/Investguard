import { randomBytes } from "node:crypto";

const env = process.env;
export const config = {
  port: Number(env.PORT ?? 8080),
  aiUrl: (env.AI_SERVICE_URL ?? "http://localhost:8001").replace(/\/$/, ""),
  aiKey: env.AI_SERVICE_KEY ?? "",
  jwtSecret: env.JWT_SECRET ?? randomBytes(32).toString("hex"),   // dev only: tokens reset on restart
  jwtSecretFromEnv: Boolean(env.JWT_SECRET),
  mongoUrl: env.MONGO_URL ?? "",
  adminEmails: (env.ADMIN_EMAILS ?? "").split(",").map((s) => s.trim().toLowerCase()).filter(Boolean),
  corsOrigins: (env.CORS_ORIGINS ?? "").split(",").map((s) => s.trim()).filter(Boolean),
  historyDays: Number(env.HISTORY_DAYS ?? 30),
  staticDir: env.STATIC_DIR ?? "",
};
export type Config = typeof config;
