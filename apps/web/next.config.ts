import path from "node:path";
import { fileURLToPath } from "node:url";

import type { NextConfig } from "next";

const dirname = path.dirname(fileURLToPath(import.meta.url));

const nextConfig: NextConfig = {
  reactStrictMode: true,
  // Workspace packages ship TS/TSX source and are compiled by Next.
  transpilePackages: ["@bachu/ui", "@bachu/types", "@bachu/shared", "@bachu/prompts"],
  // Pin the monorepo root for output file tracing (avoids picking up stray
  // lockfiles elsewhere on the machine).
  outputFileTracingRoot: path.join(dirname, "../.."),
  eslint: {
    // CI runs lint as a separate, explicit step (see .github/workflows/ci.yml).
    ignoreDuringBuilds: true,
  },
};

export default nextConfig;
