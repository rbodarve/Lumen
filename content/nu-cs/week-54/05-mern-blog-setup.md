---
id: w54-05-mern-blog-setup
title: "The MERN blog lab: Node, React routes, an Express backend, and where it breaks"
week: 54
order: 5
minutes: 40
objectives:
  - describe how the React front end, the Express API and MongoDB talk to each other
  - trace a login request end to end and find the three places where the lab's front end disagrees with itself
  - explain why a client-side PrivateRoute is navigation, not security
  - keep secrets out of code and git, and judge the Atlas 0.0.0.0/0 shortcut
sources:
  - {id: nu-ctinassl, scope: "Week 4/1. node installation and Act 1.pdf (Node LTS and npm; create-react-app myblog; react-router-dom and Bootstrap; App.js with session helpers, Logout, PrivateRoute and routes; components AppNavbar, HomePage, About, Services, Contact, Login, Register, Dashboard, Footer); Week 4/2. Build and run the backend (Express + Mongoose).pdf (project structure, dependencies, scripts, backend/.env, Atlas network access 0.0.0.0/0 with a warning, server.js, userModel.js, authRoutes.js, start commands); Week 4/Self-Paced Activity 1 Web Application Development.pdf (MERN CRUD web app for a small business, screenshots of database and UI, five-criterion rubric scored 0-4)"}
verified: false
---
# The MERN blog lab: Node, React routes, an Express backend, and where it breaks

## The stack

MERN is MongoDB, Express, React and Node.js. The Information Assurance course builds a small blog with it, so that later activities have a real application to secure. Self-Paced Activity 1 then asks each student for a CRUD web app for a small business, scored on functionality, UI/UX, database integration, testing and documentation (0 to 4 each, 20 in total).

```text
  browser: React app (port 3000)            server: Node + Express (port 5000)        MongoDB Atlas
  ------------------------------            ----------------------------------        -------------
  Login.js  --POST /api/auth/login JSON-->  authRoutes.js  --User.findOne()-->        users collection
            <--200 {user} or 400 {msg}--                   <--document---------
  stores the user in browser storage
  React Router shows /home only if a user is stored
```

- **Node.js** runs JavaScript outside the browser; **npm** installs packages. The guide picks the LTS release, which is right for coursework. `node -v` and `npm -v` confirm the install.
- **React** builds the pages in the browser. **React Router** maps URL paths to components without reloading the page.
- **Express** receives HTTP requests and sends JSON back. **Mongoose** maps JavaScript objects to MongoDB documents and adds a schema.

## Tracing a login: three mismatches

Follow one login through the lab's code:

1. `Login.js` posts the email and password and, on success, runs `localStorage.setItem('user', ...)` and then `navigate('/dashboard')`.
2. `App.js` defines the dashboard at **`/home`**, wrapped in `PrivateRoute`. There is no `/dashboard` route, so the fallback route `*` sends the user to `/`.
3. `PrivateRoute` and `Dashboard.js` read **`sessionStorage`**, not `localStorage`. Even at `/home`, the stored login is not found, and the user is sent to `/login`.
4. `App.js` passes `onLogin={handleLogin}` to `Login`, but `Login` never calls it, so the navbar keeps showing "Login" and "Register".

So the lab's login succeeds on the server and has no visible effect in the browser. Guide 3 (lesson 06) later switches Login to `sessionStorage` and adds a `/dashboard` route, which fixes 1-3. The lesson for your own projects: **one name for each thing**. Choose one storage key in one place, a `session.js` module with `getUser()` and `setUser()`, and import it everywhere. A route path used in more than one file belongs in a constant too. Exercise e2 builds a route resolver that shows the `/dashboard` problem.

Two smaller problems:

- The navbar's collapse button uses Bootstrap's `data-bs-toggle`, which needs Bootstrap's JavaScript. The lab imports only the CSS (`bootstrap.min.css`), so on a narrow screen the menu never opens. Import `bootstrap/dist/js/bootstrap.bundle.min.js` too, or use React-Bootstrap.
- `create-react-app` was deprecated by the React team in February 2025. It still works, but new projects use a build tool such as Vite (`npm create vite@latest`).

## A PrivateRoute is not security

```javascript
function PrivateRoute({ children }) {
  if (!sessionStorage.getItem("user")) return <Navigate to="/login" replace />;
  return children;
}
```

This hides a page from users who are not logged in. It does not protect anything. The check runs in the user's own browser. Typing `sessionStorage.setItem("user", "x")` in the developer console passes it. Everything the browser receives, including the code of "hidden" pages, the user can read.

Real protection lives on the server: the server issues a proof of login (a signed token or a session cookie) and checks it on every request for protected data. The backend's `.env` already has a `JWT_SECRET`, but no code uses it; the login route returns the user object and nothing the server could later verify. Lesson 06 shows the consequences.

## Secrets and the .env file

The backend reads `PORT`, `MONGO_URI` (with the database user and password inside) and `JWT_SECRET` from `backend/.env` via `dotenv`. Good: the secrets are not in the code. Missing from the guide:

- **Add `.env` to `.gitignore` before the first commit.** A pushed `.env` gives anyone with access to the repository your database password, and it stays in the git history after you delete the file. If it happens, change the password in Atlas.
- **Commit a `.env.example`** with the key names and placeholder values, so teammates know what to fill in.
- **Replace the placeholders.** `JWT_SECRET=yourSecretKeyHere` copied unchanged is a secret everyone who read the guide knows. Generate a long random value (exercise e1 checks for leftovers).

The server prints `Loaded MONGO_URI = [OK]` rather than the URI itself. Keep it that way: logs are often shared when asking for help.

## Atlas network access 0.0.0.0/0

The guide opens the database to every IP address and warns that this is for short classroom labs only. That warning is right. With 0.0.0.0/0, the database password is the only barrier between the internet and your data. For your own projects: allow only your current IP (Atlas has an "Add current IP address" button), use a database user with access to this one database only, and remove the 0.0.0.0/0 entry when the lab ends.

## Summary

- React (browser) calls Express (server) with JSON; Express uses Mongoose to read and write MongoDB.
- The lab's login stores the user in localStorage, routes to /dashboard, and checks sessionStorage at /home: three mismatches. One module, one key, one path constant.
- A PrivateRoute only hides pages; protection must be checked by the server on each request.
- `.env` goes in `.gitignore`, with a `.env.example`; replace placeholder secrets.
- 0.0.0.0/0 leaves only the password; restrict IPs and database-user rights for anything beyond a lab.
