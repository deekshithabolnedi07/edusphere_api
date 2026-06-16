# QuizLive AI Question Generator API
## Complete Deployment Guide — Host Online for Free

---

## WHAT THIS API DOES

Teachers enter a topic → AI generates MCQ questions automatically.

Example:
  Input:  "Photosynthesis", 5 questions, medium difficulty
  Output: 5 complete MCQ questions with options A/B/C/D,
          correct answers, and explanations

---

## STEP 1 — GET YOUR ANTHROPIC API KEY

This API uses Claude AI to generate questions.
You need a free Anthropic API key.

1. Go to:  https://console.anthropic.com/
2. Sign up for a free account
3. Click "API Keys" in the left menu
4. Click "Create Key"
5. Copy the key — it looks like:  sk-ant-api03-xxxxx...
6. Save it somewhere safe — you will need it in Step 4

Free tier gives you $5 credit which = thousands of questions.

---

## STEP 2 — CREATE A GITHUB ACCOUNT (if you don't have one)

1. Go to:  https://github.com/
2. Click "Sign up"
3. Enter email, password, username
4. Verify your email

---

## STEP 3 — UPLOAD YOUR CODE TO GITHUB

### 3A — Install Git

Go to:  https://git-scm.com/downloads
Download and install Git for Windows.
Verify: open terminal and type:  git --version

### 3B — Create a new GitHub repository

1. Go to: https://github.com/new
2. Repository name:  quizlive-ai-api
3. Set to PUBLIC
4. DO NOT check "Add README"
5. Click "Create repository"

### 3C — Upload the code

Open VS Code terminal, go to the quizlive_ai_api folder:

```
cd C:\Users\Hp\Downloads\quizlive_ai_api
git init
git add .
git commit -m "Initial commit - QuizLive AI API"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/quizlive-ai-api.git
git push -u origin main
```

Replace YOUR_USERNAME with your actual GitHub username.

---

## STEP 4 — DEPLOY TO RAILWAY (Free hosting)

Railway gives you free hosting — no credit card needed.

### 4A — Sign up for Railway

1. Go to:  https://railway.app/
2. Click "Login"
3. Click "Login with GitHub"
4. Allow Railway to access your GitHub

### 4B — Create new project

1. Click "New Project"
2. Click "Deploy from GitHub repo"
3. Select "quizlive-ai-api" from the list
4. Click "Deploy Now"

Railway will automatically detect Python and install packages.
Wait 2-3 minutes for first deployment.

### 4C — Add your API keys (IMPORTANT)

1. Click on your project in Railway
2. Click "Variables" tab
3. Click "Add Variable" for each:

   Variable 1:
     Name:   ANTHROPIC_API_KEY
     Value:  sk-ant-api03-xxxxx (your key from Step 1)

   Variable 2:
     Name:   API_SECRET_KEY
     Value:  choose any password e.g. myschool2024

4. Click "Deploy" again after adding variables

### 4D — Get your public URL

1. Click "Settings" tab
2. Under "Domains", click "Generate Domain"
3. You get a URL like:
   https://quizlive-ai-api-production.up.railway.app

SAVE THIS URL — this is your live API!

---

## STEP 5 — TEST YOUR LIVE API

Open your browser and go to:
  https://YOUR-RAILWAY-URL.up.railway.app/docs

You will see the interactive API documentation.
Click "POST /generate", then "Try it out", fill in the topic, click Execute.

---

## HOW TO USE THE API FROM YOUR QUIZLIVE APP

Add this to your QuizLive React frontend (api.js):

```javascript
const AI_API_URL = "https://YOUR-RAILWAY-URL.up.railway.app"
const AI_API_KEY = "myschool2024"  // your API_SECRET_KEY

export async function generateQuestions(topic, subject, numQuestions, difficulty) {
  const res = await fetch(`${AI_API_URL}/generate`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "x-api-key": AI_API_KEY
    },
    body: JSON.stringify({
      topic,
      subject,
      num_questions: numQuestions,
      difficulty,
      grade_level: "High School",
      timer: 30,
      marks: 2
    })
  })
  return res.json()
}
```

Then in your QuestionBank.jsx page, add a button:
  "Generate with AI" → calls generateQuestions() → fills the form

---

## API ENDPOINTS REFERENCE

Base URL: https://YOUR-RAILWAY-URL.up.railway.app

| Method | Endpoint              | What it does                        |
|--------|-----------------------|-------------------------------------|
| GET    | /                     | API info and status                 |
| GET    | /health               | Check if AI is connected            |
| POST   | /generate             | Generate questions (full options)   |
| POST   | /generate/quick       | Generate questions (quick, via URL) |
| GET    | /topics/suggestions   | Get topic ideas by subject          |
| GET    | /docs                 | Interactive API documentation       |

---

## REQUEST EXAMPLE (POST /generate)

Headers:
  Content-Type:  application/json
  x-api-key:     myschool2024

Body:
```json
{
  "topic": "Photosynthesis",
  "subject": "Biology",
  "num_questions": 5,
  "difficulty": "medium",
  "grade_level": "High School",
  "language": "English",
  "timer": 30,
  "marks": 2
}
```

---

## RESPONSE EXAMPLE

```json
{
  "topic": "Photosynthesis",
  "subject": "Biology",
  "difficulty": "medium",
  "grade_level": "High School",
  "total": 5,
  "questions": [
    {
      "question_number": 1,
      "question": "Where does photosynthesis primarily occur in a plant cell?",
      "options": {
        "A": "Mitochondria",
        "B": "Nucleus",
        "C": "Chloroplast",
        "D": "Ribosome"
      },
      "correct_answer": "C",
      "explanation": "Chloroplasts contain chlorophyll which captures sunlight for photosynthesis.",
      "timer": 30,
      "marks": 2,
      "difficulty": "medium"
    }
  ]
}
```

---

## ALTERNATIVE: DEPLOY TO RENDER.COM (Also Free)

If Railway doesn't work, use Render:

1. Go to:  https://render.com/
2. Sign up with GitHub
3. Click "New" → "Web Service"
4. Connect your GitHub repo: quizlive-ai-api
5. Settings:
   - Build Command:  pip install -r requirements.txt
   - Start Command:  uvicorn main:app --host 0.0.0.0 --port $PORT
6. Click "Advanced" → Add environment variables:
   - ANTHROPIC_API_KEY = your key
   - API_SECRET_KEY    = your password
7. Click "Create Web Service"
8. Wait 3-5 minutes for deployment
9. Your URL: https://quizlive-ai-api.onrender.com

NOTE: Render free tier sleeps after 15 mins of inactivity.
First request after sleep takes ~30 seconds. Railway is faster.

---

## COST BREAKDOWN

| Service      | Cost  | Notes                              |
|-------------|-------|------------------------------------|
| Railway     | FREE  | $5 free credit/month               |
| Render      | FREE  | Free tier available                |
| Anthropic   | FREE  | $5 free credit on sign up          |
| GitHub      | FREE  | Always free                        |

For a school with 50 teachers generating 10 questions each day:
  = ~500 API calls/day
  Anthropic cost: about $0.50/day = $15/month
  (Very affordable for a school)

---

## SUPPORT

If you get a 403 error:  Wrong or missing x-api-key header
If you get a 503 error:  ANTHROPIC_API_KEY not set in Railway variables
If you get a 502 error:  Anthropic API issue — check your key is valid

Check API status at:  https://YOUR-RAILWAY-URL.up.railway.app/health
