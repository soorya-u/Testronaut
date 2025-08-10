import { Hono, type Context } from "hono";
import { trpcServer } from "@hono/trpc-server";

import { router } from "@/procedures";
import type { IHonoContext } from "~/packages/api/types/context";

export const trpcRoute = new Hono<IHonoContext>();

trpcRoute.use(
  "*",
  trpcServer({
    router,
    createContext: (_, ctx: Context<IHonoContext>) => ({
      user: ctx.get("user"),
      session: ctx.get("session"),
    }),
  })
);
