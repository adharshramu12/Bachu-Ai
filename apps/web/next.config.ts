import path from "node:path";
import { fileURLToPath } from "node:url";

import type { NextConfig } from "next";

const dirname = path.dirname(fileURLToPath(import.meta.url));

// NEXT_EXPORT=1 produces a fully static `out/` bundle (no Node server) that the
// FastAPI backend serves directly — this is what the single-binary desktop app
// ships. The normal build (Netlify/Vercel SSR) is unchanged.
const isStaticExport = process.env.NEXT_EXPORT === "1";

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
  ...(isStaticExport
    ? { output: "export" as const, images: { unoptimized: true }, trailingSlash: true }
    : {}),
};

export default nextConfig;
