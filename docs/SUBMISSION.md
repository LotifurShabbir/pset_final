# Submission instructions

Source: statement Section 15 (Deliverables and submission procedure), read with the Part II note that the complete build is R1-R17 on scenarios A-R. The organisers' rulebook governs conduct and evaluation.

## Four required deliverables

1. Runnable application implementing R1-R17, with persistent demo data and the scenarios available (A-H in `fixtures/`, I-R in `fixtures/advanced/` and `fixtures/agentic/`).
2. Dedicated GitHub repository with source, dependency information, and meaningful commits made during the competition.
3. README explaining setup, configuration, startup commands, demo roles, data reset/seed steps, AI approach, external dependencies, attribution and known limitations.
4. On-site demonstration of the core workflow and technical explanation at the scheduled reviews.

Architecture diagrams, automated tests, and recorded backup demonstrations are helpful but do not replace the working application and live explanation. Part II (Section 19) does require an architecture test, contract tests, five ADRs and a C4 context and container diagram.

The preliminary round's three-page proposal and five-minute video requirements do not apply to this final submission.

## Procedure

- Provide the repository URL to the assigned judging panel at the checkpoint review.
- By code freeze, the completed source and runnable application must be available at the team's workstation, with the final commit hash identified to the judges.
- There is no separate upload portal.
- Judges may request access to a private repository. Public visibility is not required, but the source must be accessible when requested.
- Do not commit credentials. Provide a configuration example with placeholder values (see `starter/config/` and `.env.example`).
- Running the frozen application and entering demo records are part of the demonstration. Modifying source code, prompts, models, or other implementation artifacts after freeze is further development and is prohibited.

Work in your own team repository. Copy `fixtures/` (or regenerate it with `tools/make_fixtures.py`) into it. Do not open pull requests against this challenge repository.

## Final readiness check

- [ ] A teammate can follow the README and start the application
- [ ] R1-R17 are visible in the demo and the AI contribution is explainable
- [ ] Scenarios A-H, the corrected readings and I-R can be reproduced
- [ ] Incidents, budgets and history survive refresh and restart
- [ ] The repository is accessible and the frozen commit is identifiable
- [ ] Every member can explain their contribution

Any official clarification or change to submission arrangements is communicated equally to all affected teams through the organisers.
