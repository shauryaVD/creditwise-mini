import { Router } from "express";
import { ProfileRepository } from "../repositories/profiles";
import { TransactionRepository } from "../repositories/transactions";
import { UserRepository } from "../repositories/users";
import { recommendCard } from "../services/recommendationEngine";
import { summarizeSpending } from "../services/spending";

export function adminRoutes(users: UserRepository, profiles: ProfileRepository, transactions: TransactionRepository) {
  const router = Router();

  router.get("/metrics", (_req, res) => {
    const allTransactions = transactions.all();
    const allProfiles = profiles.all();
    const globalSummary = summarizeSpending(allTransactions);
    const recommendationCounts = new Map<string, number>();

    for (const profile of allProfiles) {
      const userTransactions = allTransactions.filter((tx) => tx.userId === profile.userId);
      const recommendation = recommendCard(profile, summarizeSpending(userTransactions));
      recommendationCounts.set(recommendation.cardType, (recommendationCounts.get(recommendation.cardType) ?? 0) + 1);
    }

    const mostRecommendedCardType =
      [...recommendationCounts.entries()].sort((a, b) => b[1] - a[1])[0]?.[0] ?? "No recommendations yet";

    const monthlyTotals = new Map<number, number>();
    for (const tx of allTransactions) monthlyTotals.set(tx.userId, (monthlyTotals.get(tx.userId) ?? 0) + tx.amount);
    const averageMonthlySpending =
      monthlyTotals.size === 0
        ? 0
        : Math.round(([...monthlyTotals.values()].reduce((sum, value) => sum + value, 0) / monthlyTotals.size) * 100) / 100;

    return res.json({
      totalUsers: users.count(),
      totalTransactions: transactions.count(),
      mostRecommendedCardType,
      averageMonthlySpending,
      topSpendingCategory: globalSummary.topCategory,
      categoryTotals: globalSummary.categoryTotals
    });
  });

  return router;
}
