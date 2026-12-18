---
id: w10-02-tool-use
title: "Tool use and function calling"
week: 10
order: 2
minutes: 50
objectives:
  - describe the tool-use loop and who executes what
  - define tools with JSON schemas generated from Pydantic models
  - validate arguments and return errors the model can act on
  - design tools a model can use correctly, and limit what they can do
  - decide when a tool beats retrieval or prompting
sources:
  - {id: anthropic-building-effective-agents, scope: "Building block: the augmented LLM; Appendix 2: prompt engineering your tools", page: 3}
  - {id: chip-agents, scope: "Tools: knowledge augmentation, capability extension, write actions", page: 4}
verified: true
---
# Tool use and function calling

An LLM on its own can only produce text. **Tools** let it act: look something up, run a calculation, call
your API, write a file. This is the building block under agents (lesson 3), MCP (lesson 4) and most
production LLM features.

## The loop

The crucial thing to understand: **the model never runs anything**. It emits a structured request, your
code executes it, and you hand the result back.

```text
1. You send: messages + a list of tool definitions (name, description, JSON schema)
2. Model replies with either final text  → done
                        or a tool call   → {"name": "get_weather", "input": {"city": "Manila"}}
3. You validate the arguments, run your function, and append the result as a tool-result message
4. Back to step 2, with the longer conversation
```

Two consequences. First, **every step is a round trip**, so a ten-step task means at least ten model
calls plus your execution time: latency and cost add up. (Many models can request several independent calls in one reply; run
those together and return all the results at once.) Second, **you decide what actually happens**: the model
requests `delete_account(id=...)`, and whether that runs is entirely your code's choice.

## Defining a tool

A tool is a function plus a schema. Pydantic (week 9) gives you the schema for free:

```python
from typing import Literal
from pydantic import BaseModel, Field

class WeatherArgs(BaseModel):
    city: str = Field(description="City name, e.g. 'Manila'")
    units: Literal["celsius", "fahrenheit"] = Field(default="celsius", description="Temperature unit")

TOOLS = [{
    "name": "get_weather",
    "description": "Current weather for a city. Use when the user asks about weather right now.",
    "input_schema": WeatherArgs.model_json_schema(),
}]
```

The exact wrapper differs per provider, but every one of them wants the same three things: a name, a
description, and a JSON Schema for the arguments.

**The description is a prompt.** It's the only thing telling the model when to reach for this tool. Say
what it does, when to use it, when *not* to, and what the arguments mean, with an example. Anthropic's
advice from building agents: spend the effort here that you'd spend on a prompt, because it is one.

More tool-design rules that pay off:

- **Few tools, clearly distinct.** Two tools with overlapping purposes produce coin-flip choices.
- **Natural formats.** Prefer the format the model writes most easily (absolute file paths over
  relative ones, ISO dates, plain identifiers) over whatever your internal API happens to use.
- **Make the wrong call hard.** Enums instead of free strings, required fields, obvious names
  (`order_number`, not `oid`).
- **Return compact, informative results.** A tool that dumps 50 KB of JSON burns the context budget
  (lesson 6); return the fields that matter.

## Validating and executing

Never pass model output into a system call unchecked. Validate against the schema, then run. Here the
registry maps each tool name to `{"fn": function, "description": text, "args_model": Pydantic model}`:

```python
from pydantic import ValidationError

def call_tool(registry, name, raw_args):
    entry = registry.get(name)
    if entry is None:
        return {"ok": False, "error": f"unknown tool {name!r}; available: {sorted(registry)}"}
    try:
        args = entry["args_model"].model_validate(raw_args)
    except ValidationError as e:
        return {"ok": False, "error": f"invalid arguments: {e}"}
    try:
        return {"ok": True, "result": entry["fn"](**args.model_dump())}
    except Exception as e:                      # a failing tool must not kill the loop
        return {"ok": False, "error": f"{type(e).__name__}: {e}"}
```

**Errors are feedback, not failures.** Return the error text to the model and it will usually correct
itself ("unknown tool", "city is required"). That's the same self-correction loop as week 9's structured
outputs. Cap the retries, and count them: a tool that constantly errors is a tool whose description or
schema needs work.

**Security** (week 9's injection lesson applies directly, because tool results and retrieved documents can
both carry instructions):

- least privilege: read-only credentials unless writing is the point; scope to the current user
- allow-lists for paths, domains, tables; never string-concatenate model output into SQL or a shell
- confirmation or a human check before anything irreversible (payments, deletion, sending mail)
- timeouts, rate limits, and a cap on the number of tool calls per request

## When a tool is the right answer

| Need | Tool? |
|---|---|
| Facts from your documents | retrieval (week 9), which is itself often exposed as a `search` tool |
| Live data (prices, status, a user's own records) | **yes**: an API call |
| Exact computation, counting, sorting | **yes**: a calculator or code execution beats the model doing arithmetic |
| Structured queries over a database | **yes**: let the model write SQL against a read-only replica, validated |
| Doing something in the world | **yes**, with confirmation |
| Rewording or summarising the text you already sent | no: that's just prompting |

## Summary

- The model requests a call; your code validates and executes it and returns the result; repeat until it answers.
- Each tool = name + description + JSON schema (generate it from a Pydantic model).
- The description is a prompt: say when to use and when not to; keep tools few, distinct and hard to misuse.
- Validate every argument; return errors as text the model can act on; cap retries and tool calls.
- Least privilege, allow-lists and human confirmation for irreversible actions.
- Reach for a tool for live data, exact computation, database queries and real actions.

**Read next:** Anthropic's "Building effective agents" (the augmented-LLM section and Appendix 2); Chip Huyen's agents post on tools.
