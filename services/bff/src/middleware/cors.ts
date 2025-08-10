import { cors } from "hono/cors";

import { origin } from "@/config/env";
import { Hono } from "hono";
import type { IHonoContext } from "~/packages/api/types/context";

export const corsMiddleware = new Hono<IHonoContext>();

corsMiddleware.use(
  cors({
    origin,
    allowHeaders: ["Content-Type", "Authorization"],
    allowMethods: ["GET", "POST", "OPTIONS"],
  })
);
