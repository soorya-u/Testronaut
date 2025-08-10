import { cors } from "hono/cors";

import { origin } from "@/config/env";
import { Hono } from "hono";
import type { THonoApp } from "@/types/context";

export const corsMiddleware = new Hono<THonoApp>();

corsMiddleware.use(
  cors({
    origin,
    allowHeaders: ["Content-Type", "Authorization"],
    allowMethods: ["GET", "POST", "OPTIONS"],
  })
);
