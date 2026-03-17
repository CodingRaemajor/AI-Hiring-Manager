# 🤖 AI Hiring Manager

An intelligent hiring system built with **Streamlit + Python** that automates job applications, resume parsing, and candidate management.

---

## 🚀 Features

- 📄 Upload Resume (PDF/DOCX)
- 🧠 AI-based Resume Text Extraction
- 📋 Apply to Available Job Positions
- 📧 Automatic Email Confirmation
- 📂 JSON-based Data Storage (Jobs & Applicants)
- 🔍 Input Validation (Email, Phone)
- 🆔 Unique Applicant ID Generation
- 🕒 Timestamp Tracking

---

## 🛠️ Tech Stack

- **Frontend:** Streamlit
- **Backend:** Python
- **Libraries:**
  - pdfplumber – PDF parsing
  - python-docx – DOCX parsing
  - smtplib – Email service
- **Storage:** JSON files (No DB required)

---

## 📁 Project Structure

AI-Hiring-Manager/
│
├── app.py
├── requirements.txt
├── .env
│
├── data/
│   ├── jobs.json
│   └── applicants.json
│
├── services/
│   ├── db_service.py
│   ├── resume_parser.py
│   └── email_service.py
│
├── utils/
│   ├── file_handler.py
│   ├── validators.py
│   └── helpers.py
│
└── uploads/

---

## ⚙️ Setup Instructions

### 1️⃣ Clone the Repo

git clone https://github.com/CodingRaemajor/AI-Hiring-Manager  
cd ai-hiring-manager

---

### 2️⃣ Install Dependencies

pip install -r requirements.txt

---

### 3️⃣ Configure Environment Variables

Create a `.env` file:

EMAIL_ADDRESS=your_email@gmail.com  
EMAIL_PASSWORD=your_app_password  

⚠️ Use Gmail App Password, NOT your real password.

---

### 4️⃣ Run the App

streamlit run app.py

---

## 🔄 Application Flow

User Opens App  
↓  
Select Job Position  
↓  
Enter Details + Upload Resume  
↓  
Validate Inputs  
↓  
Extract Resume Text  
↓  
Generate Applicant ID  
↓  
Save to applicants.json  
↓  
Send Confirmation Email  
↓  
Success Message  

---

## 🧠 Architecture Diagram

Streamlit UI  
↓  
Application Layer (app.py)  
↓  
Resume Parser + Email Service  
↓  
JSON Database (jobs.json, applicants.json)

---

## 📧 Email Troubleshooting

If emails are not sending, check:

- `.env` email matches sender Gmail
- App Password is correct
- 2-Step Verification is enabled
- SMTP: smtp.gmail.com (port 587)

---

## 📌 Future Improvements

- AI Resume Ranking (ML / NLP)
- Admin Dashboard
- Database (MongoDB / PostgreSQL)
- Authentication System
- Deployment (Streamlit Cloud / AWS)

---

## 👨‍💻 Author

Parth Patel  
University of Regina  
AI | Full Stack | Cybersecurity  

---

## ⭐ Support

If you like this project, give it a ⭐ on GitHub!
