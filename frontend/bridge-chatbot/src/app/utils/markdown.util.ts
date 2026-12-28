export interface InlineSegment {
  text: string;
  bold?: boolean;
  code?: boolean;
}

export interface MarkdownBlock {
  type: 'paragraph' | 'list' | 'heading';
  segments?: InlineSegment[];
  items?: InlineSegment[][];
}

function parseInline(line: string): InlineSegment[] {
  const segments: InlineSegment[] = [];
  const pattern = /(\*\*[^*]+\*\*|`[^`]+`)/g;
  let lastIndex = 0;
  let match: RegExpExecArray | null;

  while ((match = pattern.exec(line)) !== null) {
    if (match.index > lastIndex) {
      segments.push({ text: line.slice(lastIndex, match.index) });
    }
    const token = match[0];
    if (token.startsWith('**') && token.endsWith('**')) {
      segments.push({ text: token.slice(2, -2), bold: true });
    } else if (token.startsWith('`') && token.endsWith('`')) {
      segments.push({ text: token.slice(1, -1), code: true });
    }
    lastIndex = pattern.lastIndex;
  }

  if (lastIndex < line.length) {
    segments.push({ text: line.slice(lastIndex) });
  }
  return segments.length ? segments : [{ text: line }];
}

/**
 * Safe Markdown parser returning structured blocks (no innerHTML / XSS risk).
 */
export function parseMarkdownBlocks(raw: string): MarkdownBlock[] {
  const text = (raw || '').replace(/\r\n/g, '\n').trim();
  if (!text) return [];

  const blocks: MarkdownBlock[] = [];
  const lines = text.split('\n');
  let listItems: InlineSegment[][] = [];

  const flushList = () => {
    if (listItems.length) {
      blocks.push({ type: 'list', items: listItems });
      listItems = [];
    }
  };

  for (const rawLine of lines) {
    const line = rawLine.trim();
    if (!line) {
      flushList();
      continue;
    }

    if (line.startsWith('#')) {
      flushList();
      blocks.push({
        type: 'heading',
        segments: parseInline(line.replace(/^#{1,4}\s*/, '')),
      });
      continue;
    }

    const bullet = line.match(/^([-*•]|\d+\.)\s+(.+)$/);
    if (bullet) {
      listItems.push(parseInline(bullet[2]));
      continue;
    }

    flushList();
    blocks.push({ type: 'paragraph', segments: parseInline(line) });
  }

  flushList();
  return blocks;
}
