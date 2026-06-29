import bcrypt from "bcryptjs";
import { NextFunction, Request, Response } from "express";
import { UserRepository } from "./repositories/users";
import { User } from "./types";

export interface AuthedRequest extends Request {
  user?: User;
}

export function publicUser(user: User) {
  return {
    id: user.id,
    name: user.name,
    email: user.email,
    role: user.role
  };
}

export function createDemoToken(userId: number) {
  return Buffer.from(`demo:${userId}`).toString("base64url");
}

export function readDemoToken(token: string) {
  const decoded = Buffer.from(token, "base64url").toString("utf8");
  const [, id] = decoded.split(":");
  return decoded.startsWith("demo:") ? Number(id) : NaN;
}

export async function hashPassword(password: string) {
  return bcrypt.hash(password, 10);
}

export async function comparePassword(password: string, hash: string) {
  return bcrypt.compare(password, hash);
}

export function requireAuth(users: UserRepository) {
  return (req: AuthedRequest, res: Response, next: NextFunction) => {
    const header = req.headers.authorization;
    if (!header?.startsWith("Bearer ")) return res.status(401).json({ error: "Missing demo token" });

    const userId = readDemoToken(header.slice("Bearer ".length));
    if (!Number.isFinite(userId)) return res.status(401).json({ error: "Invalid demo token" });

    const user = users.findById(userId);
    if (!user) return res.status(401).json({ error: "User not found" });

    req.user = user;
    next();
  };
}
