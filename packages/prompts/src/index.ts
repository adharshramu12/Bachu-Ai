/**
 * Prompt registry — PLACEHOLDER.
 *
 * This package intentionally ships empty in the foundation phase. It exists so
 * the AI orchestration phase (Prompt 3) has a typed, versioned home for prompt
 * templates without restructuring the monorepo.
 *
 * Planned shape (do NOT implement yet):
 *   - PromptTemplate: id, version, role, template string, input schema (zod)
 *   - promptRegistry: Record<string, PromptTemplate>
 *   - render(id, vars): string
 */

/** Minimal contract Prompt 3 will implement against. */
export interface PromptTemplate {
  /** Stable identifier, e.g. "mission.scope". */
  id: string;
  /** Semantic-ish version for cache-busting prompt changes. */
  version: string;
  /** The template body. Interpolation strategy decided in Prompt 3. */
  template: string;
}

/** Empty until Prompt 3 populates it. */
export const promptRegistry: Readonly<Record<string, PromptTemplate>> = Object.freeze({});
