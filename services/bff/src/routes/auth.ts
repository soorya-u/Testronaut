import { Hono } from "hono";

import { auth } from "@/auth";
import type { IHonoContext } from "~/packages/api/types/context";

export const authRoute = new Hono<IHonoContext>();

authRoute.on(["GET", "POST"], "*", (c) => auth.handler(c.req.raw));
