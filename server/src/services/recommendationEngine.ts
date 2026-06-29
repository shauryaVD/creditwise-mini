import { Profile, RecommendationResult, SpendingSummary } from "../types";

export function recommendCard(profile: Profile | null, spending: SpendingSummary): RecommendationResult {
  const reasons: string[] = [];
  const tips: string[] = [];

  if (!profile) {
    return {
      cardType: "Student Starter",
      confidence: 55,
      reasons: ["Complete your financial profile to get a more precise recommendation."],
      readinessTips: [
        "Add income, student status, and credit goal details.",
        "Add at least one month of demo transactions for spending insights."
      ]
    };
  }

  if (profile.carriesBalance || profile.priority === "low-interest") {
    reasons.push("You indicated that interest rate or carrying a balance matters, so lower APR should be prioritized.");
    tips.push("Focus on paying balances in full before optimizing for rewards.");
    tips.push("Keep utilization under 30% to improve credit readiness.");
    return finish("Low Interest", 86, reasons, tips, spending);
  }

  if (profile.student || profile.income < 25000 || profile.priority === "build-credit") {
    reasons.push("Your student/build-credit profile or income level fits an entry-level card path.");
    tips.push("Start with a low-limit card and set automatic payment reminders.");
    tips.push("Keep applications spaced out to avoid unnecessary hard checks.");
    return finish("Student Starter", 82, reasons, tips, spending);
  }

  const topCategory = spending.topCategory;
  if (topCategory === "Travel") {
    reasons.push("Travel is your top spending category, which aligns with travel rewards value.");
    tips.push("Compare annual fees against your expected travel redemption value.");
    return finish("Travel Rewards", 84, reasons, tips, spending);
  }

  if (["Groceries", "Gas", "Dining"].includes(topCategory ?? "") || profile.priority === "cashback") {
    reasons.push("Your strongest spending categories align with everyday cashback rewards.");
    tips.push("Use category caps when comparing cashback cards.");
    return finish("Cashback", 88, reasons, tips, spending);
  }

  if (profile.priority === "travel") {
    reasons.push("You selected travel as your card goal, even though your current transactions are not travel-heavy yet.");
    tips.push("Estimate future travel spend before accepting an annual-fee travel card.");
    return finish("Travel Rewards", 76, reasons, tips, spending);
  }

  reasons.push("Your profile is stable and everyday rewards are the best general starting point.");
  tips.push("Track groceries, gas, and dining for one more month to sharpen card fit.");
  return finish("Cashback", 72, reasons, tips, spending);
}

function finish(
  cardType: RecommendationResult["cardType"],
  confidence: number,
  reasons: string[],
  tips: string[],
  spending: SpendingSummary
): RecommendationResult {
  if (spending.unusualAlert) {
    tips.push("Review unusual category spikes before deciding whether a rewards card fits your normal spending.");
  }
  if (spending.monthlyTotal > 0) {
    tips.push(`Current tracked monthly spend is about $${spending.monthlyTotal.toFixed(2)}; use this as the baseline for reward estimates.`);
  }

  return {
    cardType,
    confidence,
    reasons,
    readinessTips: [...new Set(tips)].slice(0, 4)
  };
}
