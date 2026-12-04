// Note-label collision layout: labels keep their order, keep a minimum vertical gap, and
// stay as close as possible to their dot (symmetric relaxation). Leader lines are drawn when
// a label had to move away from its dot.

export type LabelIn = {id: string; y: number};
export type LabelOut = {id: string; y: number; dotY: number; displaced: boolean};

export const layoutLabels = (labels: LabelIn[], minGap: number, top: number, bottom: number): LabelOut[] => {
  const items = [...labels].sort((a, b) => a.y - b.y).map((l) => ({...l, pos: l.y}));
  for (let iter = 0; iter < 60; iter++) {
    let moved = false;
    for (let i = 1; i < items.length; i++) {
      const overlap = minGap - (items[i].pos - items[i - 1].pos);
      if (overlap > 0.01) {
        items[i - 1].pos -= overlap / 2;
        items[i].pos += overlap / 2;
        moved = true;
      }
    }
    for (const it of items) it.pos = Math.min(bottom, Math.max(top, it.pos));
    if (!moved) break;
  }
  // final pass guarantees the gap even after clamping
  for (let i = 1; i < items.length; i++) {
    if (items[i].pos - items[i - 1].pos < minGap) items[i].pos = items[i - 1].pos + minGap;
  }
  return items.map((it) => ({id: it.id, y: it.pos, dotY: it.y, displaced: Math.abs(it.pos - it.y) > 3}));
};
