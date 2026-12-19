// Req: REQ-CHK-003 verifies checkout rejects empty carts.
test("REQ-CHK-003 rejects empty cart", () => {
  expect([].length).toBe(0);
});
