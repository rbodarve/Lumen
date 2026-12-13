---
id: w02-06-apis-for-data-and-ai
title: "APIs: getting data and AI answers from the web"
week: 2
order: 6
minutes: 45
objectives:
  - explain what a web API is, and read a request and its response
  - turn a JSON response into Python dictionaries and lists, and pick out values
  - keep an API key out of your code, and handle errors, rate limits and cost
  - describe a call to a language-model API as a request with messages and a response with text and token counts
sources:
  - {id: dlai-ai-python-beginners, scope: "Module 4: APIs to get data from the web; APIs to use AI models; Conclusion"}
  - {id: python-tutorial-312, scope: "Section 7.2.2 Saving structured data with json", page: 65}
verified: false
---
# APIs: getting data and AI answers from the web

An **API** (application programming interface) is a door into someone else's program. A web API is one you reach over the internet:
your code sends a **request** to a web address, and the service sends back a **response**, usually as JSON. The course uses one to
fetch the weather and another to talk to a language model. Both follow the same pattern.

(Lumen runs offline, so the exercises work on saved responses. The code below is what you would run on your own PC.)

## A request and its response

```python
import requests

response = requests.get(
    "https://api.example-weather.test/v1/current",
    params={"city": "Manila", "units": "metric"},
    timeout=10,
)
print(response.status_code)   # 200 means OK
data = response.json()        # the JSON body, as Python dictionaries and lists
```

`requests` is a third-party package (lesson 5). `params` adds `?city=Manila&units=metric` to the address for you. `timeout=10`
gives up after 10 seconds instead of waiting forever.

The **status code** says how it went:

| code | meaning | what to do |
|---|---|---|
| 200 | OK | use the data |
| 400 | bad request | your parameters are wrong |
| 401 / 403 | not allowed | missing or wrong API key |
| 404 | not found | wrong address, or unknown city |
| 429 | too many requests | wait, then retry more slowly |
| 500-599 | server error | the service has a problem; retry later |

`response.raise_for_status()` turns any 4xx or 5xx into an exception, so a failed call does not quietly continue with an error page.

## JSON is dictionaries and lists

A response body might look like this:

```json
{"city": "Manila",
 "current": {"temp_c": 31.4, "conditions": [{"description": "scattered clouds"}]}}
```

`response.json()` (or `json.loads(text)`) turns it into nested Python data, and you dig in one level at a time:

```python
temp = data["current"]["temp_c"]                         # 31.4
desc = data["current"]["conditions"][0]["description"]  # "scattered clouds"
```

Read the API's documentation for the shape, and use `.get()` for fields that may be missing.

## API keys

Most APIs need a **key**: a secret string that identifies you (and bills you). Treat it like a password:

- Never type it into your code or a notebook you share. Code gets copied, pushed to GitHub and pasted into chatbots, and leaked keys
  are found and abused within minutes.
- Keep it in an **environment variable**, or a `.env` file that is never committed, and read it at run time:

```python
import os
api_key = os.environ.get("WEATHER_API_KEY")
if not api_key:
    raise RuntimeError("Set WEATHER_API_KEY first")
```

The key usually travels in a request header, for example `headers={"Authorization": f"Bearer {api_key}"}`.

## Language-model APIs

A chatbot app and an LLM API run the same models. The API just lets your code ask. A request contains the model name, a list of
**messages** (each with a role such as `"user"` and its text), and options such as the maximum length of the answer. The response
contains the generated text and the number of **tokens** read and written, which is what you pay for.

```python
response = client.messages.create(            # e.g. Anthropic's Python SDK; OpenAI's looks similar
    model="<model name>",
    max_tokens=300,
    messages=[{"role": "user", "content": "Suggest a 3-day plan for Kyoto."}],
)
```

The course's `get_llm_response` helper hides a call like this one. Everything from this week still applies: build the prompt with an
f-string, loop over rows (test on a few first), parse and check the answer, keep the key in an environment variable, and handle
429 and 5xx errors with a pause and a retry.

## Where to go next

The course ends here, with Python on your own computer. Week 3 of this curriculum turns to the mathematics behind machine learning.
The AI/ML curriculum's week 9 and 10 return to model APIs in depth: structured outputs, tools and agents.

> **Takeaway:** a web API is a request to an address and a response with a status code and a JSON body. Check the status, dig into
> the JSON with keys and indexes, keep keys in environment variables, and treat a model API like any other: messages in, text and
> token counts out.
