import { Hono } from "hono";
import { trpcServer } from "@hono/trpc-server";

import { router } from "@/procedures";
import type { THonoApp } from "@/types/context";

export const trpcRoute = new Hono<THonoApp>();

trpcRoute.use("*", trpcServer({ router }));
