# AI-Based Personalized Exercise Recommendation System

This project is a prototype AI-based personalized exercise recommendation system developed as part of the CN6000 Final Year Project for the BSc (Hons) Computer Science programme at the University of East London.

The system generates personalized workout recommendations based on a user's health profile, fitness goals, experience level, available equipment, and physical limitations.

The objective of the project is to demonstrate how artificial intelligence can support safe, personalized, and explainable fitness recommendations.

---------------------------------------------------------------------

SYSTEM OVERVIEW

The system uses a hybrid AI approach that combines:

• Rule-based safety filtering  
• Machine learning suitability prediction  
• Content-based exercise matching  

The system first removes exercises that may be unsafe or unsuitable for the user and then ranks the remaining exercises using a trained machine learning model.

The final workout plan is structured into:

• Warm-up exercises  
• Main workout exercises  
• Cool-down exercises  

Each recommendation includes a suitability score and an explanation describing why the exercise was recommended.

---------------------------------------------------------------------

FEATURES

• Personalized exercise recommendations  
• AI-based suitability scoring  
• Safety filtering for injuries and physical limitations  
• Equipment-aware exercise recommendations  
• Structured workout plan generation  
• Explainable AI recommendations  
• User feedback collection  
• Web-based user interface  

---------------------------------------------------------------------

TECHNOLOGIES USED

Backend
• Python  
• FastAPI  
• Scikit-learn  
• Pandas  
• Joblib  

Frontend
• Next.js  
• React  
• TypeScript  

Machine Learning
• Random Forest classifier  
• Content-based recommendation logic  
• Rule-based safety filtering  

---------------------------------------------------------------------

PROJECT STRUCTURE

ai-exercise-recommender
│
├── ai_service/        # FastAPI backend API
├── src/               # AI recommendation logic
│
├── frontend/          # Next.js web interface
│
├── data/              # datasets used for training
│   ├── exercises.csv
│   ├── exercises_clean.csv
│   ├── simulated_users.csv
│   └── training_pairs.csv
│
├── models/            # trained ML model
│   └── model.pkl
│
├── outputs/           # saved user feedback
│
└── README.md

---------------------------------------------------------------------

HOW THE AI RECOMMENDATION SYSTEM WORKS

1. The user enters profile information including:
   • Age
   • BMI
   • Fitness goal
   • Experience level
   • Equipment availability
   • Physical limitations

2. The system applies safety rules to remove exercises that may cause injury.

3. A machine learning model predicts the suitability score of each remaining exercise.

4. Exercises are ranked based on predicted suitability.

5. The system generates a structured workout plan consisting of:
   • Warm-up
   • Main exercises
   • Cool-down

6. The system provides explanations for each recommendation to improve transparency.

---------------------------------------------------------------------

RUNNING THE SYSTEM

1. Clone the repository

git clone https://github.com/SamiKhan987/ai-exercise-recommender.git
cd ai-exercise-recommender

---------------------------------------------------------------------

2. Start the Backend API

Activate the virtual environment:

venv\Scripts\activate

Run the FastAPI server:

python -m uvicorn ai_service.main:app --reload --port 8000

The API will run at:

http://localhost:8000

---------------------------------------------------------------------

3. Start the Frontend

Open a new terminal and navigate to the frontend folder:

cd frontend

Install dependencies:

npm install

Start the development server:

npm run dev

Open the application in your browser:

http://localhost:3000

---------------------------------------------------------------------

EVALUATION

The system was evaluated using simulated user profiles representing different ages, goals, and physical limitations.

Performance of the machine learning model was assessed using standard evaluation metrics including:

• Accuracy  
• Precision  
• Recall  
• F1-score  

These metrics measure how effectively the model predicts suitable exercises for different user profiles.

---------------------------------------------------------------------

DISCLAIMER

This system is a prototype developed for academic research purposes.

It provides general fitness guidance and should not be considered medical advice.

Users should consult qualified healthcare professionals before starting any exercise programme.

---------------------------------------------------------------------

AUTHOR

Final Year Project  
BSc (Hons) Computer Science  
University of East London

Student: Sami Ullah Khan
