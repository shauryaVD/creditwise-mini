import request from "supertest";
import { createApp } from "./app";
import { createDatabase } from "./db";

function app() {
  return createApp(createDatabase(":memory:"));
}

async function signupAgent() {
  const server = app();
  const signup = await request(server)
    .post("/api/auth/signup")
    .send({ name: "Test User", email: `test-${Date.now()}@example.com`, password: "password123" })
    .expect(201);
  return { server, token: signup.body.token };
}

describe("CreditPath API", () => {
  it("signs up and logs in a demo user", async () => {
    const server = app();
    await request(server)
      .post("/api/auth/signup")
      .send({ name: "Demo", email: "demo@example.com", password: "password123" })
      .expect(201);

    const login = await request(server)
      .post("/api/auth/login")
      .send({ email: "demo@example.com", password: "password123" })
      .expect(200);

    expect(login.body.token).toBeTruthy();
    expect(login.body.user.email).toBe("demo@example.com");
  });

  it("creates and reads a profile", async () => {
    const { server, token } = await signupAgent();
    const profile = await request(server)
      .put("/api/profile")
      .set("Authorization", `Bearer ${token}`)
      .send({
        income: 42000,
        student: false,
        carriesBalance: false,
        priority: "cashback",
        creditScoreRange: "fair",
        monthlyDebtPayment: 100
      })
      .expect(200);

    expect(profile.body.profile.income).toBe(42000);

    const read = await request(server).get("/api/profile").set("Authorization", `Bearer ${token}`).expect(200);
    expect(read.body.profile.priority).toBe("cashback");
  });

  it("adds transactions and returns spending summary", async () => {
    const { server, token } = await signupAgent();
    await request(server)
      .post("/api/transactions")
      .set("Authorization", `Bearer ${token}`)
      .send({ date: "2026-06-01", merchant: "Metro", category: "Groceries", amount: 100 })
      .expect(201);

    const read = await request(server).get("/api/transactions").set("Authorization", `Bearer ${token}`).expect(200);
    expect(read.body.transactions).toHaveLength(1);
    expect(read.body.summary.topCategory).toBe("Groceries");
  });

  it("returns a recommendation after profile and transactions are present", async () => {
    const { server, token } = await signupAgent();
    await request(server)
      .put("/api/profile")
      .set("Authorization", `Bearer ${token}`)
      .send({
        income: 65000,
        student: false,
        carriesBalance: false,
        priority: "cashback",
        creditScoreRange: "good",
        monthlyDebtPayment: 200
      });
    await request(server)
      .post("/api/transactions")
      .set("Authorization", `Bearer ${token}`)
      .send({ date: "2026-06-01", merchant: "Shell", category: "Gas", amount: 120 });

    const rec = await request(server).get("/api/recommendations").set("Authorization", `Bearer ${token}`).expect(200);
    expect(rec.body.recommendation.cardType).toBe("Cashback");
    expect(rec.body.recommendation.reasons.length).toBeGreaterThan(0);
  });
});
