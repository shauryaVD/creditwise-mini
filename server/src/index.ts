import express from "express";
import path from "node:path";
import { createApp } from "./app";
import { config } from "./config";
import { createDatabase } from "./db";

const db = createDatabase();
const app = createApp(db);
const clientDist = path.resolve(__dirname, "../../client/dist");

app.use(express.static(clientDist));
app.get("*", (_req, res) => res.sendFile(path.join(clientDist, "index.html")));

app.listen(config.port, () => {
  console.log(`CreditPath API running on http://localhost:${config.port}`);
});
