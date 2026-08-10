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
  cards: CardProductMatch[];
  estimatedAnnualSavings: number;
}

export interface CardProductMatch {
  id: string;
  issuer: string;
  name: string;
  network: string;
  cardType: CardType;
  annualFee: number;
  purchaseRateLabel: string;
  bestFor: string;
  rewardSummary: string;
  applyUrl: string;
  officialUrl: string;
  sourceLabel: string;
  sourceVerifiedAt: string;
  imageUrl?: string;
  badges: string[];
  art: {
    tone: "blue" | "orange" | "gold" | "black" | "slate" | "red";
    last4: string;
  };
  matchScore: number;
  estimatedAnnualRewards: number;
  estimatedInterestSavings: number;
  estimatedAnnualValue: number;
  fitReasons: string[];
  caution: string;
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
