import { randomUUID } from "node:crypto";
import { MongoClient, type Collection } from "mongodb";

export interface User { id: string; email: string; name: string; passwordHash: string; role: "user" | "admin"; createdAt: Date }
export interface Check { id: string; userId: string | null; input: Record<string, unknown>; score: number; category: string; codes: string[]; result: unknown; createdAt: Date; expiresAt: Date }
export interface Report { id: string; userId: string | null; checkId: string | null; verdict: "scam" | "not_scam" | "unsure"; note: string; status: "open" | "reviewed" | "dismissed"; createdAt: Date }

export interface Store {
  addUser(u: Omit<User, "id" | "createdAt">): Promise<User>;
  userByEmail(email: string): Promise<User | null>;
  userById(id: string): Promise<User | null>;
  addCheck(c: Omit<Check, "id" | "createdAt">): Promise<Check>;
  checksFor(userId: string, limit: number): Promise<Check[]>;
  check(id: string): Promise<Check | null>;
  deleteCheck(userId: string, id: string): Promise<boolean>;
  deleteChecks(userId: string): Promise<number>;
  addReport(r: Omit<Report, "id" | "createdAt" | "status">): Promise<Report>;
  reports(status?: Report["status"]): Promise<Report[]>;
  setReportStatus(id: string, status: Report["status"]): Promise<Report | null>;
  stats(since: Date): Promise<{ users: number; checks: number; byCategory: Record<string, number>; perDay: Record<string, number>; reports: Record<string, number> }>;
}

const day = (d: Date) => d.toISOString().slice(0, 10);

/** Keeps everything in memory. Used for tests and when MONGO_URL is not set. */
export class MemoryStore implements Store {
  users: User[] = []; checksList: Check[] = []; reportsList: Report[] = [];
  private live() { const now = Date.now(); this.checksList = this.checksList.filter((c) => c.expiresAt.getTime() > now); return this.checksList; }
  async addUser(u: Omit<User, "id" | "createdAt">) { const x = { ...u, id: randomUUID(), createdAt: new Date() }; this.users.push(x); return x; }
  async userByEmail(email: string) { return this.users.find((u) => u.email === email) ?? null; }
  async userById(id: string) { return this.users.find((u) => u.id === id) ?? null; }
  async addCheck(c: Omit<Check, "id" | "createdAt">) { const x = { ...c, id: randomUUID(), createdAt: new Date() }; this.checksList.push(x); return x; }
  async checksFor(userId: string, limit: number) { return this.live().filter((c) => c.userId === userId).sort((a, b) => +b.createdAt - +a.createdAt).slice(0, limit); }
  async check(id: string) { return this.live().find((c) => c.id === id) ?? null; }
  async deleteCheck(userId: string, id: string) { const n = this.checksList.length; this.checksList = this.checksList.filter((c) => !(c.id === id && c.userId === userId)); return this.checksList.length < n; }
  async deleteChecks(userId: string) { const n = this.checksList.length; this.checksList = this.checksList.filter((c) => c.userId !== userId); return n - this.checksList.length; }
  async addReport(r: Omit<Report, "id" | "createdAt" | "status">) { const x: Report = { ...r, id: randomUUID(), status: "open", createdAt: new Date() }; this.reportsList.push(x); return x; }
  async reports(status?: Report["status"]) { return this.reportsList.filter((r) => !status || r.status === status).sort((a, b) => +b.createdAt - +a.createdAt); }
  async setReportStatus(id: string, status: Report["status"]) { const r = this.reportsList.find((x) => x.id === id); if (r) r.status = status; return r ?? null; }
  async stats(since: Date) {
    const checks = this.live(), byCategory: Record<string, number> = {}, perDay: Record<string, number> = {}, reports: Record<string, number> = {};
    checks.forEach((c) => { byCategory[c.category] = (byCategory[c.category] ?? 0) + 1; if (c.createdAt >= since) perDay[day(c.createdAt)] = (perDay[day(c.createdAt)] ?? 0) + 1; });
    this.reportsList.forEach((r) => (reports[r.status] = (reports[r.status] ?? 0) + 1));
    return { users: this.users.length, checks: checks.length, byCategory, perDay, reports };
  }
}

/** MongoDB storage. Checks expire through a TTL index on expiresAt. */
export class MongoStore implements Store {
  private constructor(private u: Collection<User>, private c: Collection<Check>, private r: Collection<Report>) {}
  static async connect(url: string) {
    const db = (await new MongoClient(url).connect()).db();
    const s = new MongoStore(db.collection<User>("users"), db.collection<Check>("checks"), db.collection<Report>("reports"));
    await s.u.createIndex({ email: 1 }, { unique: true });
    await s.c.createIndex({ userId: 1, createdAt: -1 });
    await s.c.createIndex({ expiresAt: 1 }, { expireAfterSeconds: 0 });
    await s.r.createIndex({ status: 1, createdAt: -1 });
    return s;
  }
  private clean<T extends { _id?: unknown }>(d: T | null) { if (!d) return null; const { _id, ...rest } = d; return rest as Omit<T, "_id">; }
  async addUser(u: Omit<User, "id" | "createdAt">) { const x = { ...u, id: randomUUID(), createdAt: new Date() }; await this.u.insertOne({ ...x }); return x; }
  async userByEmail(email: string) { return this.clean(await this.u.findOne({ email })) as User | null; }
  async userById(id: string) { return this.clean(await this.u.findOne({ id })) as User | null; }
  async addCheck(c: Omit<Check, "id" | "createdAt">) { const x = { ...c, id: randomUUID(), createdAt: new Date() }; await this.c.insertOne({ ...x }); return x; }
  async checksFor(userId: string, limit: number) { return (await this.c.find({ userId }).sort({ createdAt: -1 }).limit(limit).toArray()).map((d) => this.clean(d) as Check); }
  async check(id: string) { return this.clean(await this.c.findOne({ id })) as Check | null; }
  async deleteCheck(userId: string, id: string) { return (await this.c.deleteOne({ id, userId })).deletedCount === 1; }
  async deleteChecks(userId: string) { return (await this.c.deleteMany({ userId })).deletedCount; }
  async addReport(r: Omit<Report, "id" | "createdAt" | "status">) { const x: Report = { ...r, id: randomUUID(), status: "open", createdAt: new Date() }; await this.r.insertOne({ ...x }); return x; }
  async reports(status?: Report["status"]) { return (await this.r.find(status ? { status } : {}).sort({ createdAt: -1 }).limit(200).toArray()).map((d) => this.clean(d) as Report); }
  async setReportStatus(id: string, status: Report["status"]) { await this.r.updateOne({ id }, { $set: { status } }); return this.clean(await this.r.findOne({ id })) as Report | null; }
  async stats(since: Date) {
    const byCategory: Record<string, number> = {}, perDay: Record<string, number> = {}, reports: Record<string, number> = {};
    for (const g of await this.c.aggregate<{ _id: string; n: number }>([{ $group: { _id: "$category", n: { $sum: 1 } } }]).toArray()) byCategory[g._id] = g.n;
    for (const g of await this.c.aggregate<{ _id: string; n: number }>([{ $match: { createdAt: { $gte: since } } }, { $group: { _id: { $dateToString: { format: "%Y-%m-%d", date: "$createdAt" } }, n: { $sum: 1 } } }]).toArray()) perDay[g._id] = g.n;
    for (const g of await this.r.aggregate<{ _id: string; n: number }>([{ $group: { _id: "$status", n: { $sum: 1 } } }]).toArray()) reports[g._id] = g.n;
    return { users: await this.u.countDocuments(), checks: await this.c.countDocuments(), byCategory, perDay, reports };
  }
}
