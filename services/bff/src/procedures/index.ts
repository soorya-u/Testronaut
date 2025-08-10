import { router as routerBuilder } from "~/packages/api/trpc/router";
import type { AppRouter } from "~/packages/api/_routes";

import { publicRouter } from "./public";

export const router: AppRouter = routerBuilder({
  public: publicRouter,
});
