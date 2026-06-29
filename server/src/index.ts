import { createApp } from "./app";
import { config } from "./config";
import { createDatabase } from "./db";

const db = createDatabase();
const app = createApp(db);

app.listen(config.port, () => {
  console.log(`CreditPath API running on http://localhost:${config.port}`);
});
