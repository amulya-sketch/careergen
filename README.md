# Career Guidance Website

A B.Tech mini-project that helps students explore tech and non-tech career paths with organized information, step-by-step roadmaps, search capabilities, and curated resource links.

## Tech Stack
- **Frontend**: HTML5, CSS3 (Vanilla), JavaScript (Vanilla)
- **Backend**: Python (Flask)
- **Database**: MySQL (Fallback to mock data enabled for easy testing)

## Features
1. **Explore Careers**: View curated lists of top career paths (e.g., Software Engineering, Data Science).
2. **Step-by-Step Roadmaps**: Detailed timelines guiding what to learn from basics to advanced.
3. **Curated Resources**: YouTube videos, courses, and platform links to start learning immediately.
4. **Search Functionality**: Quickly find relevant careers.
5. **Contact and Login**: Interactive modal pop-ups.

## How to Run Locally

### 1. Requirements
- Python 3.8+
- Flask

### 2. Setup
Install Flask in your environment:
```bash
pip install flask
```

*(Optional)* Database Setup:
If you want to use MySQL instead of the mocked JSON backend, run the `schema.sql` script in your MySQL server and configure the connection inside `app.py`.

### 3. Run the App
From the project root directory, run:
```bash
python app.py
```

### 4. View Website
Open your browser and navigate to:
`http://127.0.0.1:5000`
