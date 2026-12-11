# From Alpha’s green tile to a served mock model

Run `python -m lab.demo lineage` from the project root with the virtual environment active. Each run produces fresh IDs. The following IDs come from one local run.

| Step | Observed evidence |
| --- | --- |
| Select training data | At the fixture evaluation time of January 1, 2030 UTC, Alpha’s green tile (`alpha-part-002`) matched `fictional-record-2`. Only this file entered the run. The blue spacer was restricted, one grant was expired, and one file had no grant. |
| Create the candidate | Run `66ee5b38-ffe0-47eb-9566-be6b97ad50e2` produced `mock-51508bb9-a8a7-46fe-a246-7a00dda6adeb`. Its manifest records every input decision. |
| Try serving before approval | Alpha requested a description of the blue spacer using the candidate. The service raised “Model release approval required.” |
| Approve that version | The event recorded the version, the simulated reviewer `release-reviewer`, and a UTC timestamp. |
| Repeat the request | Result `9a5a9481-9bee-4590-98c4-73e40f0896d8` recorded that exact model version. The blue spacer was the inference input. The green tile was the training input. |

For your own run, start with the result ID printed by the demo. Read `runtime/results/<result_id>.json`, then use its model version to open `runtime/models/<version>.json` and `runtime/approvals/<version>.json`. The manifest contains the training run ID, file IDs and authorization references. The evaluation time is the fictional policy clock, while the approval timestamp records when the demo wrote the release event.

**Test evidence.** The [release tests](../tests/test_models.py) exercise the service before and after approval, inspect the stored result and event, and verify that a previously eligible file is excluded if its permission changes before training starts. The full local suite reported 26 passes.

The training run produces a record of model lineage and performs no numerical training. Approval is simulated with a supplied reviewer name. Production reviewer authentication and separation of duties remain open assurance questions.
