import { TRPCError } from "@trpc/server";

export const mockFn = () => {
  throw new TRPCError({
    code: "NOT_IMPLEMENTED",
    message: "procedure not yet implemented",
  });
};
