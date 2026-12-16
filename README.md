# Demo Repo
This repository was created using Python.
# StudyAI
## AI-Powered Personalized Learning and Assessment Platform

StudyAI is a web-based study companion that helps learners turn their study material into structured revision content and practice activities. A learner can upload or paste study material, generate an AI summary, create flashcards, take an AI-generated quiz, review performance, and request a seven-day study schedule.

This README describes the **integrated `main` branch** of the project: its purpose, architecture, source layout, setup, configuration, API surface, deployment arrangement, and practical maintenance notes.

---

## 1. Project at a glance

| Area | Implementation |
|---|---|
| Frontend | React with Vite |
| Routing | React Router |
| Frontend API requests | Axios |
| Authentication | Firebase Authentication |
| Frontend database SDK | Firebase Web SDK / Firestore initialization |
| Backend | Python Flask |
| Cross-origin requests | Flask-CORS |
| AI generation | Groq API |
| Configured AI model | `openai/gpt-oss-120b` |
| Document reading | PyPDF2 for PDF; python-docx for DOCX |
| Persistent storage | Cloud Firestore when initialized |
| Local fallback storage | `backend/local_db.json` |
| Charts | Chart.js and react-chartjs-2 |
| Markdown rendering | react-markdown |
| Frontend hosting | Vercel |
| Backend hosting | Render (deployment used by the project) |

### Main capabilities

- Register and sign in using Firebase Authentication.
- Protect application pages and backend API operations with Firebase ID tokens.
- Upload PDF, DOCX, and TXT study material, or submit pasted text.
- Generate a structured Markdown summary.
- Generate flashcards with questions, answers, topics, and difficulty labels.
- Generate quizzes in MCQ, true/false, and short-answer formats.
- Submit quiz answers and record quiz results.
- Generate a seven-day study schedule that can prioritize weak topics and an exam date.
- View saved material, quiz history, average score, weak topics, and topic progress on the dashboard.
- View and manage profile information.
- Delete the authenticated account and associated StudyAI records through the backend account-deletion endpoint.

---

## 2. Repository structure

The project is organized into separate frontend and backend applications.

```text
StudyAI/
├── frontend/
│   ├── public/
│   │   ├── favicon.svg
│   │   └── icons.svg
│   ├── src/
│   │   ├── assets/
│   │   ├── components/
│   │   │   ├── MainLayout.jsx
│   │   │   ├── ProfileMenu.jsx
│   │   │   └── Sidebar.jsx
│   │   ├── context/
│   │   │   └── AppContext.jsx
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx
│   │   │   ├── Flashcards.jsx
│   │   │   ├── Home.jsx
│   │   │   ├── login.jsx
│   │   │   ├── Profile.jsx
│   │   │   ├── Quiz.jsx
│   │   │   ├── Schedule.jsx
│   │   │   ├── signup.jsx
│   │   │   ├── Summary.jsx
│   │   │   └── Upload.jsx
│   │   ├── utils/
│   │   │   └── api.js
│   │   ├── App.css
│   │   ├── App.jsx
│   │   ├── firebase.js
│   │   ├── index.css
│   │   └── main.jsx
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json
│   ├── vercel.json
│   └── vite.config.js
│
└── backend/
    ├── app.py
    ├── firebase_service.py
    ├── groq_service.py
    ├── requirements.txt
    └── test_groq.py
```

### Important frontend files

| File | Responsibility |
|---|---|
| `src/main.jsx` | Creates the React root, enables BrowserRouter, and wraps the app in AppProvider. |
| `src/App.jsx` | Declares public login/signup routes, protected learning routes, and the shared layout. |
| `src/context/AppContext.jsx` | Holds authenticated-user state and shared materials, summaries, flashcards, quiz, progress, and weak-topic state. |
| `src/firebase.js` | Initializes the Firebase client, Authentication, and Firestore SDK. |
| `src/utils/api.js` | Creates the Axios API client and attaches the signed-in user's Firebase ID token to requests. |
| `src/components/MainLayout.jsx` | Provides the shared layout around protected pages. |
| `src/components/Sidebar.jsx` | Provides the main navigation. |
| `src/components/ProfileMenu.jsx` | Provides profile-related navigation/actions. |
| `src/pages/Upload.jsx` | Study material upload/pasted-text interface. |
| `src/pages/Summary.jsx` | Summary generation and display interface. |
| `src/pages/Flashcards.jsx` | Flashcard review interface. |
| `src/pages/Quiz.jsx` | Quiz interaction and submission interface. |
| `src/pages/Schedule.jsx` | Study schedule interface. |
| `src/pages/Dashboard.jsx` | Progress and performance overview. |
| `src/pages/Profile.jsx` | User profile interface. |
| `src/pages/login.jsx`, `signup.jsx` | Authentication screens. |

### Important backend files

| File | Responsibility |
|---|---|
| `app.py` | Flask application, authentication middleware, file extraction, API routes, validation, and response handling. |
| `groq_service.py` | Calls Groq and builds prompts for summaries, flashcards, quizzes, and schedules; validates/parses generated JSON where required. |
| `firebase_service.py` | Initializes Firestore when service credentials are available and provides JSON-file fallback storage. |
| `requirements.txt` | Python dependency list supplied with the backend. |
| `test_groq.py` | Small Groq connectivity test; it is not a complete automated test suite. |

---

## 3. System architecture

```text
Learner
  |
  v
React + Vite frontend
  |
  +--> Firebase Authentication
  |       |
  |       +--> User signs in / signs up
  |       +--> Frontend obtains Firebase ID token
  |
  +--> Axios API client
          |
          | HTTPS request + Authorization: Bearer <Firebase ID token>
          v
      Flask backend
          |
          +--> Verify Firebase ID token
          |
          +--> Extract PDF / DOCX / TXT text
          |
          +--> Groq service
          |       +--> Summary
          |       +--> Flashcards
          |       +--> Quiz
          |       +--> Seven-day schedule
          |
          +--> Firebase service
                  +--> Cloud Firestore, when initialized
                  +--> Local JSON fallback
```

### Request and authentication flow

1. A learner signs in through Firebase Authentication.
2. The frontend listens for Firebase authentication state changes.
3. The API client obtains the current user's Firebase ID token.
4. Axios attaches the token as a Bearer token in the `Authorization` header.
5. Flask's `require_auth` middleware verifies the token using Firebase Admin.
6. The verified Firebase UID is stored on Flask's request context as `g.user_id`.
7. Protected operations use that UID when reading, saving, or deleting user-owned records.
8. The frontend refreshes saved materials, flashcards, and progress after authentication.

### AI generation flow

1. The frontend sends a request to the relevant Flask endpoint.
2. The backend retrieves the requested material and verifies ownership.
3. The backend calls the relevant function in `groq_service.py`.
4. The Groq service sends a prompt to the configured model.
5. The result is checked or parsed as required.
6. The backend saves the generated result and returns a JSON response.
7. The frontend updates the page and shared application state.

---

## 4. Frontend application

### Technology and libraries

The frontend uses the following dependencies declared in `frontend/package.json`:

- React and React DOM for the component-based interface.
- Vite for development and production builds.
- React Router DOM for client-side navigation.
- Axios for backend HTTP requests.
- Firebase for authentication and Firestore client initialization.
- Chart.js and react-chartjs-2 for charts.
- react-markdown for rendering Markdown content.

### Routes

The routes defined in `frontend/src/App.jsx` are:

| Route | Page | Access |
|---|---|---|
| `/login` | Login | Public when signed out |
| `/signup` | Signup | Public when signed out |
| `/` | Home | Authenticated |
| `/upload` | Upload | Authenticated |
| `/summary` | Summary | Authenticated |
| `/flashcards` | Flashcards | Authenticated |
| `/quiz` | Quiz | Authenticated |
| `/schedule` | Schedule | Authenticated |
| `/dashboard` | Dashboard | Authenticated |
| `/profile` | Profile | Authenticated |

`ProtectedRoute` waits for Firebase authentication to finish loading and redirects signed-out users to `/login`. `PublicRoute` redirects signed-in users to `/dashboard`.

### Shared application state

`AppContext.jsx` shares the current user, user ID, selected material, saved materials, summary, flashcards, flashcard sets, quiz, progress, weak topics, loading state, and error state across the React application.

The context listens for Firebase authentication changes. When a user is authenticated, it requests saved progress and flashcards from the backend. When the user signs out, user-specific in-memory state is cleared.

---

## 5. Backend application

### Flask configuration

The Flask application is defined in `backend/app.py`.

- CORS is enabled through Flask-CORS for frontend/backend communication.
- Environment variables are loaded through python-dotenv.
- Maximum request content length is configured as **20 MB**.
- The local development server runs on port **5000** when `app.py` is executed directly.
- Protected routes use Firebase token verification.

### Supported study-material formats

The upload endpoint accepts:

- PDF (`.pdf`) — text extracted with PyPDF2.
- Word document (`.docx`) — paragraph text extracted with python-docx.
- Plain text (`.txt`) — decoded as UTF-8, ignoring invalid byte sequences.
- Pasted text — submitted as text rather than an uploaded file.

The backend requires a subject and checks that extracted or pasted content contains at least 10 non-whitespace characters.

### AI service behavior

The supplied `groq_service.py`:

- Reads `GROQ_API_KEY` from the environment.
- Configures the Groq model as `openai/gpt-oss-120b`.
- Uses a system instruction identifying the assistant as an educational AI assistant.
- Uses temperature `0.5` and `max_tokens=4000`.
- Truncates study material to 4,000 characters before building generation prompts.
- Includes JSON extraction and structure checks for flashcards, quizzes, and schedules.

The service requests:
- A Markdown summary with overview, key concepts, definitions, principles, and revision points.
- Ten flashcards by default, with ID, front, back, topic, and difficulty.
- Ten quiz questions by default, supporting `mcq`, `true_false`, and `short_answer`.
- A seven-day schedule with daily focus, goal, tip, and task list.

The generated result depends on the supplied material and the external Groq service. AI-generated content should be reviewed for correctness before relying on it for examinations.

---

## 6. Backend API reference

All routes below are defined in `backend/app.py`.

| Endpoint | Method | Authentication | Purpose |
|---|---|---|---|
| `/api/health` | GET | Not required | Checks whether the backend is running. |
| `/api/upload-material` | POST | Required | Uploads a supported file or accepts pasted study text. |
| `/api/generate-summary` | POST | Required | Generates and stores a summary for an owned material. |
| `/api/generate-flashcards` | POST | Required | Generates and stores flashcards for an owned material. |
| `/api/get-flashcards` | GET | Required | Retrieves saved flashcard sets for the authenticated user. |
| `/api/generate-quiz` | POST | Required | Generates a quiz from an owned material. |
| `/api/submit-quiz` | POST | Required | Evaluates submitted quiz answers and records quiz results. |
| `/api/get-schedule` | POST | Required | Generates a seven-day study schedule. |
| `/api/get-progress` | GET | Required | Returns the user's material and quiz performance information. |
| `/api/delete-account` | POST | Required | Deletes the authenticated user's StudyAI records and Firebase Authentication account. |

### Authentication header

Protected API requests require:

```http
Authorization: Bearer <FIREBASE_ID_TOKEN>
```

The frontend Axios interceptor obtains the ID token from the current Firebase user and attaches it automatically.

### Upload constraints

- Maximum request size: 20 MB.
- Accepted file extensions: `.pdf`, `.docx`, `.txt`.
- Subject is required.
- Material must contain at least 10 characters after trimming whitespace.

### Health-check example

```http
GET /api/health
```

A successful response includes a success status and the message `StudyAI backend is running`.

---

## 7. Data storage and user ownership

The backend storage layer uses Cloud Firestore when Firebase Admin has been initialized successfully. If Firestore is unavailable or an operation fails, the service falls back to a local JSON file at `backend/local_db.json`.

The user-data collections listed in `firebase_service.py` are:

- `materials`
- `summaries`
- `flashcards`
- `quizzes`
- `quiz_results`
- `schedules`

Records include a creation timestamp. The backend's authenticated routes use the verified Firebase UID to associate records with a user. The account deletion function removes matching user records from the listed collections and then requests deletion of the Firebase Authentication user.

**Deployment note:** The local JSON fallback is useful for local development or fallback behavior. It should not be treated as a durable shared production database on an ephemeral hosting filesystem. Use the configured Firestore database for persistent hosted user data.

---

## 8. Environment configuration

Do not commit real `.env` files, service-account JSON files, API keys, passwords, or access tokens to GitHub.

### Frontend environment variables

Create `frontend/.env` locally with the following variable names and the values from your Firebase project and backend deployment:

```env
VITE_API_URL=https://<your-render-backend-url>

VITE_FIREBASE_API_KEY=<your-firebase-web-api-key>
VITE_FIREBASE_AUTH_DOMAIN=<your-firebase-auth-domain>
VITE_FIREBASE_PROJECT_ID=<your-firebase-project-id>
VITE_FIREBASE_STORAGE_BUCKET=<your-firebase-storage-bucket>
VITE_FIREBASE_MESSAGING_SENDER_ID=<your-firebase-messaging-sender-id>
VITE_FIREBASE_APP_ID=<your-firebase-app-id>
```

The Firebase web configuration is read by `frontend/src/firebase.js`. `VITE_API_URL` is read by `frontend/src/utils/api.js`. Vite exposes variables prefixed with `VITE_` to browser code; do not put server secrets in these variables.

The API client has a local fallback base URL of `http://127.0.0.1:5000` if `VITE_API_URL` is not set.

### Backend environment variables

The backend needs:

```env
GROQ_API_KEY=<your-groq-api-key>
FIREBASE_CREDENTIALS=<path-to-firebase-service-account-json>
```

`GROQ_API_KEY` is read by `groq_service.py`. `FIREBASE_CREDENTIALS` is read by `firebase_service.py`; it points to the Firebase Admin service-account JSON file. The service code defaults to `/etc/secrets/serviceAccountKey.json` when the variable is not set.

Keep the service-account JSON outside the repository and outside the public frontend directory.

### Important dependency check

The uploaded source snapshot's `backend/requirements.txt` lists:

```text
Flask
Flask-CORS
PyPDF2
python-docx
firebase-admin
```

However, the supplied backend source also imports `groq` and `python-dotenv`. Those two packages are not listed in that requirements file. Ensure the deployed backend environment has compatible versions of `groq` and `python-dotenv` installed; update and commit the dependency file when maintaining the project. Do not assume a clean installation from the supplied requirements file alone will satisfy every import.

---

## 9. Run StudyAI locally

Use two terminals from the project root.

### Step 1 — Prepare the backend

Open PowerShell:

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Install the additional packages imported by the supplied source if they are not already installed:

```powershell
pip install groq python-dotenv
```

Configure the backend environment variables and Firebase Admin credentials before starting the server.

Start Flask:

```powershell
python app.py
```

The local backend starts on port `5000` when run directly. You can check its health endpoint at:

```text
http://127.0.0.1:5000/api/health
```

### Step 2 — Prepare the frontend

Open a second PowerShell terminal:

```powershell
cd frontend
npm install
npm run dev
```

Vite prints the local frontend URL in the terminal, normally:

```text
http://localhost:5173
```

Make sure `VITE_API_URL` points to the local backend when doing a fully local run:

```env
VITE_API_URL=http://127.0.0.1:5000
```

Restart the Vite development server after changing environment variables.

### Step 3 — Production build check

From the frontend directory:

```powershell
npm run build
```

Vite creates the production build in `frontend/dist/`. The build output folder is generated and should not be committed as source code.

---

## 10. Deployment overview

The deployed arrangement used for this project is:

- **Frontend:** Vercel, connected to the GitHub repository.
- **Frontend root directory:** `frontend`.
- **Frontend build command:** `npm run build`.
- **Frontend output directory:** `dist`.
- **Backend:** Render, running the Flask application with Gunicorn.
- **Backend start command used:** `gunicorn app:app`.
- **Backend Firebase credential path used in Render:** `/etc/secrets/serviceAccountKey.json`, with `FIREBASE_CREDENTIALS` configured to that path.
- **Frontend backend URL:** Set through the Vercel environment variable `VITE_API_URL`.

### Vercel configuration

`frontend/vercel.json` contains a rewrite rule that sends application paths to `/`. This allows React Router routes such as `/dashboard` and `/profile` to load when a user refreshes the browser.

Vercel environment variables must be configured for the required deployment environments. After changing a Vite environment variable in Vercel, redeploy the frontend so the new value is included in the build.

### Render configuration

The backend service needs its Python dependencies, the Groq API key, and Firebase Admin credentials. The Render service should start the Flask application using the configured Gunicorn command.

After deployment, verify the backend health endpoint and then verify that the deployed frontend's `VITE_API_URL` points to that backend.

### Deployment verification checklist

- [ ] Vercel deployment status is Ready.
- [ ] Render backend service starts successfully.
- [ ] `/api/health` returns a successful response.
- [ ] Firebase web configuration is present in Vercel.
- [ ] `VITE_API_URL` points to the deployed backend.
- [ ] Groq API key is configured on the backend only.
- [ ] Firebase Admin service-account credentials are configured securely on the backend.
- [ ] Sign-up and login work.
- [ ] Protected routes redirect signed-out users to login.
- [ ] Refreshing a nested route does not return a Vercel 404.
- [ ] Upload, generation, quiz submission, progress retrieval, and account deletion are checked.

A free hosting plan may pause an inactive backend, so the first request after inactivity can take longer. Do not treat a slow first response as proof that the frontend is broken; inspect the backend service status and logs.

---

## 11. Testing and quality checks

The supplied repository includes `backend/test_groq.py`, which is a small Groq connectivity check. It does not constitute a complete automated test suite for every API endpoint or UI interaction.

Recommended manual functional checks:

1. Sign up with a new Firebase account.
2. Log in and confirm the dashboard is accessible.
3. Upload a PDF, DOCX, and TXT file separately.
4. Try pasted study text.
5. Confirm invalid file extensions and empty/short material are rejected.
6. Generate a summary and inspect the returned content.
7. Generate flashcards and verify front/back content.
8. Generate each supported quiz type where the interface exposes it.
9. Submit a quiz and check the score and explanation.
10. Generate a seven-day schedule.
11. Refresh the dashboard and check whether saved data is retrieved.
12. Sign out and sign in again.
13. Verify one account cannot retrieve another user's records.
14. Test profile actions and account deletion carefully.
15. Test the layout at desktop and mobile widths.
16. Inspect browser console, backend logs, and network responses when something fails.

Record actual test inputs, expected outcomes, observed outcomes, and defects. Do not mark tests as passed unless they were executed.

---

## 12. Security practices

- Keep `GROQ_API_KEY` on the backend; never expose it through a `VITE_` variable.
- Keep Firebase Admin service-account credentials outside GitHub.
- Never commit `.env`, service-account JSON, tokens, or passwords.
- Protected API routes require a Firebase ID token.
- The backend derives the user ID from the verified token rather than trusting a client-supplied identity.
- Check user ownership before accessing material records.
- Use HTTPS for deployed frontend/backend communication.
- Restrict Firebase Authentication and Firestore rules to the application's intended users and access patterns.
- Treat uploaded documents and AI-generated content as untrusted input/output.
- Review logs so secrets and private study material are not accidentally exposed.

The Firebase browser API key is part of the web client configuration, but it should still be restricted appropriately in the Google Cloud/Firebase project settings. It is not a replacement for authentication or Firestore security rules.

---

## 13. Known implementation notes and limitations

These notes are based on the supplied project source snapshot and should be reviewed when updating the application:

1. **Dependency list:** `groq` and `python-dotenv` are imported by the backend source but are absent from the supplied `requirements.txt`. Add them to the dependency manifest and redeploy when preparing a clean environment.
2. **AI input length:** `groq_service.py` truncates study content to 4,000 characters before sending prompts.
3. **AI output:** Generated summaries, flashcards, quizzes, and schedules depend on the Groq service and should be checked for accuracy.
4. **Local storage fallback:** `local_db.json` is a fallback and is not a substitute for persistent production storage.
5. **Groq test scope:** `test_groq.py` is a connectivity test, not broad endpoint or UI coverage.
6. **Deployment environment:** Vite environment variables are embedded at build time; redeploy after changing Vercel values.
7. **Routing:** The Vercel rewrite is required for direct navigation and refreshes on React Router paths.
8. **Source snapshot:** This README is based on the uploaded project archive. If the live `main` branch has changed since that archive was created, update the README to match the current repository.

---

## 14. Git workflow for the main branch

The `main` branch should represent the complete integrated StudyAI application.

Typical commands:

```powershell
git status
git add .
git commit -m "Describe the completed change"
git push origin main
```

Before pushing:

- Confirm no `.env` or credential files are staged.
- Confirm the frontend production build succeeds.
- Confirm backend imports and dependencies are correct.
- Review the diff for accidental generated files.
- Use descriptive commit messages.

The six individual contribution folders/branches should describe each member's assigned work, while `main` remains the integrated project.

---

## 15. Project completion checklist

- [ ] Frontend and backend source are present in the repository.
- [ ] Required dependencies are declared.
- [ ] Environment variables are documented without real secret values.
- [ ] Firebase Authentication is configured.
- [ ] Backend Firebase Admin credentials are configured securely.
- [ ] Groq integration is configured on the backend.
- [ ] All main learning workflows are manually verified.
- [ ] Per-user data access is checked.
- [ ] Production deployment URLs are documented for the team.
- [ ] README and contribution documentation are up to date.
- [ ] No credentials, local databases, or generated dependency folders are committed.

---

## 16. Team and contribution records

StudyAI is a six-member team project. Individual contribution folders and task allocations are maintained separately from this integrated `main` branch README. Each member should use their own task record, source changes, and Git commits to explain their contribution. The presence of a shared file in a contribution folder does not by itself establish sole authorship.

---

**StudyAI — AI-Powered Personalized Learning and Assessment Platform**  
*Integrated main-branch documentation.*
