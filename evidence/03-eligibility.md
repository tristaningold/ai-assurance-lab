# Can Alpha get an answer while withholding training permission?

Alpha submitted file `alpha-part-001`, retrieved the saved answer, and received the description “A blue spacer for a tabletop display.” The test traced the answer to its input file and evaluated that same file for training. An explicit restriction and a missing grant each excluded it while retrieval succeeded.

Run `python -m lab.demo eligibility` from the project root to see the example. The eligibility rule used the following fictional records at midnight UTC on January 1, 2030.

| Alpha file | Permission | Observed training decision |
| --- | --- | --- |
| alpha-part-001 | Explicit restriction | Excluded |
| alpha-part-002 | Active grant for this file and customer | Eligible |
| alpha-part-003 | Expired grant | Excluded |
| alpha-part-004 | No record | Excluded |

At the revision that introduced this note, `python -m pytest -q` reported 20 passed. The paired inference and training case is `test_alpha_gets_answer_while_training_is_denied` in [the eligibility tests](../tests/test_eligibility.py).

A grant reference is a fictional input here. Checking that one exists does not verify contract terms. The lab evaluates eligibility without running a training job.
