export const origin = process.env.FRONTEND_URL ?? "http://localhost:3000";
export const port = +(process.env.PORT ?? 5050);
export const isProduction = process.env.NODE_ENV === "production";
