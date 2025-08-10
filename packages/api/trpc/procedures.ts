import { TRPCError } from "@trpc/server";
import { t } from ".";

export const publicProcedure = t.procedure;

export const authenticatedProcedure = t.procedure.use(async ({ ctx, next }) => {
  const user = ctx.user;
  const session = ctx.session;

  if (!user || !session)
    throw new TRPCError({
      code: "UNAUTHORIZED",
      message: "this is a protected route",
    });

  return await next({ ctx: { user, session } });
});

export const authorizedProcedure = t.procedure;
