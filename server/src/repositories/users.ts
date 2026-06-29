import { DbClient } from "../db";
import { User } from "../types";

const mapUser = (row: any): User => ({
  id: row.id,
  name: row.name,
  email: row.email,
  passwordHash: row.password_hash,
  role: row.role,
  createdAt: row.created_at
});

export class UserRepository {
  constructor(private readonly db: DbClient) {}

  create(input: { name: string; email: string; passwordHash: string; role?: "user" | "admin" }) {
    const result = this.db
      .prepare("INSERT INTO users (name, email, password_hash, role) VALUES (?, ?, ?, ?)")
      .run(input.name, input.email.toLowerCase(), input.passwordHash, input.role ?? "user");
    return this.findById(Number(result.lastInsertRowid));
  }

  findByEmail(email: string): User | null {
    const row = this.db.prepare("SELECT * FROM users WHERE email = ?").get(email.toLowerCase());
    return row ? mapUser(row) : null;
  }

  findById(id: number): User | null {
    const row = this.db.prepare("SELECT * FROM users WHERE id = ?").get(id);
    return row ? mapUser(row) : null;
  }

  count() {
    const row = this.db.prepare("SELECT COUNT(*) as count FROM users").get() as { count: number };
    return Number(row.count);
  }
}
