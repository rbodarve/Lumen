---
id: w56-02-guide4-frontend-tokens-routes-and-dead-ends
title: "Guide 4 frontend: where the token lives, why a refresh logs you out, and buttons with no backend"
week: 56
order: 2
minutes: 40
objectives:
  - explain the trade-off between keeping a token in sessionStorage and in an HttpOnly cookie, and what logout really does to a JWT
  - explain why the guide's App.js sends a logged-in user to the login page on every refresh, and fix it with a lazy state initialiser
  - check a frontend's API calls against the backend's routes and find the calls that can only fail
  - recognise dead code and copy-paste helpers in a guide and decide what to keep
sources:
  - {id: nu-ctinassl, scope: "Week 6/Guide 4 - Blog Web Application.pdf (frontend: AdminPost.js, AppNavbar.js and LogoutModal.js, BlogPost.js, commentSection.js, HomePage.js, Login.js, Register.js, SinglePostView.js; pages/admin AdminDashboard.js, AdminPostEdit.js, AdminPostList.js, CreatePostPage.js; App.js with UserWrapper and AdminWrapper; Postman steps: create admin, login, create post with Bearer token); Week 6/Reference_CTINASSL_FinalOutputFormat.pdf"}
verified: false
---
# Guide 4 frontend: where the token lives, why a refresh logs you out, and buttons with no backend

## Where the token lives

`Login.js` stores the token and the user object in `sessionStorage`; every protected call reads the token back and sends `Authorization: Bearer <token>`.

- **sessionStorage** lasts for the browser tab and is cleared when the tab closes. Any JavaScript running on the page can read it. If an attacker ever gets a script into the page (cross-site scripting, XSS), the token leaves with one line of code. React escapes text by default, so the blog's main XSS risk is low today. One `dangerouslySetInnerHTML` or a compromised npm package would change that.
- An **HttpOnly cookie** cannot be read by page scripts at all; the browser attaches it automatically. The price is protection against cross-site request forgery (CSRF): a `SameSite=Lax` or `Strict` cookie attribute plus, for older browsers, a CSRF token.

Either choice can be defended in the threat model (lesson 05); what cannot be defended is not knowing which one you made.

**Logout.** The navbar's logout removes the token from `sessionStorage` and navigates to `/login`. The token itself stays valid on the server for the rest of its 30 days (lesson 01): anyone who copied it can keep using it. JWTs cannot be revoked by forgetting them. Short expiry, or a token version stored on the user that logout increments, makes logout real.

## Every refresh logs you out

`App.js` starts with `const [currentUser, setCurrentUser] = useState(null)` and fills it from `sessionStorage` in a `useEffect`. Effects run **after** the first render. So on a page reload:

1. First render: `currentUser` is `null`. `UserWrapper` and `AdminWrapper` render `<Navigate to="/login" replace />`. The root route also redirects to `/login`.
2. The effect then reads the stored user and sets `currentUser`, but the URL is already `/login`.

A logged-in user who presses F5 on `/posts/123` or `/dashboard` lands on the login page, still holding a valid token. The fix is one line: read storage during the first render with a lazy initialiser.

```javascript
const [currentUser, setCurrentUser] = useState(() => {
  const saved = sessionStorage.getItem("user");
  return saved ? JSON.parse(saved) : null;
});
```

Exercise e1 models both versions. The general lesson: anything a route guard needs must be known before the first render, or the guard needs a "still loading" state.

## Buttons that can only fail

Compare what the frontend calls with what the backend defines:

| Frontend call | Backend route | Result |
|---|---|---|
| `GET /api/blog`, `GET /api/blog/:id` | defined (public) | works |
| `POST /api/blog` (CreatePostPage) | `protect, admin` | works for admins |
| `PUT /api/blog/:id` (AdminPostEdit) | **not defined** | 404 "Route not found" |
| `DELETE /api/blog/:id` (AdminPostList) | **not defined** | 404 "Route not found" |
| `GET /api/comments/:postId`, `POST /api/comments` | defined | works |
| `GET /api/users` (AdminDashboard) | `protect, admin` | works, with plaintext passwords |

The edit and delete buttons are in the UI and in the final-output screenshots, but the controller has only commented-out placeholders; the post list even carries a note that they "require the backend routes to be implemented". Both pages do check `response.ok`, so the user sees "Update failed: Route not found" instead of a false success. That is good error handling around a missing feature. When you implement the routes, protect them with `protect, admin` and validate the ID, as `getPostById` does. Exercise e2 automates this comparison.

## The admin account in the Postman steps

The guide ends with three Postman steps: create an admin account, log in, create a post with the token. Step 1 works only because the register route accepts `role` from the request body. The registration form no longer sends a role, but the API still accepts one. Hiding a field in the form while the API accepts it is exactly what a vulnerability scan or a curious user finds first. The guide treats it as a feature; your threat model should list it as the top risk (elevation of privilege).

## Dead code and copies

Signs the frontend grew by patching:

- `BlogPost.js` and `AdminPost.js` duplicate `SinglePostView.js` and `CreatePostPage.js`, and `App.js` imports neither. A remark left in `SinglePostView` ("check your CommentSection if the duplication continues") suggests comments once rendered twice.
- `getToken()` is defined separately in three admin pages; the API base URL `http://localhost:5000` is hard-coded in about a dozen places.
- `commentSection.js` defines two constants with the same URL, and still sends an `author` field that the server now ignores.
- `HomePage` and `SinglePostView` attach the token to public `GET` requests "conditionally". Harmless, but it sends a credential where none is needed.

Keep one `api.js` module with the base URL from an environment variable (`import.meta.env.VITE_API_URL` in Vite) and one `authHeader()` helper. Delete unused components; git keeps the history if you need them back.

## Summary

- sessionStorage is readable by any script on the page; HttpOnly cookies are not, but need CSRF protection.
- Logout that only deletes the stored token leaves the JWT valid until it expires.
- `useState(null)` filled by `useEffect` sends every refresh to `/login`; use a lazy initialiser.
- Edit and delete call routes that do not exist; the pages report the 404 honestly.
- The Postman "create admin" step relies on the register route accepting `role`: a vulnerability, not a feature.
