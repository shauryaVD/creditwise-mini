import { Router } from "express";
import { AuthedRequest } from "../auth";
import { ProfileRepository } from "../repositories/profiles";
import { TransactionRepository } from "../repositories/transactions";
import { recommendCard } from "../services/recommendationEngine";
import { summarizeSpending } from "../services/spending";

export function recommendationRoutes(profiles: ProfileRepository, transactions: TransactionRepository) {
  const router = Router();

  router.get("/", (req: AuthedRequest, res) => {
    const profile = profiles.findByUserId(req.user!.id);
    const summary = summarizeSpending(transactions.findByUserId(req.user!.id));
    return res.json({ recommendation: recommendCard(profile, summary), spending: summary });
  });

  return router;
}
