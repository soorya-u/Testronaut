import { router as proxyRouter } from "~/packages/api/trpc/router";
import { publicContract } from "~/packages/api/contracts";

export const router = proxyRouter({
  public: {
    healthz: publicContract.healthz.query(() => "asdasd"),
  },
});
