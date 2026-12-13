---
id: w09-03-structured-outputs
title: "Structured outputs with Pydantic"
week: 9
order: 3
minutes: 55
objectives:
  - explain why parsing free text is fragile and structured output isn't
  - "define a schema with Pydantic: types, constraints, enums, optional fields"
  - add field and model validators that encode business rules
  - generate a JSON schema for an API's structured-output or tool-calling feature
  - implement the retry-on-validation-error loop that Instructor popularised
sources:
  - {id: instructor-learning-path, scope: "Getting started, response models, validation and retries"}
  - {id: instructor-concepts, scope: "Concepts: models, validation, retrying (optional)"}
verified: true
---
# Structured outputs with Pydantic

Most LLM features in real software don't want prose; they want a **record**: a category, some fields, a
list of items. The difference between a prototype and a product is usually that the prototype parses text
with regular expressions and the product validates a schema.

`pydantic` (version 2) is installed in your environment, so everything here runs offline. The API-specific
parts (`instructor`, `openai`) are described but not run: they need network access and an account.

## Why not parse free text?

```python
# fragile
text = response.split("Category:")[1].strip().split("\n")[0]
```

This breaks when the model adds "Sure! Here's the category:", uses a different case, wraps output in a
code fence, or answers in a sentence. Worse, it breaks *silently*: you get a wrong value, not an error.

Three levels of reliability:

1. **Ask for JSON in the prompt** and parse it. Better, still occasionally malformed.
2. **JSON mode / structured outputs** in the API: the provider constrains decoding to valid JSON, often to
   your exact schema (week 7's constrained decoding). Malformed JSON all but disappears, but an answer cut off at the token limit, or a refusal, can still
   fail to parse.
3. **Validate the parsed object against a schema** you control, and retry with the error when it fails.

Level 3 is the one you implement, and it works even when the provider offers nothing.

## A schema with Pydantic

```python
from typing import Literal, Optional
from pydantic import BaseModel, Field, ValidationError, field_validator, model_validator

class Ticket(BaseModel):
    category: Literal["billing", "bug", "howto", "other"]      # an enum: nothing else parses
    confidence: float = Field(ge=0.0, le=1.0)                   # range enforced
    order_number: Optional[str] = Field(default=None, pattern=r"^ORD-\d{6}$")

    @field_validator("category", mode="before")
    @classmethod
    def normalise(cls, v):                                      # accept "BUG " -> "bug"
        return v.lower().strip() if isinstance(v, str) else v

    @model_validator(mode="after")
    def billing_needs_order(self):                              # a cross-field business rule
        if self.category == "billing" and self.order_number is None:
            raise ValueError("billing tickets need an order_number")
        return self

Ticket.model_validate_json('{"category": "BUG ", "confidence": 0.9}')
# Ticket(category='bug', confidence=0.9, order_number=None)
```

What each part buys you:

- **`Literal` (or an `Enum`)** makes an invalid category a *parse error*, not a downstream surprise.
- **`Field(ge=, le=, pattern=)`** puts ranges and formats in one place, checked automatically.
- **`Optional` with a default** distinguishes "absent" from "wrong".
- **Validators** hold the rules that types can't express. `mode="before"` normalises raw input;
  `model_validator(mode="after")` sees the whole object.
- **Field names and docstrings are part of the prompt.** `order_number` tells the model far more than `num`.

A `ValidationError` reports every problem with its location and type, e.g.
`('confidence',) less_than_equal` or `('category',) literal_error`. Those messages are exactly what you
feed back to the model.

## The schema for the model

`Ticket.model_json_schema()` produces JSON Schema:

```json
{"properties": {"category": {"enum": ["billing", "bug", "howto", "other"], "type": "string"},
                "confidence": {"maximum": 1.0, "minimum": 0.0, "type": "number"}, ...},
 "required": ["category", "confidence"], "title": "Ticket"}
```

That's what you pass to a provider's structured-output or **tool-calling** parameter (tools are just
functions described by a JSON schema; week 10). One Pydantic class is then the single source of truth for
the prompt, the API constraint and your application's type.

## The retry loop (Instructor's core idea)

The library `instructor` patches an LLM client so you can pass `response_model=Ticket` and get a `Ticket`
back. Underneath it does something you can write yourself:

```python
def extract(call_model, prompt, model_cls, max_attempts=3):
    messages = prompt
    for attempt in range(max_attempts):
        raw = call_model(messages)                       # the string the model produced
        try:
            return model_cls.model_validate_json(raw)
        except ValidationError as e:
            messages = f"{messages}\n\nYour previous answer was invalid:\n{raw}\n\nErrors:\n{e}\n\nReturn corrected JSON only."
    raise ValueError(f"no valid output after {max_attempts} attempts")
```

The validation error is a precise, machine-generated critique, and models are good at fixing exactly what
it points at. The same mechanism is what enforces your *business* rules: a `model_validator` that rejects
an unsupported claim or a missing citation turns "please follow the rules" into something with teeth.

**Practical notes.** Cap attempts (2-3) and count them: a prompt that needs retries often is a prompt to
fix, not a loop to lengthen. Log the failures; they're your best prompt-improvement data. Keep schemas
small and flat, since deeply nested structures are harder for models and for you. And remember that a valid
schema doesn't mean a *correct* value: validation proves the shape, evaluation (week 11) proves the content.

## Summary

- Parsing free text fails silently; schemas fail loudly and precisely.
- Pydantic: `Literal`/enums for closed sets, `Field` for ranges and patterns, `Optional` for absence, validators for rules.
- `model_json_schema()` feeds provider structured-output and tool-calling features; one class, one source of truth.
- Retry on `ValidationError` with the error text appended: that's what Instructor does for you.
- Cap and log retries; valid ≠ correct.

**Read next:** the Instructor docs' getting-started, response-model and validation pages (offline in your library).
