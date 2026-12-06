# Coding agent for Apache OFBiz

A coding agent for [Apache OFBiz](https://ofbiz.apache.org/) development.
It gives an AI coding agent the OFBiz knowledge it needs to write code that
fits the framework.

This is not an Apache Software Foundation project.
Apache OFBiz, OFBiz and Apache are trademarks of the Apache Software Foundation.

## What is inside

- `agents/ofbiz-developer.md` defines the OFBiz developer agent. It picks the
  right skill for each kind of work.
- `agents/ofbiz-business-analyst.md` defines the business analyst agent. It
  writes the business process story and checks each activity against OFBiz
  trunk as an overlap or a gap, before any design or code. It follows HEMP,
  the method by David E. Jones, who founded OFBiz.
- `agents/ofbiz-design-reviewer.md` defines a read-only design reviewer. It
  tries to prove each record a design names wrong, starting from trunk's own
  service for the same business activity.
- `agents/ofbiz-ui-designer.md` defines the UI designer agent. It writes a
  screen outline for each screen from the business process story: who opens
  the screen, their questions in order, and where the page answers them.
- `agents/ofbiz-architect.md` defines the system architect agent. It turns
  agreed requirements into a design. It writes data statements first and
  maps each one to trunk's data model, as the HEMP book teaches. A statement
  with no mapping is a flag for the Expert User, never a new entity.
- `agents/ofbiz-qa-technician.md` defines the QA technician agent. It derives
  tests from the business process story and checks each "done" claim against
  the records and logs. It never fixes anything.
- `hooks/model-routing-check.py` blocks a Workflow script whose `agent()`
  calls skip `route()`, and an Agent call with no model or a model the
  routing table does not allow. See `skills/model-routing`.
- `hooks/data-model-gate.py` blocks a design document without the sections
  "Data statements", "Flags for the Expert User" and "Data mapping", or with
  a data statement that has no mapping and no FLAG. It also blocks any edit
  that adds an entity, a field or an extend-entity, unless the project's
  `.claude/data-model-rulings.json` records the Expert User's ruling for it.
  Only the main session may write that file.
- `skills/` holds 44 skills, one per area of OFBiz: entities, services,
  screens, forms, data, ECAs, Groovy, Java, security, tests and more.
- `SKILLS_SUMMARY.md` lists every skill and what it covers.

## Where the content comes from

The skills come from the `ai-agent-skills` plugin in
[apache/ofbiz-plugins](https://github.com/apache/ofbiz-plugins/tree/trunk/ai-agent-skills),
copied at commit `010cd7e1319340e335002fb897231fc63b575c3f`.
We develop them further here. Improvements go back to the Apache OFBiz
community as pull requests to apache/ofbiz-plugins.

## Install in Claude Code

```bash
claude plugin marketplace add hotwaxsystems/coding-agent-for-ofbiz
claude plugin install coding-agent-for-ofbiz@coding-agent-for-ofbiz
```

Other agents can read the `skills/` folder directly. Copy or link it into the
skills folder your agent reads, such as `.agents/skills/`.

## Contributing

Open a pull request. Keep each change small and on one topic.
Do not add customer names, customer data or private project material.

## License

Apache License 2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
