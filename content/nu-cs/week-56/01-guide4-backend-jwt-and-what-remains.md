---
id: w56-01-guide4-backend-jwt-and-what-remains
title: "Guide 4 backend: JWT authentication, what it fixes, and what it leaves open"
week: 56
order: 1
minutes: 45
objectives:
  - explain how a signed JWT (HS256) is built and verified, and why its payload is readable by anyone
  - list what Guide 4 fixes from Guide 3 (server-side protect and admin middleware, comment author from the token)
  - chain the remaining weaknesses into an attack (known fallback secret, public user IDs, self-registered admins)
  - find the code that fails at startup or misbehaves (missing express-async-handler dependency, author from the body, unchecked post IDs)
sources:
  - {id: nu-ctinassl, scope: "Week 6/Guide 4 - Blog Web Application.pdf (install dependencies; backend folders; config/db.js; controllers auth, blogPost, comment, user; middleware/authMiddleware.js protect and admin; models blogPost, comment, user; routes auth, blog, comment, user; backend .env and package.json; server.js); Week 6/Reference_CTINASSL_FinalOutputFormat.pdf (screenshots of login, posts, comments, admin dashboard with plaintext passwords, post list, create post)"}
verified: false
---
# Guide 4 backend: JWT authentication, what it fixes, and what it leaves open

Guide 4 rebuilds the blog's backend into folders (config, controllers, middleware, models, routes) and adds **JSON Web Tokens (JWT)**. Several screens are labelled "INSECURE TEST MODE", and the admin dashboard warns that it shows plaintext passwords "for penetration testing". That is deliberate: this app is the target for the course's vulnerability assessment and secure-coding activities (lessons 04-06). So read this lesson as an attacker's survey of your own system. Each weakness here is something you will later find with a scanner, explain in a threat model, and fix.

## How the JWT works

At login the server builds a token and the browser sends it back on later requests in the header `Authorization: Bearer <token>`.

```text
 base64url(header) . base64url(payload) . base64url(HMAC-SHA256(secret, header + "." + payload))
 {"alg":"HS256","typ":"JWT"}   {"id":"...","role":"admin","iat":...,"exp":...}
```

- The **signature** is an HMAC (week 55, lesson 01) over the first two parts. Only someone who knows the secret can produce a valid one, and any change to the payload breaks it.
- The **payload is not encrypted**. base64url is an encoding, not a cipher: anyone holding the token can read the user ID and role. Never put secrets in a JWT.
- `jwt.verify` checks the signature and the expiry (`exp`). Guide 4 issues tokens valid for **30 days**.

## What Guide 4 fixes

Compared with Guide 3 (week 54, lesson 06), the server now decides:

- `protect` middleware verifies the token and **loads the user from the database** (`User.findById(decoded.id)`, without the password field). If the user was deleted, the request fails with 401.
- `admin` middleware checks `req.user.role` from that database record and returns 403 otherwise. Creating posts and listing users require both.
- Comments take the author from `req.user`, not from the request body. The impersonation hole of Guide 3 is closed for comments.
- CORS now allows only `http://localhost:3000`, and login returns the same message for a wrong email and a wrong password.

These are the right patterns. The rest of the lesson is about the gaps between them.

## The attack chain that remains

Three weaknesses, harmless-looking alone, combine:

1. **A known fallback secret.** Both `authController.js` and `authMiddleware.js` use `process.env.JWT_SECRET || "insecure-test-secret"`, and the guide's sample `.env` sets `JWT_SECRET=your-secret-key`. Whoever reads the guide knows both values. If either is in use, anyone can sign tokens the server accepts. This is not hypothetical: the guide's own Postman screenshot shows a login response with a token, and recomputing its HMAC shows it was signed with `your-secret-key`. The server that produced the guide ran on the placeholder. The same token's payload is readable too: an admin role, issued 11 December 2025, expiring exactly 30 days later.
2. **User IDs are public.** `GET /api/comments/:postId` needs no login and returns each comment's `user` field: the author's database ID. Admins who comment publish their IDs.
3. **The token's ID is trusted.** `protect` loads whichever user the token names.

Put together: read a post's comments, take an admin's ID, sign `{"id": <that ID>}` with the known secret, and call `GET /api/users`. The server answers with every account, and `getAllUsers` deliberately keeps the password field, which is stored in plain text. Exercise e1 builds and verifies such a token in Python.

Simpler still: **registration still accepts `role`** from the request body (`role: role || "user"`), exactly as in Guide 3. The reference screenshots of the final output show this in practice: the user table holds several admin accounts and passwords such as `123`.

Fixes, in order of value:

| Weakness | Fix |
|---|---|
| role from the register body | set `role: "user"` on the server; create admins by script |
| fallback and placeholder secret | no fallback: refuse to start if `JWT_SECRET` is missing; generate 32+ random bytes |
| plaintext passwords, returned by `/api/users` | bcrypt hash at register, compare at login; `.select("-password")` everywhere |
| 30-day tokens, no way to revoke | short expiry (15-60 minutes) plus re-login or refresh tokens; a token version on the user to revoke all |
| public user IDs | acceptable once secrets are secret, but return only the display name if the ID is not needed |

## Code that breaks or misbehaves

- **A dependency in the wrong folder.** `commentController.js` imports `express-async-handler`. The guide's first step installs it in `myblog/`, the front-end folder, not in `backend/`, and the backend `package.json` lists only cors, dotenv, express, jsonwebtoken and mongoose. It still works on the student's machine: Node searches `node_modules` in every parent folder, and `backend/` sits inside `myblog/`. Copy the backend anywhere else, or deploy it alone, and it stops at startup with a module-not-found error. Install it in `backend/` so `package.json` records it, or drop it (Express 5 forwards async errors itself). The `dev` script also uses `nodemon`, which is not listed.
- **Author from the body.** `createPost` reads `author` from `req.body`, so an admin can publish under any name. Use `req.user.username`.
- **Unchecked post IDs.** `createComment` never checks that `postId` is a valid ID of an existing post. An invalid ID makes Mongoose throw a cast error; with no error handler, Express's default handler answers with an HTML error page that includes the stack trace unless `NODE_ENV=production`. A valid but unknown ID creates a comment on a post that does not exist. `getPostById` shows the right pattern (`mongoose.Types.ObjectId.isValid`, then 404).
- **Error details.** Every 500 response includes `err.message`.
- **Stale options.** `useNewUrlParser` and `useUnifiedTopology` have done nothing since MongoDB driver 4; Mongoose 7 ignores them.
- **Shared credentials.** The sample `MONGO_URI` uses the user name and password `blog_admin:blog_admin`. A whole class copying one weak database password into one guide is the opposite of week 54, lesson 05's advice.
- **Missing routes.** The blog controller ends with commented-out placeholders for update and delete, but the admin pages call `PUT` and `DELETE /api/blog/:id`. Lesson 02 traces what the user sees.

## Summary

- A JWT is signed, not encrypted; the HMAC secret is the whole of its security.
- Guide 4 moves authorisation to the server: `protect` loads the user from the database, `admin` checks the stored role, comments use `req.user`.
- Still open: self-registered admins, a published fallback secret, plaintext passwords returned to admins, 30-day unrevocable tokens.
- Fragile setup and logic bugs: `express-async-handler` installed in the front-end folder, author from the body, unchecked post IDs, error details in responses.
