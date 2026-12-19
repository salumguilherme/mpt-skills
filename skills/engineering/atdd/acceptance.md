# An Acceptance Test, Start to Finish

## The criterion

From a spec's `## Acceptance Criteria`, in the form `AC<n> (story <n>): Given, when, then`, with a literal expected result:

```
AC1 (story 2): Given a cart of 2 items at $40.00 each and the code SAVE10,
when the customer checks out, then the total is "72.00".
  Edge case: if the discount service is unavailable, the code is ignored
  and the total is "80.00".
```

## Its acceptance test

One test, its name beginning with the criterion id, the expected value copied from the criterion. The seam is `checkout`, the highest confirmed one that can observe the total.

```typescript
test("AC1: SAVE10 takes 10% off a cart of two $40.00 items", async () => {
  const cart = createCart();
  cart.add({ sku: "mug", price: "40.00" });
  cart.add({ sku: "mug", price: "40.00" });
  const result = await checkout(cart, { code: "SAVE10" });
  expect(result.total).toBe("72.00");
});
```

## Failing for the right reason

Run it before any code exists. `checkout` is the seam and the missing behaviour.

```
RIGHT   TypeError: checkout is not a function
RIGHT   Expected: "72.00"   Received: "80.00"      (checkout exists, the code is ignored)
WRONG   SyntaxError: Unexpected token in checkout.acceptance.test.ts
WRONG   Cannot find module './test-helpers/cart'   (a path the test got wrong)
WRONG   beforeAll hook timed out after 5000ms      (setup, not behaviour)
```

A wrong failure is fixed in the test and run again. The test is committed only once it fails for a right reason.

## An inner test

Before implementing the fallback, run this test and see it fail because the service error escapes. The comment names the behaviour and the reason, and the name does not begin with a criterion id.

```typescript
// Inner test: an unavailable discount service leaves the total unchanged (AC1's edge case).
// The acceptance test for AC1 can't reach it: the top seam can't make the discount service fail without a fake.
test("charges full price when the discount service is down", async () => {
  const cart = createCart();
  cart.add({ sku: "mug", price: "40.00" });
  cart.add({ sku: "mug", price: "40.00" });
  const result = await checkout(cart, { code: "SAVE10" }, { discounts: failingDiscounts() });
  expect(result.total).toBe("80.00");
});
```

Its expected value, "80.00", is the one AC1's edge case states: decided before the code ran, not read from its output.
