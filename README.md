# Student Performance Dashboard
**Author:** Aardish Duwal
**Trainer:** Anmol Adhikari
**Course:** Data Science (3-Month Programme) — TechAxis

---

## Project Structure

```
project/
├── app.py                        ← Main dashboard script
├── run_dashboard.bat             ← Double-click to launch
├── README.md                     ← This file
├── .venv/                        ← Virtual environment
└── data/
    └── student-performance.csv   ← Dataset
```

---

## How to Run

### Easiest Way — Double Click
1. Place `run.bat` in the same folder as `app.py`
2. Double click `run.bat`
3. The dashboard opens automatically at `http://localhost:8501`

That's it — no terminal needed.

---

### Manual Way — Terminal
If you prefer to run it manually, open Command Prompt in the project folder and run:

```
.\.venv\Scripts\activate
streamlit run app.py
```

---

### First Time Setup
If you are running the project for the first time and libraries are not installed yet:

```
.\.venv\Scripts\activate
pip install streamlit pandas plotly numpy
streamlit run app.py
```

After the first install you will not need to run `pip install` again.

---

## Dashboard Sections

| Section | Description |
|---|---|
| **Interactive Filters** | Five sliders and a dropdown at the top to filter the dataset globally. All charts and KPIs update instantly. |
| **Summary KPIs** | Student count, average performance, median performance, and % with extracurricular activities. |
| **Performance Distribution** | Histogram coloured by extracurricular participation. |
| **Correlation & Scatter** | Correlation table and scatter plot — pick any variable for the X-axis and toggle a linear fit line. |
| **Comparison Panel** | Define Group A and Group B with independent filters and compare them side by side with delta metrics. |

---

## Stopping the Dashboard

Press **Ctrl + C** in the terminal window to stop the app.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| Double click opens Notepad | Right-click the .bat file → Open with → Command Prompt |
| `streamlit: command not found` | Run `pip install streamlit` inside the activated venv |
| CSV not found error | Make sure `student-performance.csv` is inside the `data/` folder |
| Port already in use | Edit `run_dashboard.bat` and change to `streamlit run app.py --server.port 8502` |