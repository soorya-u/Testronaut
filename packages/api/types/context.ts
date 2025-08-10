import type { Session, User } from "better-auth";

export type ITrpcContext = {
  user: User | null;
  session: Session | null;
};

export type IHonoContext = {
  Variables: ITrpcContext;
};
