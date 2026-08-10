import { recommendCard } from "./recommendationEngine";
import { Profile, SpendingSummary } from "../types";

const baseProfile: Profile = {
  id: 1,
  userId: 1,
  income: 60000,
  student: false,
  carriesBalance: false,
  priority: "cashback",
  creditScoreRange: "good",
  monthlyDebtPayment: 200,
  createdAt: "2026-06-28",
  updatedAt: "2026-06-28"
};

const summary = (topCategory: SpendingSummary["topCategory"]): SpendingSummary => ({
  monthlyTotal: 800,
  categoryTotals: topCategory ? [{ category: topCategory, total: 500 }] : [],
  monthlyTrend: [{ month: "2026-06", total: 800 }],
  topCategory,
  unusualAlert: null
});

describe("recommendCard", () => {
  it("recommends a student starter card for students or low income users", () => {
    const result = recommendCard({ ...baseProfile, student: true, income: 12000 }, summary("Dining"));
    expect(result.cardType).toBe("Student Starter");
    expect(result.reasons[0]).toMatch(/entry-level/);
  });

  it("recommends cashback for everyday top categories", () => {
    const result = recommendCard(baseProfile, summary("Groceries"));
    expect(result.cardType).toBe("Cashback");
    expect(result.cards[0].cardType).toBe("Cashback");
    expect(result.cards[0].applyUrl).toMatch(/^https:\/\//);
  });

  it("honours a cashback goal before a one-off travel spending signal", () => {
    const result = recommendCard(baseProfile, summary("Travel"));
    expect(result.cardType).toBe("Cashback");
    expect(result.cards[0].cardType).toBe("Cashback");
  });

  it("recommends travel rewards when travel is the top category", () => {
    const result = recommendCard({ ...baseProfile, priority: "travel" }, summary("Travel"));
    expect(result.cardType).toBe("Travel Rewards");
  });

  it("prioritizes low interest when the user carries a balance", () => {
    const result = recommendCard({ ...baseProfile, carriesBalance: true }, summary("Groceries"));
    expect(result.cardType).toBe("Low Interest");
    expect(result.cards[0].id).toBe("mbna-true-line");
    expect(result.cards[0].estimatedInterestSavings).toBeGreaterThan(0);
  });
});
