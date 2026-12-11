# Training permission

The lab checks file ownership when serving Alpha’s request. It makes a separate decision about training reuse based on the file, customer, permission flag, referenced authorization and expiry. The demo uses a fixed evaluation time so the same fixtures stay reproducible.

In a real service, a designated contracts or data-governance owner would verify the applicable customer agreement or recorded consent, including its purpose and data scope. Authorized stewards would maintain versioned permission records, including revocations, with an audit trail. A production training job would need to enforce those records when assembling its inputs. The mock training run rechecks each file at run time and records its decision. The lab trusts the synthetic grant records and uses a mock model.
