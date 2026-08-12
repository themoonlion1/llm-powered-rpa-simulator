# LLM RPA Simulator

A local, GitHub-ready computer-use/RPA laboratory built around **Ollama + Llama 3.2 3B**, a simulated desktop, OpenCV vision, an animated robot cursor, a task executor, and a Flask control panel.

## Architecture

```text
Natural-language task
        |
        v
  Planner / Guardrails
        |
        +--> deterministic common workflows
        |
        +--> Ollama / Llama 3.2 3B
        v
   validated action plan
        |
        v
     Executor
        |
   +----+----+
   |         |
 Vision    Robot
   |         |
   +----+----+
        |
        v
   Virtual Desktop

Browser dashboard ---> command queue ---> Planner
SQLite <------------- execution logs
```

## Why this version is more reliable

- The common showcase workflow **does not depend on a 3B model counting every calculator digit correctly**. The planner detects simple arithmetic tasks and creates those low-level actions deterministically.
- Other tasks still go through Ollama, with JSON mode, validation, extraction, and one retry.
- The Executor is stateful and logs every step.
- The Robot is animated and performs actions frame-by-frame.
- Vision is used for desktop icons and calculator buttons, with a safe geometry fallback so a minor template-match issue doesn't kill the demo.
- File Manager and Trash are real virtual applications instead of Notepad placeholders.
- All paths are portable; there are no `D:\...` hard-coded paths.
- The dashboard is a small control center rather than a bare HTML form.

## Requirements

Python 3.11+ recommended. Python 3.13 should also work with current packages.

Install:

```powershell
python -m pip install -r requirements.txt
```

Install Ollama and pull the model:

```powershell
ollama pull llama3.2:3b
```

Verify:

```powershell
ollama list
```

## Run

From the project directory:

```powershell
python smoke_test.py
```

Then:

```powershell
python desktop.py
```

Open:

`http://127.0.0.1:5000`

## Showcase task

Press **Enter** inside the desktop and enter:

> Add 12 and 7, then put the answer in Notepad.

Expected result:

```text
Calculator -> 12 + 7 -> 19 -> Notepad -> "Result is 19"
```

## GitHub

```powershell
git init
git add .
git commit -m "Build local LLM RPA simulator"
git branch -M main
git remote add origin YOUR_GITHUB_URL
git push -u origin main
```

## Project structure

```text
LLM_RPA_Simulator/
├── assets/
├── apps.py
├── app.py
├── config.py
├── database.py
├── desktop.py
├── executor.py
├── planner.py
├── robot.py
├── vision.py
├── smoke_test.py
├── requirements.txt
└── README.md
```

## Scope

This is intentionally a **simulated** computer environment. It demonstrates agent planning, visual grounding, action execution, state, verification, and observability without controlling a user's real operating system.
