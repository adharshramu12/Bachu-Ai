/** Small display helpers shared by the research panel and department cards. */

/** Source-quality tier label: 1 = official/academic, 3 = community; 2 shows nothing. */
export function tierLabel(tier: number): string | null {
  if (tier === 1) return "Official";
  if (tier === 3) return "Community";
  return null;
}

/** Display name for the adapter that actually produced a source — never guessed from the URL. */
const KIND_LABEL: Record<string, string> = {
  web: "Web",
  wikipedia: "Wikipedia",
  arxiv: "arXiv",
  github: "GitHub",
  hackernews: "Hacker News",
};

export function kindLabel(kind: string): string {
  return KIND_LABEL[kind] ?? "Web";
}
