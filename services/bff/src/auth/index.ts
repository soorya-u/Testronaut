import { betterAuth } from "better-auth";
import { drizzleAdapter } from "better-auth/adapters/drizzle";

import { db } from "@/database";
import { isProduction } from "@/config/env";

const database = drizzleAdapter(db, {
  provider: "pg",
  usePlural: true,
  debugLogs: !isProduction,
});

export const auth = betterAuth({ database });
