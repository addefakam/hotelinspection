// Shared Neon SQL client. Imported by every /api function.
// Uses the HTTP fetch transport — no persistent connection, perfect for
// Vercel serverless. Requires env var DATABASE_URL (set in Vercel project).
import { neon } from "@neondatabase/serverless";

/**
 * Returns a sql tagged template function bound to DATABASE_URL.
 * Throws a clear error if DATABASE_URL is missing so /api/health can report it.
 */
export function getSql() {
  const url = process.env.DATABASE_URL;
  if (!url) {
    const err = new Error("DATABASE_URL is not set. Add it in Vercel → Project → Settings → Environment Variables.");
    err.code = "NO_DATABASE_URL";
    throw err;
  }
  return neon(url);
}

/** Standard JSON response helper with CORS + no-cache. */
export function json(res, body, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store",
      "Access-Control-Allow-Origin": "*",
    },
  });
}

/** Wrap an API handler with uniform error handling. */
export function withErrors(handler) {
  return async (req, ctx) => {
    try {
      return await handler(req, ctx);
    } catch (err) {
      const isConfig = err.code === "NO_DATABASE_URL";
      return json(
        { ok: false, error: err.message, config_error: isConfig },
        isConfig ? 503 : 500
      );
    }
  };
}
