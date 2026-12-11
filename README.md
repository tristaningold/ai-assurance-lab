# AI Assurance Lab

Alpha, a fictional manufacturer, gives a vendor a source file to answer a question. The vendor promises to keep each customer's results private, honor file-level training permissions and serve only approved model versions.

## What I verified

Alpha received a saved answer based on its blue-spacer file. The training decision excluded that same file because its permission record explicitly restricted reuse. The inference result and training decision share a file ID, so a reviewer can check both decisions against the same input. [Processing and training evidence](evidence/03-eligibility.md)

| Follow one request | Inspect the corresponding test |
| --- | --- |
| A saved result points back to its request. | [Request persistence](tests/test_service.py#L8) |
| Beta cannot read Alpha's result. | [Cross-customer read denial](tests/test_service.py#L37) |
| Alpha receives an answer while training reuse is denied. | [Inference and training decisions](tests/test_eligibility.py#L47) |
| The service rejects a model candidate before approval. | [Model release gate](tests/test_models.py#L50) |
| The job history survives worker shutdown. | [Fresh-process trace lookup](tests/test_jobs.py#L90) |

Use the [architecture diagram](docs/architecture.md) to locate each decision, the [control matrix](docs/assurance/control-matrix.csv) to connect it to evidence, and the [three-minute walkthrough](docs/walkthrough.md) to practice explaining the result.

## What remains simulated or unverified

The Python lab uses synthetic data, caller-supplied customer identities, mock answers and local threads. Production authentication, staff access, contractual permission records and cloud-provider controls require separate evidence. The [Google Cloud evidence record](evidence/08-cloud-access.md) lists six live access checks awaiting an authorized project. The [second-cloud change proposal](https://github.com/tristaningold/ai-assurance-lab/pull/7) assesses a possible AWS diagnostics transfer. Deployment and learner rehearsals remain open.

## Try the first request

The local exercises use Python 3.12 or newer. The reference run used Python 3.14.0 and pytest 9.2.0. Start in a new directory with a POSIX shell. If you already have the repository, start at the virtual environment command in its root.

```sh
git clone --branch main https://github.com/tristaningold/ai-assurance-lab.git
cd ai-assurance-lab
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m lab.demo request
```

If the environment is already set up, start at the activation command. The demo submits Alpha’s file `alpha-part-001` and prints the saved answer. Each run gets fresh identifiers.

1. Open `runtime/results/<result_id>.json`, using the result ID printed by the demo.
2. Follow its `request_id` to `runtime/requests/<request_id>.json`. This contains the prompt and the input file ID.
3. Find that file ID in [the sample file catalog](fixtures/files.json) to see the source text and its listed owner.

## Compare customer access

From the same environment, run `python -m lab.demo isolation`. Alpha submits one request. Alpha and Beta then ask the service for the same result ID. The demo prints Alpha's answer and Beta's denial. A new run generates a fresh result ID.

Generated records live in the Git-ignored `runtime/` folder. See the [architecture diagram](docs/architecture.md) and [ownership test evidence](evidence/02-isolation.md).

## Check training reuse

Run `python -m lab.demo eligibility` with the environment active. Follow Alpha's first file through its saved answer and then find the same file in the training decisions. Compare it with the file that has an active training grant. [Milestone 3 evidence](evidence/03-eligibility.md)

## Trace a model release

Run `python -m lab.demo lineage` with the environment active. Follow the green tile from its fictional permission record into the mock run. Watch the service deny a request using the new version, then serve the same request after the reviewer approves it. [Milestone 4 evidence](evidence/04-lineage.md)

## Reconstruct a request after its worker stops

With the project environment active, run `python -m lab.demo spike`. The demo chooses one fictional Alpha request and uses it in two runs:

- **Quiet control.** One worker handles the chosen request by itself.
- **Spike.** A pool of four local threads handles twenty requests. The simulation interrupts the chosen request after a thread picks it up and before it processes the mock answer. The other jobs continue.

Each run writes to a separate folder beneath `runtime/batches/`. After both pools stop, copy the two **Lookup for chosen request** commands into the terminal. Each command starts a new Python process. Follow the same request ID across the two folders and compare its job ID, worker, recorded times, model version, and final status. The third command lets you inspect a successful request from the spike.

Each folder contains `events.jsonl`, with one lifecycle event per line, and `jobs/<job_id>.json`, with the final job snapshot. The event journal holds identifiers and status metadata. The mock service stores successful input and output payloads separately under `requests/` and `results/`.

[Observed quiet and spike traces](evidence/05-spike.md)

## Practice the assessment

Start with the [three-minute walkthrough](docs/walkthrough.md). Compare the [mock SOC 2 service description](docs/scope/soc2-system-description.md) with the [proposed ISO 27001 ISMS scope](docs/scope/isms-scope.md), then inspect the [control matrix](docs/assurance/control-matrix.csv) and [open evidence requests](docs/assurance/gaps.md).

For a clean run that preserves your earlier `runtime/` files, clone the current revision into a new folder and follow **Try the first request** there. Run the remaining scenarios in that same environment:

```sh
python -m lab.demo isolation
python -m lab.demo eligibility
python -m lab.demo lineage
python -m lab.demo spike
```

After the spike exits, run the three trace commands it prints.

## Prepare the cloud access exercise

The [Google Cloud exercise](docs/cloud-lab.md) defines two private buckets and three software identities. Its [evidence record](evidence/08-cloud-access.md) distinguishes the planned six reads from actual observations. The local Python demos run independently of cloud credentials.

## Review the second-cloud proposal

Review the proposed [AWS diagnostics transfer](docs/changes/second-cloud.md) and follow its effects on the service boundary, reader access and evidence requests.
