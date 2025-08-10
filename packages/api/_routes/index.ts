import { router } from "../trpc/router";
import { mockPublicRouter } from "./public";

export const mockRouter = router({
  public: mockPublicRouter,
});

export type AppRouter = typeof mockRouter;
