# Role-family search keywords

Used by `greenhouse-assistant search --family NAME`. `NAME` must be a subdirectory
of the resume root (`role_family_build`); the keywords here are that family's
search query. One row per family: `| family | keywords |`. Family name matches the
directory name (underscore or space both fine). No row = `--family` refuses to
run (no guessing). Without `--family`, `search` uses "Software Engineer".

| family | keywords |
| --- | --- |
| software engineer | Software Engineer |
| data_platform | Data Platform Engineer |
| applied_ai_eval_platform | Applied AI Engineer |
| backend_engineer | Backend Engineer |
| data_engineer | Data Engineer |
| distributed_systems | Distributed Systems Engineer |
| full_stack_engineer | Full Stack Engineer |
| infrastructure | Infrastructure Engineer |
| reliability_engineer | Site Reliability Engineer |
