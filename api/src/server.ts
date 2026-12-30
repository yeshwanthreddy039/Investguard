import { httpAi } from "./ai.js";
import { createApp } from "./app.js";
import { config } from "./config.js";
import { MemoryStore, MongoStore, type Store } from "./store.js";

const store: Store = config.mongoUrl ? await MongoStore.connect(config.mongoUrl) : new MemoryStore();
if (!config.mongoUrl) console.warn("MONGO_URL not set: accounts and history are kept in memory and lost on restart");
if (!config.jwtSecretFromEnv) console.warn("JWT_SECRET not set: a random one is used, so sign-ins end when the server restarts");
createApp(config, store, httpAi(config)).listen(config.port, () => console.log(`InvestGuard API on :${config.port}`));
