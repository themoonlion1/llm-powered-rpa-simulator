# LLM RPA Simulator - Fixed Core

## What was fixed

1. **Canonical desktop icon schema**
   - All components use `icon["rect"]`.
   - `smoke_test.py` now tests the same structure used by `desktop.py`.

2. **Portable paths**
   - Image paths are resolved relative to the project directory instead of hard-coded `D:\LLM RPA Simulator` paths.

3. **Vision-based calculator button clicking**
   - The Robot no longer reads `CalculatorWindow.get_button_center()` to decide where to click.
   - It asks the Vision subsystem to locate the button on the current rendered screen.

4. **Correct button templates**
   - Normal calculator buttons use their real 50x60 dimensions.
   - `C` uses its real 50x40 dimensions.

5. **Explicit unsupported apps**
   - File Manager and Trash no longer silently open a Notepad window.
   - They report that the app is not implemented yet.

6. **Database initialization**
   - The desktop initializes the SQLite logging database before the application starts.

7. **Improved smoke test**
   - The test uses the same icon geometry and vision representation as the desktop.
   - It verifies the complete `12 + 7 -> 19 -> Notepad` pipeline.

## Run

From the project folder:

```powershell
python smoke_test.py
```

Then:

```powershell
python desktop.py
```

Make sure Ollama is available and the model exists:

```powershell
ollama list
ollama pull llama3.2:3b
```

The Flask dashboard is started automatically by `desktop.py` on port 5000.

## Current MVP scope

The reliable core path is:

`Natural language -> Ollama -> JSON plan -> Executor -> Vision -> Robot -> Calculator/Notepad`

File Manager and Trash are intentionally left for the next implementation phase rather than being represented as fake Notepad windows.
