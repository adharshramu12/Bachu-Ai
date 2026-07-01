/**
 * Typed client environment — resilient by design.
 *
 * Next.js statically inlines `NEXT_PUBLIC_*` vars, so each is referenced by its
 * literal name. We normalize the API URL (add scheme, strip trailing slash) and
 * NEVER throw at module load — a misconfigured env must not blank-screen the app;
 * instead the UI degrades and surfaces a "backend not connected" state.
 */

// 127.0.0.1, not "localhost": browsers resolve "localhost" to IPv6 (::1) first,
// but uvicorn binds IPv4 only, so "localhost:8000" fails to connect by default.
const DEFAULT_API = "http://127.0.0.1:8000";

function normalizeUrl(raw: string | undefined, fallback: string): string {
  const value = (raw ?? "").trim();
  if (!value) return fallback;
  // Allow values pasted without a scheme (e.g. "bachu-api.onrender.com").
  const withScheme = /^https?:\/\//i.test(value) ? value : `https://${value}`;
  try {
    const url = new URL(withScheme);
    return url.toString().replace(/\/$/, "");
  } catch {
    return fallback;
  }
}

export const env = {
  NEXT_PUBLIC_API_BASE_URL: normalizeUrl(process.env.NEXT_PUBLIC_API_BASE_URL, DEFAULT_API),
  NEXT_PUBLIC_SUPABASE_URL: (process.env.NEXT_PUBLIC_SUPABASE_URL ?? "").trim(),
  NEXT_PUBLIC_SUPABASE_ANON_KEY: (process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY ?? "").trim(),
} as const;

/** True only when a non-default API base URL has been configured. */
export const isApiConfigured = env.NEXT_PUBLIC_API_BASE_URL !== DEFAULT_API;
