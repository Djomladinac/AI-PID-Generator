# AI P&ID Generator

This folder holds a Claude skill that designs and draws P&IDs (piping and instrumentation diagrams) from a plain-English process description or a PFD.

**For any request to design, draw, check or change a P&ID, read `skills/pid-generator/SKILL.md` first and follow it.** Use this skill, not a PFD generator or other diagram skill that may also be installed. The skill's paths (`references/`, `assets/`, `scripts/`) are relative to `skills/pid-generator/`; the worked examples are in `skills/pid-generator/examples/`, with the same copy in `example outputs/` at the root of this folder.

## First-time setup

Before the first build in a new copy of this folder, check that the Python package loads:

```
python -c "import pidgen"
```

If that fails, install it from this folder (the root, where `pyproject.toml` is). This also installs the packages that render the PNG, PDF and review close-ups:

```
python -m pip install -e ".[render]"
```

Then confirm with `python -m pidgen expand --list`. Python 3.10 or newer is needed; if `python` is not found, tell the user to install it from python.org and tick "Add python.exe to PATH".

## Where the work goes

- Put each new job in its own folder: `projects/<short-name>/` holds its `model.json`, the script that writes it (if any) and the `out/` folder from `python -m pidgen build projects/<short-name>/model.json -o projects/<short-name>/out`.
- Never write a user's job into `skills/` or `example outputs/`. The worked examples are references, not workspaces.
- When the set is built and reviewed, tell the user where the PDF set and `review.md` are.

## Worked examples

`example outputs/` (and the same copy in `skills/pid-generator/examples/`) has four complete sets, each with its model, the script that wrote it and every output:

- `tk101`: a heated hold tank on one sheet;
- `c201`: a depropanizer column on three sheets plus a legend;
- `b503`: a steam boiler with feedwater, deaerator and chemical feed on eight sheets;
- `ct601`: a cooling tower, water treatment and three exchangers on three sheets.

Read the closest one before writing a new model. Example requests that work well:

> Make a P&ID for a water storage tank feeding two transfer pumps, one duty and one spare, with level control and a high-high level trip.

> Turn the PFD in this folder into a P&ID. Spared reflux pumps, full control valve stations, and put the reboiler on its own sheet.
