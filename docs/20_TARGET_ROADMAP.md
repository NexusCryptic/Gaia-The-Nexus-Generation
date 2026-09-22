# 20-Target Roadmap

The targets are deliberately overlapping but independently verifiable.

| Target | Primary | Parallel inputs | Exit evidence |
|---|---|---|---|
| T01 | architect | repo state | baseline |
| T02 | editor | T01 | docs spine |
| T03 | architect | T01 | role registry |
| T04 | orchestrator | T03 | private packets |
| T05 | orchestrator | T03/T04 | queue |
| T06 | orchestrator | T05 | router |
| T07 | systems | T06 | terminal spec |
| T08 | security | T07 | capability matrix |
| T09 | security | T08 | ledger schema |
| T10 | reviewer | T02/T07/T08/T09 | validation |
| T11 | editor | all prior docs | editorial synthesis |
| T12 | reviewer | implementation diffs | risk report |
| T13 | automation | T05/T10/T12 | hourly workflow |
| T14 | orchestrator | T06 | handoff schema |
| T15 | researcher | T02/T11 | evidence records |
| T16 | researcher | T15 | academic package |
| T17 | release | T10/T12/T16 | release gates |
| T18 | resilience | T09/T13 | replay procedure |
| T19 | observability | T13 | metrics |
| T20 | release | all | public-readiness dossier |

## Cycle rule
At every cycle, documentation is evaluated first, implementation second, editorial reconstruction third, and release promotion last.
