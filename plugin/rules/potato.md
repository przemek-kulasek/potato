# potato

This project is built with the potato plugin (the `/potato:*` skills, the `potato:flow` workflow and the files in `specs/`).

- A problem caused by potato itself (a skill, the flow workflow, `potato-spectool`, a hook or a rule) is fixed in potato, not worked around in this project.
- potato's source is https://github.com/przemek-kulasek/potato (the owner's local clone is usually `~/Projects/potato`). Its `.claude/` folder is the source; `plugin/` is generated.
- To fix it: change `.claude/` in the potato repo, run `python3 scripts/build_plugin.py` and `python3 scripts/check.py`, bump `version` in `packaging/plugin.json` and rebuild, commit to `main` and push.
- Then update the installed plugin: `claude plugin marketplace update potato && claude plugin update potato@potato`. Running sessions and workflows keep the old copy until a new session starts.
- Run `/potato:setup` again in a client project to pick up new rule files; it never overwrites existing ones.
