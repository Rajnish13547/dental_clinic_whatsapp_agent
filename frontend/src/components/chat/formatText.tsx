// WhatsApp-style *bold* and _italic_, built as React elements so no HTML is ever injected.
import type { ReactNode } from "react";

const MARKED = /(\*(?=\S)[^*\n]*?\S\*|(?<![A-Za-z0-9])_(?=\S)[^_\n]*?\S_(?![A-Za-z0-9]))/g;

export function formatText(text: string): ReactNode[] {
  // With a capturing group, split() puts the marked pieces at the odd positions.
  return text.split(MARKED).map((part, index) => {
    if (index % 2 === 0) return part;
    const inner = formatText(part.slice(1, -1));
    return part.startsWith("*") ? <strong key={index}>{inner}</strong> : <em key={index}>{inner}</em>;
  });
}
