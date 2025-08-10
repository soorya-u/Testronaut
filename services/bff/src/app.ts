import "dotenv/config";
import { Hono } from "hono";

import { corsMiddleware } from "@/middleware/cors";
import { authMiddleware } from "@/middleware/auth";

import type { THonoApp } from "@/types/context";
import { authRoute } from "./routes/auth";
import { trpcRoute } from "./routes/trpc";

export const app = new Hono<THonoApp>();

app.route("*", corsMiddleware);
app.route("*", authMiddleware);
app.route("/api/auth", authRoute);
app.route("/trpc", trpcRoute);

// This is exported by default in case if it is deployed in cloudflare worker
export default app;
