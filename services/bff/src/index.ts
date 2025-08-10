import "dotenv/config";
import { Hono } from "hono";

import { corsMiddleware } from "@/middleware/cors";
import { authMiddleware } from "@/middleware/auth";

import { authRoute } from "@/routes/auth";
import { trpcRoute } from "@/routes/trpc";

import { port } from "@/config/env";

import type { IHonoContext } from "~/packages/api/types/context";

const app = new Hono<IHonoContext>();
const { fetch } = app;

app.route("*", corsMiddleware);
app.route("*", authMiddleware);
app.route("/api/auth", authRoute);
app.route("/trpc", trpcRoute);

export default { fetch, port };
