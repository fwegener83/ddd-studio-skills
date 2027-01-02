#!/usr/bin/env python3
"""Print a Vertical Slice from DDD Studio in a form that is short enough to read.

Usage: slice_digest.py [--short] <file>

<file> holds the answer of get_vertical_slice, either the JSON itself or the
list of text blocks that Claude Code saves when an answer is too long.
Nothing is interpreted: ids are replaced by names, schemas are written on one
line. Left out are the variables, parts, key and ref of the gaps, and the feature
of a scenario. Every other top-level key of the answer is printed,
also one this script does not know; "none" means that the key has no content. The fingerprint comes last;
mark_vertical_slice takes its digest.

--short is for the further slices of an aggregate or boundary whose first slice you
have read whole. It leaves out what they share: the state, the events, and the gaps about how
events change the state. Read the slice whole before you build it.
"""
import json
import sys

SHARED = ("formatVersion", "aggregate", "boundary", "events", "evidenceScenarios", "evidenceCommands",
          "valueObjects", "domainServices", "externalSystems", "fingerprint")
SHARED_GAPS = ("evolve", "event-stream")
LAST = ("scenarios", "gaps", "approval", "implementation", "fingerprint")


def load(path):
    with open(path, encoding="utf-8") as file:
        data = json.load(file)
    if isinstance(data, list):
        data = json.loads("".join(block.get("text", "") for block in data))
    if not isinstance(data, dict) or "anchor" not in data:
        sys.exit("This is not an answer of get_vertical_slice: it has no anchor.")
    return data


def collect_names(value, names):
    if isinstance(value, dict):
        if isinstance(value.get("id"), str) and isinstance(value.get("name"), str):
            names[value["id"]] = value["name"]
        for child in value.values():
            collect_names(child, names)
    elif isinstance(value, list):
        for child in value:
            collect_names(child, names)


def is_schema(value):
    if not isinstance(value, dict):
        return False
    return (value.get("kind") == "record" and isinstance(value.get("fields"), list)
            or value.get("kind") == "list" and "of" in value)


def type_of(value):
    if is_schema(value) and value["kind"] == "list":
        return f"list of {type_of(value['of'])}"
    if is_schema(value):
        return "{" + ", ".join(field_of(field) for field in value["fields"]) + "}"
    if isinstance(value, dict) and value.get("kind") == "primitive":
        return str(value.get("type"))
    return json.dumps(value, ensure_ascii=False)


def field_of(field):
    known = {"id", "name", "type", "required"}
    rest = {key: value for key, value in field.items() if key not in known and value is not None}
    text = f"{field.get('name')}{'' if field.get('required') else '?'}: {type_of(field.get('type'))}"
    return text + (f" {json.dumps(rest, ensure_ascii=False)}" if rest else "")


def readable(value, names):
    """The same value with names for ids and one line for each schema."""
    if is_schema(value):
        return type_of(value)
    if isinstance(value, dict):
        result = {}
        for key, child in value.items():
            if key == "id" and isinstance(value.get("name"), str):
                continue
            result[key] = readable(child, names)
        return result
    if isinstance(value, list):
        return [readable(child, names) for child in value]
    if isinstance(value, str):
        return names.get(value, value)
    return value


def show(value, indent=0):
    pad = "  " * indent
    if isinstance(value, dict):
        for key, child in value.items():
            if isinstance(child, (dict, list)) and child and len(json.dumps(child, ensure_ascii=False)) > 100:
                print(f"{pad}{key}:")
                show(child, indent + 1)
            else:
                print(f"{pad}{key}: {plain(child)}")
    elif isinstance(value, list):
        for child in value:
            if isinstance(child, (dict, list)) and len(json.dumps(child, ensure_ascii=False)) > 160:
                print(f"{pad}-")
                show(child, indent + 1)
            else:
                print(f"{pad}- {plain(child)}")
    else:
        print(f"{pad}{plain(value)}")


def plain(value):
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)


def show_scenarios(scenarios, names):
    for entry in scenarios:
        scenario = readable(entry.get("scenario"), names)
        source = entry.get("source") or {}
        place = "".join(f", {key} {source[key]}" for key in ("sliceId", "pointId") if source.get(key))
        origin = f"derived from a flow{place}" if source else "written"
        print(f"\n### {scenario.pop('name', '?')} ({origin})")
        order = ("description", "given", "when", "then")
        show({key: scenario[key] for key in order if scenario.get(key)})
        show({key: child for key, child in scenario.items() if key not in order})


def show_approval(approval, scenarios):
    """The answer names a scenario derived from a flow by its step, a written one only by an id."""
    by_step = {}
    for entry in scenarios:
        source = entry.get("source") or {}
        for key in ("sliceId", "pointId"):
            if source.get(key):
                test = f"/{source['test']}" if source.get("test") else ""
                by_step[f"derived:{source[key]}{test}"] = entry["scenario"].get("name")
    print(f"buildable: {plain(approval.get('buildable'))}")
    for item in approval.get("gwtScenarios", []):
        print(f"- {item.get('state')}: {by_step.get(item.get('key'), item.get('key'))}")


def show_gaps(gaps, names):
    for gap in gaps:
        print(f"\n### {gap.get('label')} [{gap.get('kind')}]")
        if not gap.get("prose"):
            print("says: nothing")
        for text in gap.get("prose", []):
            print(f"says: {text.get('text')}")
        shown_by = [item.get("scenario") for item in gap.get("evidence", [])]
        if shown_by:
            print(f"shown by: {', '.join(map(str, shown_by))}")
        for pair in gap.get("suggestion", []):
            source = pair.get("source")
            origin = "?" if not source else ".".join(
                str(names.get(part, part)) for part in source.values() if isinstance(part, str))
            print(f"same name: {names.get(pair.get('targetFieldId'), pair.get('targetFieldId'))} <- {origin}")


def main():
    arguments = sys.argv[1:]
    short = "--short" in arguments
    if short:
        arguments.remove("--short")
    if len(arguments) != 1:
        sys.exit(__doc__)
    data = load(arguments[0])
    names = {}
    collect_names(data, names)

    anchor = data["anchor"]
    print(f"# {anchor.get('name')} ({anchor.get('kind')})")
    print(f"anchorId: {anchor.get('id')}")
    for key, value in data.items():
        if key == "anchor" or key in LAST or short and key in SHARED:
            continue
        print(f"\n## {key}")
        if value in ([], {}, None):
            print("none")
            continue
        show(readable(value, names))
    print("\n## scenarios")
    show_scenarios(data.get("scenarios", []), names)
    print("\n## gaps: what the model leaves to you")
    show_gaps([gap for gap in data.get("gaps", []) if not short or gap.get("kind") not in SHARED_GAPS], names)
    if data.get("approval"):
        print("\n## approval")
        show_approval(data["approval"], data.get("scenarios", []))
    if data.get("implementation"):
        print("\n## implementation")
        show(readable(data["implementation"], names))
    if short:
        left_out = ", ".join(key for key in data if key in SHARED)
        print(f"\nLeft out: {left_out}, gaps of kind {', '.join(SHARED_GAPS)}. Read the slice without --short before you build it.")
        return
    print("\n## fingerprint; mark_vertical_slice takes its digest")
    print(json.dumps(data.get("fingerprint"), ensure_ascii=False))


if __name__ == "__main__":
    main()
