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
  passwordHash: string;
  role: "user" | "admin";
  createdAt: string;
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
  createdAt: string;
  updatedAt: string;
}

export interface Transaction {
  id: number;
  userId: number;
  date: string;
  merchant: string;
  category: SpendingCategory;
  amount: number;
  createdAt: string;
}

export interface RecommendationResult {
  cardType: CardType;
  confidence: number;
  reasons: string[];
  readinessTips: string[];
}

export interface SpendingSummary {
  monthlyTotal: number;
  categoryTotals: Array<{ category: SpendingCategory; total: number }>;
  monthlyTrend: Array<{ month: string; total: number }>;
  topCategory: SpendingCategory | null;
  unusualAlert: string | null;
}
