import "dotenv/config";
import { serve } from "@hono/node-server";

import { app } from "@/app";
import { port } from "@/config/env";

const { fetch } = app;

serve({ fetch, port }, ({ port }) =>
  console.log(`Server is running on http://localhost:${port}`)
);
