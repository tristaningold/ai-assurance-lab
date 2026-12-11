# Proposed information security management system scope

The fictional service organization manages information security risks arising from the design, development, release, operation and support of its manufacturing-model service. This proposed ISMS covers personnel, development workstations, source control, deployment mechanisms, customer data handling, training-permission administration, model release, job monitoring, incident response and supplier oversight. A real scope decision would name the legal entity, operating sites, accountable managers and applicable customer obligations.

| Activity and proposed owner | Interface or dependency | Why include it |
| --- | --- | --- |
| Engineering and release management · engineering lead | Developer workstations, Git repository, deployment credentials and model approval records | Changes can alter ownership checks, include restricted training material or promote an unauthorized model. |
| Service operations and incident response · operations lead | Runtime host, job orchestration, storage, monitoring, backup and deletion processes | Operators handle customer inputs, can access results and need credible evidence when workers terminate. |
| Contract intake and data governance · data steward | Customer agreements, permission records and training manifests | Permission changes must reach training selection before data is reused. |
| Supplier oversight · supplier risk lead | Proposed Google environment, identity configuration, assurance reports and incident notices | The vendor depends on provider infrastructure and configures controls above it. |
| Customer support and administration · support lead | Customer identity, approved support access and escalation channels | A person able to read an export or alter a customer's access affects the boundary. |

**Locations and environments.** The exercised environment is one local development host, a source repository and synthetic runtime files. The proposed production ISMS would identify vendor-controlled development, training and production environments, remote personnel and approved storage regions. Their inventories and physical locations require confirmation. Organizational interfaces include customer onboarding, procurement, contracts and personnel access changes.

**Exclusions.** A customer's factory operations and independent research without customer data or release privileges sit outside this proposed ISMS. Include the interfaces through which the customer supplies data and sets permissions. Reopen the scope decision if research gains dataset access, or if its developers can promote models or change release tooling.

**Evidence required to operate the ISMS.** Management would approve the scope, maintain a risk register and treatment plan, assign control owners, review supplier and access evidence, investigate exceptions and review performance. The [gap register](../assurance/gaps.md) names the next artifacts to request. The lab demonstrates software behavior; certification and organizational operating effectiveness have not been assessed. [ISO/IEC 27001 overview](https://www.iso.org/standard/27001)

**Proposed interface change.** Add AWS supplier oversight, regional transfer review, cross-account access administration, diagnostic retention and deletion verification to the ISMS boundary when the diagnostics path is approved. The data-governance owner controls the pseudonym mapping and use decision; platform and operations own the exporter, account, access and incident processes. Retain the proposal as an unevaluated change until the accountable owners provide evidence. [Change under review](../changes/second-cloud.md)
