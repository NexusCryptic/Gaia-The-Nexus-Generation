# 20-Target Roadmap

|Target|Primary|Depends on|Exit evidence|
|---|---|---|---|
|T01|architect|—|baseline inventory|
|T02|editor|T01|canonical docs spine|
|T03|architect|T01|role registry|
|T04|orchestrator|T03|private packets|
|T05|orchestrator|T03,T04|queue|
|T06|orchestrator|T05|router|
|T07|builder|T06|terminal spec|
|T08|security|T07|capability matrix|
|T09|security|T08|ledger schema|
|T10|reviewer|T02,T07,T08,T09|validation|
|T11|editor|T10|editorial synthesis|
|T12|reviewer|T10|risk report|
|T13|automation|T05,T10,T12|hourly workflow|
|T14|orchestrator|T06|handoff schema|
|T15|researcher|T11|evidence records|
|T16|researcher|T15|academic package|
|T17|release|T10,T12,T16|release gates|
|T18|builder|T09,T13|replay procedure|
|T19|builder|T13|metrics|
|T20|release|T17,T18,T19|public-readiness dossier|

Independent targets run concurrently; shared-file edits are serialized. Documentation is checked before implementation promotion.
