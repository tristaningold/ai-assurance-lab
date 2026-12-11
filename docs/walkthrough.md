# A three-minute architecture walkthrough

**0:00–0:30 · State the promise.** A fictional vendor operates an IDE and model service for manufacturers. Customers send prompts and files. The local demo uses synthetic inputs and a mock model. The promise I would start with is that a customer can retrieve its own answer through the service and the vendor can reuse a file for training only when it has permission for that purpose.

**0:30–1:30 · Draw the boundary.** Follow a request into the handler, the file catalog, the mock model and the result store. The answer contains the source text, so the result store is another place customer information can be read. A second path leads from a file grant into training selection and candidate release. Include the operator who can change a grant, the developer who changes the code and the reviewer who approves a version. During a burst, workers come and go. Evidence needs to identify their workload, customer and model after they stop. Point to the [diagram](architecture.md).

**1:30–2:30 · Demonstrate one decision.** Run `python -m lab.demo eligibility`. Alpha receives its blue-spacer answer. Find that same file ID in the training decisions: restricted. A comparison file with an active grant is eligible. Then open [the mock release trace](../evidence/04-lineage.md). Follow the eligible file into a candidate, the initial serving denial, the version-specific approval and the result naming that version. Show one row in the [control matrix](assurance/control-matrix.csv).

**2:30–3:00 · Explain what remains open.** The CLI supplies a customer label, local files determine grants and local records stand in for approvals. I would ask who establishes customer identity, who can modify those files or deployment code, and what contract controls each data use. Those answers could bring an identity provider, research group or deployment platform into scope.

## Rehearse independently

1. Follow the README's fresh-checkout commands and demonstrate one successful and one denied operation.
2. Close the diagram. Take ten minutes to draw the boundary from memory. Then compare your drawing with the [actual local paths](architecture.md) and identify one omission.
3. Name the three missing facts most likely to change your boundary. For each, name the owner and one artifact you would request.
4. Speak the walkthrough aloud in three minutes. Record your actual time and which decision was hardest to explain in your own private notes.

These are learner exercises. The recorded software runs establish application behavior; the learner's timed performance is self-assessed.
