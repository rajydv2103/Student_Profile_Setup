# Student Profile Setup

A Python project that saves a student's profile and shows a grade summary.

## Files
- `profile_setup.py` : saves student details to profile.txt
- `profile.txt` : output file
- `app.py` : Streamlit grade calculator

## How to Run
```bash
python3 profile_setup.py
python -m pip install streamlit
python -m streamlit run app.py
```

## Features
- Removes extra spaces from inputs
- Rejects empty name or ID
- Shows total, average and Pass/Fail
