import cors from "cors";
import express from "express";
import helmet from "helmet";
import morgan from "morgan";
import { requireAuth } from "./auth";
import { config } from "./config";
import { DbClient } from "./db";
import { adminRoutes } from "./routes/admin";
import { authRoutes } from "./routes/auth";
import { profileRoutes } from "./routes/profile";
import { recommendationRoutes } from "./routes/recommendations";
import { transactionRoutes } from "./routes/transactions";
import { ProfileRepository } from "./repositories/profiles";
import { TransactionRepository } from "./repositories/transactions";
import { UserRepository } from "./repositories/users";

export function createApp(db: DbClient) {
  const app = express();
  const users = new UserRepository(db);
  const profiles = new ProfileRepository(db);
  const transactions = new TransactionRepository(db);
  const auth = requireAuth(users);

  app.use(helmet());
  app.use(cors({ origin: config.clientOrigin }));
  app.use(express.json({ limit: "1mb" }));
  app.use(morgan("dev"));

  app.get("/api/health", (_req, res) => res.json({ ok: true, service: "creditpath-api" }));
  app.use("/api/auth", authRoutes(users));
  app.use("/api/profile", auth, profileRoutes(profiles));
  app.use("/api/transactions", auth, transactionRoutes(transactions));
  app.use("/api/recommendations", auth, recommendationRoutes(profiles, transactions));
  app.use("/api/admin", auth, adminRoutes(users, profiles, transactions));

  return app;
}
