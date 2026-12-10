<<<<<<< HEAD
# AI-Powered Resume Shortlisting System

An LLM-powered resume screening and candidate ranking system built using Python, Groq API, and Pydantic.

## 📌 Overview

Shortlisting resumes manually can be time-consuming, especially when recruiters receive hundreds of applications for a single job opening.

This project automates the initial resume screening process using Large Language Models (LLMs).

The application takes a job description and multiple candidate resumes, extracts relevant information, compares each candidate against the job requirements, and generates a matching score.

Finally, it ranks all candidates and identifies the top 2 and lowest 2 matches.

### What does this project do?

- Extracts important requirements from a job description.
- Reads resumes in PDF and DOCX formats.
- Extracts candidate information using an LLM.
- Identifies candidate skills, education, projects, and experience.
- Compares candidate profiles with job requirements.
- Generates a matching percentage and explanation.
- Ranks candidates based on their matching scores.

---

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Groq API | Provides access to the LLM |
| GPT-OSS-120B | Understands and processes text |
| Pydantic | Defines and validates structured data |
| JSON | Exchanges structured information |
| PyPDF | Extracts text from PDF resumes |
| python-docx | Extracts text from DOCX resumes |
| python-dotenv | Manages environment variables |

---

## 🧠 How the Project Works

The project follows a multi-stage workflow.

### 1. Job Description Analysis

The recruiter provides a job description.

The application sends it to the LLM, which extracts information such as:

- Job role
- Required skills
- Preferred skills
- Minimum experience
- Education requirements
- Job responsibilities

The extracted information is converted into structured data using Pydantic.

**Why?**

Instead of comparing raw paragraphs, we convert the job description into organized fields that can be used later during candidate evaluation.

### 2. Resume Reading

The application reads resumes stored inside the `resumes/` folder.

It supports:

- PDF files using PyPDF.
- DOCX files using python-docx.

The extracted text is passed to the next stage.

### 3. Resume Parsing

The extracted resume text is sent to the LLM.

The model identifies:

- Candidate name and contact details.
- Technical skills.
- Previous work experience.
- Internships.
- Educational qualifications.
- Projects.
- Certifications.

Pydantic validates the response and converts it into a structured Resume object.

**Why?**

Different candidates use different resume formats and section headings. An LLM helps understand the information based on its meaning rather than relying only on fixed headings.

### 4. Candidate Evaluation

This is the main comparison stage.

The application sends two structured objects to the LLM:

1. Parsed job description.
2. Parsed candidate resume.

The model evaluates how well the candidate matches the job requirements.

It generates:

- Matching skills.
- Missing important skills.
- Experience requirement status.
- Overall matching percentage.
- Final recruitment verdict.

### 5. Candidate Ranking

Once all resumes have been processed, the application sorts candidates according to their matching scores.

It then displays:

- Top 2 candidates.
- Lowest 2 candidates.

This helps recruiters quickly identify candidates who may be suitable for further evaluation.

---

## 🔄 Project Architecture and Data Flow

The complete workflow looks like this:

```text
                 JOB DESCRIPTION
                        |
                        v
                  Groq LLM API
                        |
                        v
               Extract Job Requirements
                        |
                        v
                  Pydantic JobD
                        |
                        |
                        v
                 RESUMES FOLDER
                        |
                 +------+------+
                 |             |
                 v             v
              PDF Files     DOCX Files
                 |             |
              PyPDF       python-docx
                 |             |
                 +------+------+
                        |
                        v
                 Extracted Text
                        |
                        v
                  Groq LLM API
                        |
                        v
                  Resume Parsing
                        |
                        v
                 Pydantic Resume
                        |
                        |
                        v
             JOB + CANDIDATE PROFILE
                        |
                        v
                  Groq LLM API
                        |
                        v
                Candidate Evaluation
                        |
                        v
                MatchResult (Score)
                        |
                        v
                 Store All Results
                        |
                        v
                  Sort Candidates
                        |
                +-------+-------+
                |               |
                v               v
             TOP 2           LOWEST 2
```

---

## 🧩 Understanding the Important Components

### 1. Groq API and LLM

Groq provides API access to the language model used in this project.

The model is:

`openai/gpt-oss-120b`

It performs three major tasks:

- Understanding the job description.
- Extracting information from resumes.
- Comparing candidates with job requirements.

### 2. Pydantic

Pydantic is used to define the structure of the information we expect from the LLM.

We have three important models:

**JobD**

Stores information extracted from the job description.

**Resume**

Stores candidate information, including skills, education, projects, and experience.

**MatchResult**

Stores the final matching score and evaluation details.

Pydantic also helps validate the data returned by the LLM.

### 3. JSON Schema

We use:

```python
JobD.model_json_schema()
Resume.model_json_schema()
MatchResult.model_json_schema()
```

These methods generate JSON schemas from our Pydantic models.

We pass these schemas to the LLM so it knows the expected structure of its response.

### 4. JSON Conversion

The LLM returns JSON-formatted text.

We convert it into Python dictionaries using:

```python
data = json.loads(raw_output)
```

Then we validate it using Pydantic:

```python
resume = Resume(**data)
```

This allows us to work with structured Python objects instead of raw text.

### 5. Two LLM Calls Per Resume

Every candidate goes through two major LLM operations.

| LLM Call | Purpose |
|---|---|
| First call | Extract structured information from the resume |
| Second call | Compare the resume with the job description and generate a score |

The job description is parsed separately once before processing the resumes.

---

## 📁 Project Structure

```text
AI-Resume-Shortlister/
│
├── resumes/
│   └── (Place PDF and DOCX resumes here)
│
├── main.py
│
├── .env
├── .env.example
├── .gitignore
│
├── pyproject.toml
│
└── README.md
```

**File descriptions:**

| File / Folder | Purpose |
|---|---|
| `main.py` | Contains the complete application logic |
| `resumes/` | Stores candidate resumes locally |
| `.env` | Stores the Groq API key |
| `.env.example` | Shows the required environment variable |
| `.gitignore` | Prevents sensitive and unnecessary files from being uploaded |
| `pyproject.toml` | Stores project configuration and dependencies |
| `README.md` | Project documentation |

---

## ⚙️ Installation and Setup

Follow these steps to run the project locally.

### Step 1: Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/AI-Resume-Shortlister.git
```

Navigate into the project:

```bash
cd AI-Resume-Shortlister
```

### Step 2: Create a virtual environment

Using Python:

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```bash
pip install groq python-dotenv pydantic pypdf python-docx
```

### Step 4: Configure your API key

Create a `.env` file in the project root.

Add:

```env
GROQ_API_KEY=your_actual_groq_api_key
```

You can obtain an API key from:

https://console.groq.com/keys

**Important:** Never upload your actual `.env` file or API key to GitHub.

### Step 5: Add resumes

Create a folder named `resumes` in the project root.

Place candidate resumes inside it.

Supported formats:

- `.pdf`
- `.docx`

### Step 6: Run the application

```bash
python main.py
```

The application will start processing resumes and display candidate scores and rankings in the terminal.

---

## 📊 Expected Output

The following is an illustrative example of what the terminal output might look like:

```text
Processing: abhay_resume.pdf
Score: 92.0

Processing: rahul_resume.docx
Score: 85.0

Processing: priya_resume.pdf
Score: 74.0

TOP 2 CANDIDATES

Abhay Singh - 92.0 %
Rahul Sharma - 85.0 %

LOWEST 2 CANDIDATES

Priya Verma - 74.0 %
...
```

Actual scores depend on the resumes, job description, and LLM evaluation.

---

## 🚀 Future Improvements

There are several features that can make this project more useful and production-ready.

- **Weighted Scoring System:** Assign different weights to skills, experience, education, and projects instead of relying on one subjective LLM-generated score.
- **Excel Export:** Export candidate rankings and evaluation details into Excel or CSV.
- **Web Interface:** Build an interface using Streamlit or Flask to upload resumes and view results.
- **Database Integration:** Store candidate profiles and evaluation results using PostgreSQL or MongoDB.
- **Batch Processing:** Improve processing speed and manage API rate limits when handling large numbers of resumes.
- **Error Handling:** Handle corrupted files, failed API requests, and invalid LLM responses without stopping the entire process.
- **Improved Resume Extraction:** Support scanned PDFs using OCR.
- **Human Review:** Allow recruiters to review and approve AI-generated recommendations.

---

## ⚠️ Important Notes

1. The matching percentage is an AI-generated estimate, not a scientifically validated probability of hiring success.
2. The system should assist recruiters rather than make final hiring decisions.
3. Candidate resumes may contain sensitive personal information. Keep them private and avoid uploading them to public repositories.
4. Never expose your Groq API key in source code or public commits.
5. Resume extraction quality depends on the formatting and readability of the uploaded documents.

---

## 👨‍💻 Learning Outcomes

Through this project, I explored:

- Integrating LLMs into Python applications using APIs.
- Writing prompts for structured information extraction.
- Working with JSON and Pydantic models.
- Parsing PDF and DOCX documents.
- Building a multi-stage LLM workflow.
- Comparing structured information using AI.
- Managing environment variables and API credentials.
- Processing multiple files using Python.

---

**Built with Python, Groq API, Pydantic and GPT-OSS-120B.**

*An exploration of how LLMs can simplify and automate resume screening and candidate evaluation.*
=======
# AI-Powered-Resume-Shortlisting-System
>>>>>>> 35db5d2c369157c826836d3fcdf11a1743ce3d38
