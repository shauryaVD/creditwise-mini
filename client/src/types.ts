export type CardType = "Student Starter" | "Cashback" | "Travel Rewards" | "Low Interest";

export type SpendingCategory =
  | "Groceries"
  | "Dining"
  | "Rent"
  | "Transportation"
  | "Entertainment"
  | "Subscriptions"
  | "Gas"
  | "Travel"
  | "Other";

export interface User {
  id: number;
  name: string;
  email: string;
  role: "user" | "admin";
}

export interface Profile {
  id: number;
  userId: number;
  income: number;
  student: boolean;
  carriesBalance: boolean;
  priority: "cashback" | "travel" | "low-interest" | "build-credit";
  creditScoreRange: "unknown" | "poor" | "fair" | "good" | "excellent";
  monthlyDebtPayment: number;
}

export interface Transaction {
  id: number;
  userId: number;
  date: string;
  merchant: string;
  category: SpendingCategory;
  amount: number;
}

export interface SpendingSummary {
  monthlyTotal: number;
  categoryTotals: Array<{ category: SpendingCategory; total: number }>;
  monthlyTrend: Array<{ month: string; total: number }>;
  topCategory: SpendingCategory | null;
  unusualAlert: string | null;
}

export interface Recommendation {
  cardType: CardType;
  confidence: number;
  reasons: string[];
  readinessTips: string[];
}

export const categories: SpendingCategory[] = [
  "Groceries",
  "Dining",
  "Rent",
  "Transportation",
  "Entertainment",
  "Subscriptions",
  "Gas",
  "Travel",
  "Other"
];
