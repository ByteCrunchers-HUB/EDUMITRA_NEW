# EduMitra — Hackathon-Ready Platform

> *Your Academic Journey, Intelligently Guided.*
> Built around **Aditya University's B.Tech (CSE) Curriculum–2024**.

## Quick Start

### 1. Start the FastAPI Backend (Port 8000)
```powershell
cd d:\EDUMITRA\backend
.\.venv\Scripts\uvicorn.exe app.main:app --reload --host 0.0.0.0 --port 8000
```
- Automatically creates and seeds `edumitra.db` (zero Docker / Postgres setup required).
- Interactive API docs: `http://localhost:8000/docs`
- Optional AI keys: set `GEMINI_API_KEY` or `OPENAI_API_KEY` in `backend/.env` (works offline via local syllabus-grounded RAG fallback if omitted).

### 2. Start the Expo React Native App
```powershell
cd d:\EDUMITRA\mobile
npx expo start
```
Press **`w`** for web, **`a`** for Android emulator, or scan the QR code with **Expo Go**.

> **Testing on a physical phone?** Set `EXPO_PUBLIC_API_URL=http://<YOUR_PC_LAN_IP>:8000/api/v1` before running `npx expo start`.

## Demo Accounts (Password: `EduMitra@2026`)
| Role | Email | Highlight |
|---|---|---|
| **Student** | `student@aditya.edu.in` | 160-credit progress, `241CS003` syllabus, Friction Detector, AI Tutor |
| **Faculty** | `faculty@aditya.edu.in` | Class-level concept heatmap & remedial intervention logging |
| **Proctor** | `proctor@aditya.edu.in` | Assigned mentee monitoring (`24A91A0501`) & guidance log |
| **Coordinator** | `coordinator@aditya.edu.in` | Department friction summary & R24 target metrics |

## Run Backend Tests
```powershell
cd d:\EDUMITRA\backend
.\.venv\Scripts\python.exe -m pytest -v
```

## Notes
- The 28-page *B.Tech Regulations 2024* PDF is not yet in the workspace, so attendance/condonation/SGPA grading rules are explicitly flagged as unverified by both the API and the AI Learning Companion.
