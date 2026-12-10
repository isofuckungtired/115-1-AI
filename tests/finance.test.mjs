import test from "node:test";
import assert from "node:assert/strict";
import { simulate } from "../public/finance.mjs";
test("每月收支試算結餘與突發支出缺口", () => {
  assert.equal(simulate("budget", [30000, 18000, 7000, 0]).value, 5000);
  assert.equal(simulate("budget", [30000, 18000, 7000, 6000]).value, -1000);
});
test("兩種結果依機率加權，不把期望值當作單次結果", () => {
  const result = simulate("risk", [10000, 20, 50, -10]);
  assert.equal(result.value, 10500);
  assert.ok(Math.abs(result.expectedReturn - 5) < 1e-9);
  assert.deepEqual(result.outcomes.map((outcome) => outcome.amount), [12000, 9000]);
  assert.equal(simulate("risk", [10000, 20, 0, -10]).value, 9000);
});
test("單利、複利與零利率", () => {
  assert.deepEqual(
    simulate("compound", [10000, 5, 2]).points.at(-1),
    [11000, 11025],
  );
  assert.equal(simulate("compound", [10, 0, 10]).value, 10);
});
test("購買力、含息總報酬與權重", () => {
  assert.ok(Math.abs(simulate("inflation", [110, 10, 1]).value - 100) < 1e-9);
  assert.equal(simulate("return", [50, 47, 100, 2]).value, -100);
  assert.equal(simulate("allocation", [60, 10, -5]).value, 4);
});
test("拒絕非有限、越界或非整數年數", () => {
  for (const v of [NaN, -1, 2.3])
    assert.throws(() => simulate("compound", [100, 2, v]));
});
