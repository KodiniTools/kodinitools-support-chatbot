import { readFileSync } from 'node:fs';
import { runInNewContext } from 'node:vm';
import { describe, expect, it } from 'vitest';

/** Lädt widget/kodini-chat.js ohne Browser und gibt window.KodiniChat zurück. */
function loadWidget() {
  const src = readFileSync(new URL('../widget/kodini-chat.js', import.meta.url), 'utf8');
  const window: Record<string, unknown> = {};
  runInNewContext(src, {
    window,
    customElements: { get: () => undefined, define: () => undefined },
    HTMLElement: class {
      tag = 'stub';
    },
    document: { currentScript: null },
  });
  return window.KodiniChat as {
    computeLift: (env: unknown) => number;
  };
}

type Box = { left: number; top: number; right: number; bottom: number };
type FakeEl = {
  nodeType: 1;
  pos: string;
  box: Box;
  parentElement: FakeEl | null;
  attrs: Record<string, string>;
  getAttribute: (k: string) => string | null;
  hasAttribute: (k: string) => boolean;
};

const VW = 1440;
const VH = 860;
const html = el('static', { left: 0, top: 0, right: VW, bottom: VH });
const body = el('static', { left: 0, top: 0, right: VW, bottom: VH }, html);

function el(
  pos: string,
  box: Box,
  parent: FakeEl | null = null,
  attrs: Record<string, string> = {},
): FakeEl {
  return {
    nodeType: 1,
    pos,
    box,
    parentElement: parent,
    attrs,
    getAttribute: (k) => attrs[k] ?? null,
    hasAttribute: (k) => k in attrs,
  };
}

/** Umgebung wie im Browser: hit() liefert die Elemente unter einem Punkt (oberstes zuerst). */
function env(els: FakeEl[], extra: FakeEl[] = [], size = { w: 174, h: 50 }) {
  return {
    doc: { documentElement: html, body },
    vw: VW,
    vh: VH,
    w: size.w,
    h: size.h,
    self: null,
    extra,
    style: (e: FakeEl) => ({ position: e.pos }),
    rect: (e: FakeEl) => ({
      ...e.box,
      width: e.box.right - e.box.left,
      height: e.box.bottom - e.box.top,
    }),
    hit: (x: number, y: number) => [
      ...els.filter(
        (e) => x >= e.box.left && x <= e.box.right && y >= e.box.top && y <= e.box.bottom,
      ),
      body,
      html,
    ],
  };
}

describe('Widget: Kollisionsvermeidung (computeLift)', () => {
  const { computeLift } = loadWidget();
  const bar = el('fixed', { left: 0, top: VH - 96, right: VW, bottom: VH }, body);

  it('bleibt unten, wenn nichts im Weg ist', () => {
    expect(computeLift(env([]))).toBe(0);
  });

  it('rückt über eine feste Leiste am unteren Rand (12 px Abstand)', () => {
    // Knopf-Unterkante = Oberkante Leiste − 12 → 96 + 12 − 20 = 88
    expect(computeLift(env([bar]))).toBe(88);
  });

  it('erkennt Leisten über ein Kind-Element (Knopf in der Leiste)', () => {
    const icon = el(
      'static',
      { left: VW - 60, top: VH - 50, right: VW - 20, bottom: VH - 10 },
      bar,
    );
    expect(computeLift(env([icon, bar]))).toBe(88);
  });

  it('weicht danach auch einem runden Knopf über der Leiste aus', () => {
    const help = el(
      'fixed',
      { left: VW - 76, top: VH - 172, right: VW - 24, bottom: VH - 120 },
      body,
    );
    // Oberkante 172 + 12 − 20 = 164
    expect(computeLift(env([bar, help]))).toBe(164);
  });

  it('beachtet klebende (sticky) Leisten', () => {
    const sticky = el('sticky', { left: 0, top: VH - 60, right: VW, bottom: VH }, body);
    expect(computeLift(env([sticky]))).toBe(52);
  });

  it('ignoriert vollflächige Ebenen, Live-Regionen und Leisten auf der anderen Seite', () => {
    const overlay = el('fixed', { left: 0, top: 0, right: VW, bottom: VH }, body);
    const toast = el(
      'fixed',
      { left: VW - 320, top: VH - 140, right: VW - 20, bottom: VH - 20 },
      body,
      {
        'aria-live': 'polite',
      },
    );
    const leftBar = el('fixed', { left: 0, top: VH - 80, right: 400, bottom: VH }, body);
    expect(computeLift(env([overlay, toast, leftBar]))).toBe(0);
  });

  it('nimmt mit data-avoid genannte Elemente auch ohne Treffer auf', () => {
    const custom = el('fixed', { left: VW - 300, top: VH - 70, right: VW, bottom: VH - 10 }, body);
    expect(computeLift(env([], [custom]))).toBe(62);
  });

  it('hebt höchstens um 60 % der Fensterhöhe an', () => {
    const tall = el('fixed', { left: 0, top: VH - 420, right: VW, bottom: VH }, body);
    const tower = el('fixed', { left: VW - 200, top: 10, right: VW, bottom: VH - 440 }, body);
    expect(computeLift(env([tall, tower]))).toBeLessThanOrEqual(Math.round(VH * 0.6));
  });
});
