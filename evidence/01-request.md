# One request survives a fresh read

**Revision tested:** `fb9f46b` on `milestone-1`. Python 3.14.0, pytest 9.2.0. All sample data and identifiers below came from the local lab.

**Expected:** A request from Alpha returns a mock answer. Reopening local storage recovers the same result and the request that produced it.

**Observed:** With the project environment active, `python -m pytest -q` reported **1 passed**. The test checks the customer label, source text, model version, and saved link to the original request. Before implementing the handler, the same test failed because it received no result.

**Demo:** `python -m lab.demo request` printed:

```json
{
  "result_id": "6bd97c83-8146-4267-92fb-9ad292594e09",
  "request_id": "9449dd79-c938-4397-8063-cef200b1ba1f",
  "customer_id": "alpha",
  "model_version": "mock-v1",
  "output": "MOCK | Describe the sample part. | A blue spacer for a tabletop display."
}
```

The request record references `alpha-part-001`. The IDs above identify this particular run. Use the IDs from your own output when repeating it. See the [architecture diagram](../docs/architecture.md).

**Evidence limit:** The customer label came from the caller. Cross-customer access and authentication require separate evidence.
