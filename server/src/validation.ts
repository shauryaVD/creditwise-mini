import { z } from "zod";

export const categories = [
  "Groceries",
  "Dining",
  "Rent",
  "Transportation",
  "Entertainment",
  "Subscriptions",
  "Gas",
  "Travel",
  "Other"
] as const;

export const signupSchema = z.object({
  name: z.string().min(2),
  email: z.string().email(),
  password: z.string().min(6)
});

export const loginSchema = z.object({
  email: z.string().email(),
  password: z.string().min(1)
});

export const profileSchema = z.object({
  income: z.coerce.number().min(0),
  student: z.boolean(),
  carriesBalance: z.boolean(),
  priority: z.enum(["cashback", "travel", "low-interest", "build-credit"]),
  creditScoreRange: z.enum(["unknown", "poor", "fair", "good", "excellent"]),
  monthlyDebtPayment: z.coerce.number().min(0).default(0)
});

export const transactionSchema = z.object({
  date: z.string().regex(/^\d{4}-\d{2}-\d{2}$/),
  merchant: z.string().min(1),
  category: z.enum(categories),
  amount: z.coerce.number().positive()
});

export const transactionBulkSchema = z.object({
  transactions: z.array(transactionSchema).min(1).max(500)
});
