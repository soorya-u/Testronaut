import { healthzSchema } from "../schemas/public";
import z from "zod";

export type THealthz = z.infer<typeof healthzSchema>;
