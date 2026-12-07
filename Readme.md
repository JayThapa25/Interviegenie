
# InterviewGenie

## AI-Powered Mock Interview Platform

InterviewGenie is a Python-based AI interview preparation platform.
It allows users to practice mock interviews and receive personalized
feedback using Google's Gemini API.

## Features

- User registration and login
- Secure password hashing
- Personalized interview configuration
- AI-generated interview questions
- Interactive mock interview sessions
- Answer storage using SQLite
- AI-powered answer evaluation
- Scores and personalized feedback
- Interview history
- Performance dashboard

## Technologies Used

- Python
- Streamlit
- SQLite
- Google Gemini API
- Google GenAI SDK
- bcrypt
- Jupyter Notebook

## Installation

1. Clone or download the project.
2. Create and activate a Python environment.
3. Install dependencies:

   pip install -r requirements.txt

4. Create a `.env` file in the project folder.

5. Add your Gemini API key:

   GEMINI_API_KEY=your_api_key_here

6. Run the application:

   streamlit run app.py

## Database

InterviewGenie uses SQLite for storing user accounts,
interviews, questions, answers and evaluations.

The database is stored in the database folder.

## AI Integration

Google Gemini is used to generate interview questions
and evaluate user answers.

## Author

B.Tech Computer Science and Engineering Student
