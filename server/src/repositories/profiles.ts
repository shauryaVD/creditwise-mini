import { DbClient } from "../db";
import { Profile } from "../types";

const mapProfile = (row: any): Profile => ({
  id: row.id,
  userId: row.user_id,
  income: row.income,
  student: Boolean(row.student),
  carriesBalance: Boolean(row.carries_balance),
  priority: row.priority,
  creditScoreRange: row.credit_score_range,
  monthlyDebtPayment: row.monthly_debt_payment,
  createdAt: row.created_at,
  updatedAt: row.updated_at
});

export class ProfileRepository {
  constructor(private readonly db: DbClient) {}

  upsert(userId: number, input: Omit<Profile, "id" | "userId" | "createdAt" | "updatedAt">) {
    this.db
      .prepare(
        `INSERT INTO profiles (user_id, income, student, carries_balance, priority, credit_score_range, monthly_debt_payment)
         VALUES (@userId, @income, @student, @carriesBalance, @priority, @creditScoreRange, @monthlyDebtPayment)
         ON CONFLICT(user_id) DO UPDATE SET
          income = excluded.income,
          student = excluded.student,
          carries_balance = excluded.carries_balance,
          priority = excluded.priority,
          credit_score_range = excluded.credit_score_range,
          monthly_debt_payment = excluded.monthly_debt_payment,
          updated_at = CURRENT_TIMESTAMP`
      )
      .run({
        userId,
        income: input.income,
        student: input.student ? 1 : 0,
        carriesBalance: input.carriesBalance ? 1 : 0,
        priority: input.priority,
        creditScoreRange: input.creditScoreRange,
        monthlyDebtPayment: input.monthlyDebtPayment
      });

    return this.findByUserId(userId);
  }

  findByUserId(userId: number): Profile | null {
    const row = this.db.prepare("SELECT * FROM profiles WHERE user_id = ?").get(userId);
    return row ? mapProfile(row) : null;
  }

  all(): Profile[] {
    return this.db.prepare("SELECT * FROM profiles").all().map(mapProfile);
  }
}
