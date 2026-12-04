/** A complete-sentence excerpt, or a word-boundary excerpt with an ellipsis. */
export function metaDescription(copy: string, maxLength = 160): string {
  const normalized = copy.replace(/\s+/g, " ").trim();
  if (normalized.length <= maxLength) return normalized;
  const prefix = normalized.slice(0, maxLength - 1);
  const endings = [...prefix.matchAll(/[.!?](?=\s|$)/g)];
  const last = endings.at(-1);
  if (last?.index !== undefined) return prefix.slice(0, last.index + 1);
  const boundary = prefix.lastIndexOf(" ");
  return `${prefix.slice(0, boundary > 0 ? boundary : prefix.length).trimEnd()}…`;
}
