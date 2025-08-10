import { auth } from "@/auth";
import type { IHonoContext } from"~/packages/api/types/context";
import { Hono } from "hono";

export const authMiddleware = new Hono<IHonoContext>();

authMiddleware.use(async (c, next) => {
  const session = await auth.api.getSession({ headers: c.req.raw.headers });

  if (!session) {
    c.set("user", null);
    c.set("session", null);
    return await next();
  }

  c.set("user", session.user);
  c.set("session", session.session);
  return await next();
});
