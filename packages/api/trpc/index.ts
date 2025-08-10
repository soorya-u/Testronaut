import { initTRPC } from "@trpc/server";
import { ITrpcContext } from "../types/context";

export const t = initTRPC.context<ITrpcContext>().create();
