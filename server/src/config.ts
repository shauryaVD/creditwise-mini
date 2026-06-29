import path from "node:path";
import dotenv from "dotenv";

dotenv.config();

export const config = {
  port: Number(process.env.PORT ?? 4000),
  clientOrigin: process.env.CLIENT_ORIGIN ?? "http://localhost:5173",
  databaseFile:
    process.env.DATABASE_FILE ??
    path.join(process.cwd(), "data", "creditpath.sqlite")
};
