import { Router } from "express";
import { AuthedRequest } from "../auth";
import { ProfileRepository } from "../repositories/profiles";
import { profileSchema } from "../validation";

export function profileRoutes(profiles: ProfileRepository) {
  const router = Router();

  router.get("/", (req: AuthedRequest, res) => {
    return res.json({ profile: profiles.findByUserId(req.user!.id) });
  });

  router.put("/", (req: AuthedRequest, res) => {
    const parsed = profileSchema.safeParse(req.body);
    if (!parsed.success) return res.status(400).json({ error: "Invalid profile", details: parsed.error.flatten() });
    return res.json({ profile: profiles.upsert(req.user!.id, parsed.data) });
  });

  return router;
}
