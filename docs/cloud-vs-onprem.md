# Cloud versus on-premises

## Recommendation

Use an **on-premises or private-cloud data plane by default**.

Keep sensitive manufacturing data, knowledge indexes, tools and traces inside the company network. The shared AI Factory services can run on-premises or in an approved cloud region.

The decision depends mainly on data classification and control requirements. Cost and GPU capacity come next.

## Simple comparison

| Area | Cloud | On-premises/private |
|---|---|---|
| Data control | Depends on contract and configuration | Controlled by the company |
| GPU capacity | Easy to scale | Requires planning |
| Operations | Provider handles more | Company owns the platform |
| Latency | Depends on the network | Can be low inside the factory |
| Cost | Variable usage costs | Higher fixed cost |

## When to use each option

### On-premises/private

Choose this when:

- manufacturing data must stay inside the company network;
- data residency or export rules apply;
- low latency to factory systems matters;
- the company needs direct control over models and audit data.

### Public cloud

Choose this when:

- the data is approved for external processing;
- GPU demand changes quickly;
- managed services reduce operational effort;
- only anonymous, synthetic or approved data leaves the company.

### Hybrid

Use protected on-premises data and tools with approved cloud model capacity. Keep the same agent interface, version, evidence format and security controls across environments.

## Interview answer

> “I would keep the sensitive data plane on-premises and allow cloud where policy, scale or operations make it useful. The agent remains portable because models, data tools and traces use defined interfaces.”
