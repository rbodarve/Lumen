---
id: w10-04-mcp
title: "MCP: connecting tools and data"
week: 10
order: 4
minutes: 55
objectives:
  - explain the problem MCP solves and its host / client / server architecture
  - distinguish tools, resources and prompts, and who controls each
  - read and write the JSON-RPC messages that make up the protocol
  - choose between stdio and HTTP transports
  - apply the consent and least-privilege rules that MCP assumes
sources:
  - {id: mcp-docs, scope: "Introduction; architecture; understanding MCP servers (tools, resources, prompts); transports", page: 1}
  - {id: mcp-python-sdk, scope: "Server quickstart (read the structure; running it needs the SDK, which isn't installed offline)", page: 1}
verified: true
---
# MCP: connecting tools and data

Lesson 2 gave one application its own tools. **Model Context Protocol (MCP)** makes tools and data
*portable*: any MCP-speaking application can use any MCP server, without either side knowing about the
other in advance.

## The problem it solves

Without a protocol, connecting *M* applications to *N* data sources or tools means writing *M × N*
integrations: your chat app needs custom code for Postgres, GitHub, your internal API; so does the next
app. With a shared protocol it becomes *M + N*: each application speaks MCP once, each system exposes MCP
once. The documentation's own analogy: MCP is **a USB-C port for AI applications**, a standardised way to
connect them to external systems, in the same spirit as device drivers or the language server protocol.

## Architecture

```text
┌──────────────────────── MCP host (the AI application) ───────────────────────┐
│   conversation, model calls, and one MCP client per connected server         │
│      │ MCP client ──stdio──▶ filesystem server (local subprocess)            │
│      │ MCP client ──HTTP───▶ company wiki server (remote)                    │
└──────────────────────────────────────────────────────────────────────────────┘
```

- **Host**: the application you use (a desktop assistant, an IDE, your own agent).
- **Client**: the connector inside the host; one per server, handling that connection.
- **Server**: a program exposing capabilities. It might wrap a database, an API, a folder of files, or
  your own internal service.

Servers are usually small. A useful one can be fifty lines: it declares what it offers and answers calls.

## Three kinds of capability, three controllers

MCP's docs are precise about *who decides* to use each, which is the part people skip:

| Feature | What it is | Controlled by |
|---|---|---|
| **Tools** | functions with typed inputs that *do* things (search flights, send a message, write a row) | **the model** — it decides when to call them |
| **Resources** | read-only data the application can fetch (file contents, a schema, documentation) | **the application** — it decides what to put in context |
| **Prompts** | parameterised templates for common tasks ("plan a vacation", "summarise my meetings") | **the user** — explicitly invoked, e.g. from a menu |

The same data can be offered either way. Use a resource when the application or the user should choose it
("attach this file"), and a tool when the model should look it up on demand, such as a search. What never belongs
in a resource is an *action*: it would happen without anyone deciding to run it.

## The wire protocol

MCP messages are **JSON-RPC 2.0**. Every request carries `jsonrpc`, an `id`, a `method` and `params`; the
reply carries the same `id` and either `result` or `error`. The examples follow protocol version **2026-07-28**.

```json
→ {"jsonrpc": "2.0", "id": 1, "method": "tools/list"}
← {"jsonrpc": "2.0", "id": 1, "result": {"resultType": "complete", "tools": [
     {"name": "get_weather",
      "description": "Current weather for a city.",
      "inputSchema": {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]}}]}}

→ {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
   "params": {"name": "get_weather", "arguments": {"city": "Manila"}}}
← {"jsonrpc": "2.0", "id": 2, "result": {"resultType": "complete",
   "content": [{"type": "text", "text": "31°C, humid"}]}}
```

Two things are left out here to keep the examples short. Every real request also carries a `_meta` field in its
`params`, and list results carry two caching hints (`ttlMs` and `cacheScope`):

```json
"_meta": {"io.modelcontextprotocol/protocolVersion": "2026-07-28",
          "io.modelcontextprotocol/clientInfo": {"name": "my-app", "version": "1.0.0"},
          "io.modelcontextprotocol/clientCapabilities": {}}
```

That makes the protocol **stateless**: each request says which version it speaks and what the client can do, so the
server needs no memory of earlier requests. A client that first wants to know what a server supports sends
`server/discover`, which every server must answer with its versions and capabilities.

**Older servers.** Up to version 2025-11-25, a connection started with an `initialize` handshake that stated the
version and capabilities once. You'll still meet it in existing servers and tutorials.

A message with **no `id`** is a *notification*: it gets no reply.

**Two kinds of error, and the difference matters:**

- **Protocol errors** use the JSON-RPC `error` field with a code: `-32601` method not found, `-32602`
  invalid params, `-32700` parse error. These say "this request was malformed".
- **Tool errors** come back as a normal `result` with `"isError": true` and the message in the content.
  That's deliberate: the *model* should see "the city was not found" as feedback it can act on (lesson 2),
  rather than the host swallowing it as a protocol failure.

Those are exactly the tool definitions and results from lesson 2, given a standard envelope.

## Transports

- **stdio**: the host starts the server as a subprocess and they exchange JSON lines over stdin/stdout.
  Simple, fast, no network. But there's no sandbox either: the server runs with *your* user rights, so it can read
  and change whatever you can. This is how local servers (filesystem, git, a local database) normally run.
- **HTTP**: for remote servers, with normal HTTP authentication and infrastructure around it.

Same messages either way; only the pipe differs.

## Consent, least privilege, and trust

MCP's design assumes the host asks the user before consequential things happen, and that's a
responsibility you inherit when you build either side:

- **Tools are model-controlled**, so the host should show what will run and get consent for anything
  destructive, exactly as in lesson 2.
- **A server you connect is code you trust.** It can read what it's given access to; scope its credentials
  and its filesystem to the minimum.
- **Server output is untrusted text.** A tool result or a resource can contain a prompt injection
  (week 9), so it must never be treated as instructions, and any action it suggests goes through the same
  validation and confirmation as everything else.

## Summary

- MCP turns M×N bespoke integrations into M+N: hosts speak it once, servers expose it once.
- Host (application) → client (one per server) → server (capabilities).
- Tools are model-controlled, resources application-controlled, prompts user-controlled.
- Messages are JSON-RPC 2.0: `server/discover`, `tools/list`, `tools/call`; no `id` means a notification.
- Since version 2026-07-28 MCP is stateless: version and capabilities travel in every request's `_meta`. Older servers start with an `initialize` handshake.
- Protocol errors use the `error` field; tool failures come back as results with `isError` so the model can react.
- stdio for local subprocesses, HTTP for remote; consent and least privilege are part of the design, and server output is untrusted.

**Read next:** the MCP documentation's introduction, architecture and server concepts (offline in your library); skim the Python SDK's server quickstart for the shape of a real implementation.
