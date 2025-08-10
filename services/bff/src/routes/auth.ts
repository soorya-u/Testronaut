import { Hono } from "hono";

import { auth } from "@/auth";
import type { THonoApp } from "@/types/context";

export const authRoute = new Hono<THonoApp>()

authRoute.on(["GET", "POST"], "*", (c) => auth.handler(c.req.raw));
