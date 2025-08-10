import { publicContract } from "../contracts";
import { router } from "../trpc/router";
import { mockFn } from "./mock";

export const mockPublicRouter = router({
  healthz: publicContract.healthz.query(mockFn),
});
