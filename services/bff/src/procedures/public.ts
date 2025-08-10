import { getHeathz } from "@/controllers/public";

import { router } from "~/packages/api/trpc/router";
import { publicContract } from "~/packages/api/contracts";

export const publicRouter = router({
  healthz: publicContract.healthz.query(getHeathz),
});
