import {describe, expect, it} from 'vitest';
import {LAYOUTS, REF_H, safeBox} from '../src/engine/layout';

// master safe zone (config/platforms/safe-zones.json)
const safe = safeBox({top: 230, bottom: 400, left: 64, right: 140} as never);

describe('layouts respect the master safe zone', () => {
  for (const [name, l] of Object.entries(LAYOUTS)) {
    it(name, () => {
      expect(l.chordY).toBeGreaterThanOrEqual(safe.top);
      expect(l.stageTop).toBeGreaterThan(l.chordY);
      expect(l.stageBottom).toBeLessThanOrEqual(safe.bottom);
      // two caption lines (~44 px each) must end above the watermark row (safe.bottom - 52)
      expect(l.captionY + 2 * 44).toBeLessThanOrEqual(safe.bottom - 52);
      if (l.quizVisible > 0) {
        // four answer rows of ~92 px
        expect(l.quizY + 4 * 92).toBeLessThanOrEqual(safe.bottom - 52);
        expect(l.quizY).toBeGreaterThan(l.stageBottom);
      }
    });
  }
  it('reference height', () => expect(REF_H).toBe(1920));
});
