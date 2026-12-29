---
id: w54-06-securing-the-blog-app
title: "Securing the blog app: trust nothing the browser sends"
week: 54
order: 6
minutes: 45
objectives:
  - find the mass-assignment flaw in the lab's register route and fix it with an allowlist
  - explain why role checks and comment authors must come from the server, not the request body
  - store passwords with a slow salted hash and compare them in constant time
  - spot guide code that cannot run as written (stub handlers, placeholder validation) and say what breaks
sources:
  - {id: nu-ctinassl, scope: "Week 4/Guide 3 Updating the Web Blog Application.pdf (user model with role; register and login routes with role from the request; blog model with comments and likes; blog routes; Register form with role select; admin dashboard and blog management pages; comment form; FIX and NOTE remarks); Week 4/2. Build and run the backend (Express + Mongoose).pdf (authRoutes.js login comparison, error responses, cors(), JWT_SECRET in .env)"}
verified: false
---
# Securing the blog app: trust nothing the browser sends

Guide 3 grows the lab blog into a small content system: users get a role ("user" or "admin"), admins manage posts, and readers comment and like. The features work in a demo. Read as an attacker would, the code trusts the browser for every decision that matters. This lesson goes through the flaws in order of damage and gives the fix for each. The rule behind all of them: **anything in a request can be typed by the user**, including JSON fields the form never shows.

## 1. Anyone can register as admin (mass assignment)

The register route reads `role` from the request body and uses it, defaulting to "user" only when it is missing. The Register form even offers an admin option. Removing the option from the form changes nothing: one request does it.

```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"a@b.c","password":"x","role":"admin"}'
```

This class of bug is called **mass assignment**: the server copies fields from the request into a database record without deciding which fields the client may set. The fix is an **allowlist**. Read only `email`, `password` and the display name, check their types, and set `role = "user"` in server code. Admins are created by a seed script or by an existing admin through a protected route. Exercise e2 builds this.

## 2. Admin pages are protected only in the browser

The admin dashboard and the blog-management page check `user.role === "admin"` on the user object in `sessionStorage`. As lesson 05 showed, that is a value the user can edit. Worse, the blog route that creates posts checks nothing, so anyone can call it directly. (Guide 3 has no edit or delete routes yet; when you add them, they need the same protection.)

The fix has two parts:

1. **Authenticate**: at login, the server issues a proof it can verify later. Either a JWT signed with `JWT_SECRET` (the key the lab defines but never uses), sent in the `Authorization` header, or a session ID in an `HttpOnly` cookie.
2. **Authorize on every protected route**: middleware reads the proof, loads the user from the database, and rejects the request with 401 (not logged in) or 403 (logged in but not an admin) before the handler runs.

```javascript
function requireAdmin(req, res, next) {
  if (!req.user) return res.status(401).json({ msg: "Login required" });
  if (req.user.role !== "admin") return res.status(403).json({ msg: "Forbidden" });
  next();
}
router.delete("/:id", authenticate, requireAdmin, deleteBlog);
```

The role comes from the database record of the verified user, never from the request. Keep the browser check too, but only to hide buttons the user cannot use.

## 3. Comment authors are whatever the client says

The comment form sends the author name in the body (the guide hard-codes `user: "testUser"`), and the server stores it. Anyone can post as anyone, including as an admin. Once requests are authenticated, the server sets `comment.user = req.user._id` and ignores any author field in the body. The same holds for likes: one like per user needs the server to know who the user is.

Displaying comments is safer than it looks. React escapes text in `{c.text}`, so a comment containing `<script>` shows as text. That protection ends if anyone renders comments with `dangerouslySetInnerHTML`.

## 4. Passwords stored in plain text

The user model stores the password as given, and login compares `user.password !== password`. Anyone who reads the database, or a backup of it, has every password, and users reuse passwords on other sites. Store a **slow, salted hash** instead:

- **salted**: a random value per user, stored with the hash, so equal passwords give different hashes and precomputed tables are useless;
- **slow**: an algorithm designed to cost time (bcrypt, scrypt, Argon2), so guessing billions of passwords is impractical. SHA-256 alone is too fast.

In Node, `bcrypt.hash(password, 12)` at register and `bcrypt.compare(password, user.passwordHash)` at login. Two related details: give the same message for "no such email" and "wrong password", and do not `trim()` passwords as Guide 3 does, because a space can be part of a password. Exercise e1 does this with Python's standard library.

## 5. The guide's code cannot run as written

Guide 3 tells students to copy the files exactly, but several are not complete code:

- The blog route handlers are placeholders: a comment saying the logic remains the same, and no body. A request to such a route never gets a response; the browser waits until it times out.
- The register route says its validation logic "remains the same" and then calls `password.trim()`. If the request has no password, that line throws, and the student sees a 500 error.
- "FIX:" and "NOTE:" remarks from the author's own debugging are still in the code.

Being able to tell runnable code from a sketch is part of the skill. Before copying, check that every handler ends by sending a response, and that every field is checked before it is used.

## 6. Smaller leaks

- **Error details**: 500 responses send `err.message` to the client, which can reveal database and file details. Log the error on the server; send a generic message.
- **CORS**: the week 4 backend calls `cors()` with no options, which lets pages on any site call the API. Guide 3 fixes this with `origin: "http://localhost:3000"`; keep an origin allowlist when you deploy, with your real front-end address.
- **Brute force**: nothing limits login attempts. A rate limiter (for example `express-rate-limit` on `/api/auth`) slows password guessing.
- **Query injection**: Mongoose accepts objects such as `{"$ne": null}` in a query field. Check that `email` and `password` are strings, or turn on `mongoose.set("sanitizeFilter", true)`.

## Summary

| Flaw in the lab | Fix |
|---|---|
| role read from the register body | allowlist fields; server sets role |
| admin checks in the browser only | server middleware: 401/403 on every protected route |
| comment author from the body | author = authenticated user |
| plain-text passwords, trimmed | bcrypt/scrypt/Argon2; compare in constant time; never trim |
| placeholder handlers | every handler validates input and sends a response |
| err.message, open CORS (week 4), no rate limit | generic errors, origin allowlist (Guide 3 adds one), rate limiter |
