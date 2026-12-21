import { describe, expect, it } from "vitest";

describe("existing unit fixture", () => {
  it("is reported outside the E2E directory", () => {
    expect(true).toBe(true);
  });
});
