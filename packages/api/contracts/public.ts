import { healthzSchema } from "../schemas/public";
import { publicProcedure } from "../trpc/procedures";

export const publicContract = {
  healthz: publicProcedure.output(healthzSchema),
};
