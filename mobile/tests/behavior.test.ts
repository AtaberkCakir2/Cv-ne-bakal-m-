// Yoklama döngüsü, geçmiş sayfaları ve renk kontrastı.
import assert from "node:assert/strict";
import { describe, mock, test } from "node:test";

import { appendPage } from "../src/analysis/historyRules.ts";
import { startPolling } from "../src/analysis/poller.ts";
import { dark, light } from "../src/ui/colors.ts";

const settle = () => new Promise<void>((resolve) => setImmediate(resolve));

/** Yanıtı testin verdiği yoklama; `waiting` uçan istek sayısıdır. */
function fakePoll() {
  const pending: ((again: boolean) => void)[] = [];
  const state = { calls: 0 };
  const poll = () => {
    state.calls += 1;
    return new Promise<boolean>((resolve) => pending.push(resolve));
  };
  const answer = async (again: boolean) => {
    pending.shift()?.(again);
    await settle();
  };
  return { poll, answer, state, waiting: () => pending.length };
}

describe("analiz yoklaması", () => {
  test("istek sürerken arka plana gidip dönmek ikinci döngü başlatmaz", async () => {
    mock.timers.enable({ apis: ["setTimeout"] });
    try {
      const { poll, answer, state, waiting } = fakePoll();
      const polling = startPolling(poll, 3000);
      for (let i = 0; i < 3; i++) {
        polling.setForeground(false);
        polling.setForeground(true);
      }
      assert.equal(waiting(), 1);
      await answer(true);
      mock.timers.tick(3000);
      assert.equal(waiting(), 1);
      assert.equal(state.calls, 2);
      polling.stop();
    } finally {
      mock.timers.reset();
    }
  });

  test("arka planda durur, öne gelince hemen sürer, bitince tekrarlamaz", async () => {
    mock.timers.enable({ apis: ["setTimeout"] });
    try {
      const { poll, answer, state } = fakePoll();
      const polling = startPolling(poll, 3000);
      polling.setForeground(false);
      await answer(true);
      mock.timers.tick(60_000);
      assert.equal(state.calls, 1);
      polling.setForeground(true);
      assert.equal(state.calls, 2);
      await answer(false);
      polling.setForeground(false);
      polling.setForeground(true);
      mock.timers.tick(60_000);
      assert.equal(state.calls, 2);
    } finally {
      mock.timers.reset();
    }
  });

  test("ekran kapanınca yeni istek başlamaz", async () => {
    mock.timers.enable({ apis: ["setTimeout"] });
    try {
      const { poll, answer, state } = fakePoll();
      const polling = startPolling(poll, 3000);
      polling.stop();
      await answer(true);
      mock.timers.tick(60_000);
      polling.setForeground(false);
      polling.setForeground(true);
      assert.equal(state.calls, 1);
    } finally {
      mock.timers.reset();
    }
  });
});

test("geçmişte kayan kayıt iki kez eklenmez", () => {
  const item = (analysis_id: string) => ({ analysis_id });
  assert.deepEqual(appendPage([item("a"), item("b")], [item("b"), item("c")]), [item("a"), item("b"), item("c")]);
  assert.deepEqual(appendPage([], [item("a")]), [item("a")]);
});

describe("renk kontrastı (WCAG AA, metin 4,5:1)", () => {
  const luminance = (hex: string) =>
    [1, 3, 5]
      .map((i) => parseInt(hex.slice(i, i + 2), 16) / 255)
      .map((v) => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4))
      .reduce((sum, v, i) => sum + v * [0.2126, 0.7152, 0.0722][i], 0);
  const contrast = (a: string, b: string) => {
    const [hi, lo] = [luminance(a), luminance(b)].sort((x, y) => y - x);
    return (hi + 0.05) / (lo + 0.05);
  };

  for (const [theme, c] of Object.entries({ light, dark })) {
    test(theme, () => {
      const pairs: [keyof typeof c, keyof typeof c][] = [
        ["text", "bg"], ["text", "surface"], ["muted", "bg"], ["muted", "surface"], ["primary", "bg"], ["primary", "surface"],
        ["onPrimary", "primary"], ["error", "bg"], ["error", "surface"], ["error", "errorBg"], ["success", "successBg"],
        ["info", "infoBg"], ["warning", "warningBg"], ["warning", "surface"],
      ];
      for (const [fg, bg] of pairs) assert.ok(contrast(c[fg], c[bg]) >= 4.5, `${fg}/${bg}: ${contrast(c[fg], c[bg]).toFixed(2)}`);
    });
  }
});
