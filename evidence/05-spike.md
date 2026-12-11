# Reconstruct Alpha’s request after worker shutdown

The same synthetic request ran once in a quiet batch and again in a burst of 20 jobs with four temporary worker slots. The burst deliberately failed this request during processing. The writer then exited normally. Separate reader processes opened the two run directories and selected the request by its ID.

**Request** `6942f665-7a1c-49e6-818a-12d71e3844d3` · **Customer** Alpha · **Model** `mock-v1`

| Batch | Job | Worker | Outcome |
| --- | --- | --- | --- |
| Quiet (1 job) | e303c4c8-ee8a-445c-a330-f2be5ee82165 | worker_0 | Succeeded |
| Spike (20 jobs) | 8c301b27-19a1-437a-ae20-6aea3becad3f | worker_1 | Failed. The other 19 succeeded. |

The fresh reader found these events for the spike job on December 11, 2026. Times are UTC.

| Time recorded | Event | Worker | Reported reason |
| --- | --- | --- | --- |
| 05:12:49.069649 | queued | Unassigned | |
| 05:12:49.073168 | running | worker_1 | |
| 05:12:49.074025 | failed | worker_1 | injected_processing_failure |

As a comparison inside the same spike, request `8db90a3f-c547-4aaf-9b40-f3ef8ad4e604` completed on worker_0 at 05:12:49.072230 UTC. The injected failure explains this specific job. The experiment does not attribute the failure to traffic volume or simulate a machine losing power.

## Repeat the lookup

From the repository root in the Python environment, run `python -m lab.demo spike`. After that command exits, copy its printed spike lookup command into the terminal. Each new run produces fresh IDs. Raw runtime files are local. This note preserves a synthetic trace for readers.

**Verification.** The full local suite reported 31 passes. The batch tests cover job counts, per-request event order, failed and successful lookups in separate processes, and omission of prompts, source text and generated output from the journal. See [the tests](../tests/test_jobs.py).
