import { hashPassword } from "../auth";
import { createDatabase } from "../db";
import { ProfileRepository } from "../repositories/profiles";
import { TransactionRepository } from "../repositories/transactions";
import { UserRepository } from "../repositories/users";

async function main() {
  const db = createDatabase();
  const users = new UserRepository(db);
  const profiles = new ProfileRepository(db);
  const transactions = new TransactionRepository(db);

  let user = users.findByEmail("demo@creditpath.local");
  if (!user) {
    user = users.create({
      name: "Demo User",
      email: "demo@creditpath.local",
      passwordHash: await hashPassword("password123")
    });
  }

  if (!user) throw new Error("Unable to seed demo user");

  profiles.upsert(user.id, {
    income: 58000,
    student: false,
    carriesBalance: false,
    priority: "cashback",
    creditScoreRange: "good",
    monthlyDebtPayment: 250
  });

  if (transactions.findByUserId(user.id).length === 0) {
    transactions.bulkCreate(user.id, [
      { date: "2026-06-03", merchant: "FreshMart", category: "Groceries", amount: 142.5 },
      { date: "2026-06-05", merchant: "City Diner", category: "Dining", amount: 68.2 },
      { date: "2026-06-08", merchant: "Shell", category: "Gas", amount: 74.1 },
      { date: "2026-06-12", merchant: "Netflix", category: "Subscriptions", amount: 18.99 },
      { date: "2026-05-22", merchant: "Air Canada", category: "Travel", amount: 320 },
      { date: "2026-05-27", merchant: "Metro", category: "Groceries", amount: 118.4 }
    ]);
  }

  console.log("Seeded demo@creditpath.local / password123");
  db.close();
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
