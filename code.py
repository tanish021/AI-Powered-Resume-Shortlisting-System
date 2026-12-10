
# ============================================================
# 1. IMPORTS AND API CONFIGURATION
# ============================================================

import os
import time
import json

from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel, Field
from pypdf import PdfReader
from docx import Document


# Loading environment variables from the .env file.
# This is where we have stored our Groq API key.
load_dotenv()

my_api_key = os.getenv("GROQ_API_KEY")

# No point moving ahead if the API key is missing.
if not my_api_key:
    raise ValueError("API key kaha hai bhai")

# Connecting our application with Groq.
client = Groq(api_key=my_api_key)

# This is the LLM model we will use for extracting
# information from resumes and comparing candidates.
model = "openai/gpt-oss-120b"


# ============================================================
# 2. JOB DESCRIPTION
# ============================================================

# This is the job description for which we want to shortlist
# candidates. In this case, we are looking for an Amazon SDE-I.

job_description = """
Description
Do you want to solve real customer problems through innovative technology?
Do you enjoy working on scalable services in a collaborative team environment?
Do you want to see your code directly impact millions of customers worldwide?

At Amazon, we hire the best minds in technology to innovate and build
on behalf of our customers. Customer obsession is part of our company DNA,
which has made us one of the world's most beloved brands.

Our Software Development Engineers (SDEs) use modern technology to solve
complex problems while seeing their work's impact first-hand.

We seek individuals passionate about creating new products, features,
and services while managing ambiguity.

At Amazon, we believe in ownership at every level. As an SDE-I, you'll
own the entire lifecycle of your code - from design through deployment
and ongoing operations.

We're looking for curious minds who think big and want to define
tomorrow's technology.

Key job responsibilities
- Collaborate with experienced teams to design and build products.
- Design scalable solutions using cloud-native architectures.
- Participate in code reviews and technical documentation.
- Build resilient distributed systems.
- Use GenAI and AI-powered development tools.
- Write clean, maintainable code.
- Work with CI/CD and Agile practices.
- Monitor, troubleshoot and resolve production issues.

Basic Qualifications
- Experience with at least one programming language such as Java,
  Python, C++, C#, Go, Rust, or TypeScript.
- Knowledge of data structures, algorithms and OOP.
- Bachelor's degree in a relevant STEM field.
- Must be 18 years or older.

Preferred Qualifications
- Previous internship or project experience.
- AI development tools.
- Cloud platforms, preferably AWS.
- SQL and NoSQL databases.
- Open-source contributions.
- Version control systems.
- Debugging and troubleshooting.
- Understanding of SDLC.
- Problem-solving and communication skills.
"""


# ============================================================
# 3. DEFINING THE JOB DESCRIPTION DATA STRUCTURE
# ============================================================

# We don't want the AI to return random paragraphs about a job.
# We want the information in a fixed and predictable format.
#
# Pydantic BaseModel helps us define exactly what fields
# the extracted job description should contain.

class JobD(BaseModel):
    role: str
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    minimum_experience: float | None = None
    education_requirements: list[str] = Field(default_factory=list)
    responsibilities: list[str] = Field(default_factory=list)


# Converting our Pydantic model into a JSON schema.
# This schema tells the LLM what kind of JSON we expect.

jobd_schema = JobD.model_json_schema()


# ============================================================
# 4. EXTRACTING INFORMATION FROM THE JOB DESCRIPTION
# ============================================================

# Here we instruct the LLM to behave like an HR assistant.
# It reads the job description and extracts useful information.
#
# We also give it the JSON schema so that the response
# follows the structure defined in our JobD model.

system_prompt = f"""
You are an expert HR assistant.

Your job is to analyze job descriptions and extract
structured information from them.

Return ONLY valid JSON matching this schema:

{jobd_schema}

IMPORTANT:
Do NOT return the schema itself.
Do NOT return fields like "properties", "title" or "type".
Fill the schema with actual information extracted from the job description.

If minimum experience is not mentioned, return null.
If information for a list is missing, return an empty list.
Do not invent information.
"""


# This is the actual job description we want the LLM to analyze.

user_prompt = f"""
Analyze the following job description:

{job_description}
"""


# Chat completion APIs expect messages in this format.
# The system message contains instructions, while the user
# message contains the actual content to be analyzed.

message_system = {
    "role": "system",
    "content": system_prompt
}

message_user = {
    "role": "user",
    "content": user_prompt
}

messages = [message_system, message_user]


# Asking the model to return its answer in JSON format.
response_format = {
    "type": "json_object"
}


# Making our first LLM API call.
# The model reads the job description and extracts its details.

response = client.chat.completions.create(
    model=model,
    messages=messages,
    response_format=response_format
)


# Getting the actual response generated by the model.
answer = response.choices[0].message.content

raw_json = answer

# Converting the JSON string into a Python dictionary.
job_data = json.loads(raw_json)


# Validating the extracted information using Pydantic.
# This makes sure the data follows our JobD structure.

job = JobD(**job_data)


# Just checking a couple of extracted fields to see
# whether the job description was parsed correctly.

print("Minimum Experience:", job.minimum_experience)
print("Education Requirements:", job.education_requirements)


# ============================================================
# 5. DEFINING THE RESUME DATA STRUCTURE
# ============================================================

# Now we need a structure for candidate information.
#
# A resume can contain multiple experiences, so we create
# a separate Experience model to store each work experience.

class Experience(BaseModel):
    company: str | None = None
    role: str | None = None
    duration: str | None = None
    description: str | None = None
    skills_used: list[str] = Field(default_factory=list)


# This model stores the complete information about a candidate.
# It includes personal details, skills, education, projects,
# certifications and previous work experience.

class Resume(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None

    total_experience_years: float | None = None

    skills: list[str] = Field(default_factory=list)
    experiences: list[Experience] = Field(default_factory=list)
    education: list[str] = Field(default_factory=list)
    projects: list[str] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)


# Generating a JSON schema from our Resume model.
# We will provide this schema to the LLM when parsing resumes.

resume_schema = Resume.model_json_schema()


# ============================================================
# 6. DEFINING THE FINAL MATCH RESULT
# ============================================================

# This model stores the result of comparing a candidate
# against the job requirements.
#
# Score represents the overall matching percentage.
# Details contains the explanation behind that score.

class MatchResult(BaseModel):
    score: float
    details: dict


# ============================================================
# 7. PARSING INFORMATION FROM A RESUME
# ============================================================

# This function takes the text extracted from a resume
# and asks the LLM to convert it into structured information.
#
# Instead of manually searching for skills or experience,
# we let the LLM understand the resume based on its meaning.

def parse_resume(resume_text):

    system_prompt = f"""
    You are an expert resume parser.

    Extract information from the resume based on its meaning,
    not only based on exact section headings.

    Different resumes may use different headings.

    For example:
    - Experience
    - Professional Experience
    - Work History
    - Employment
    - Internships

    These may all contain relevant experience.

    Skills may also appear in the skills section, work experience,
    internships or projects.

    Return ONLY valid JSON matching this schema:

    {resume_schema}

    Important rules:

    1. Do not invent information.
    2. If a value is not available, return null.
    3. If a list has no information, return an empty list.
    4. Include internships inside experiences.
    5. Extract skills mentioned across the entire resume.
    """

    # Sending the actual resume content to the LLM.

    user_prompt = f"""
    Parse the following resume:

    {resume_text}
    """

    message_system = {
        "role": "system",
        "content": system_prompt
    }

    message_user = {
        "role": "user",
        "content": user_prompt
    }

    messages = [message_system, message_user]

    response_format = {
        "type": "json_object"
    }

    # LLM CALL 1:
    # The model reads the resume and extracts candidate information.

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        response_format=response_format
    )

    raw_output = response.choices[0].message.content

    # Converting the response into a Python dictionary.
    data = json.loads(raw_output)

    # Validating the extracted information.
    resume = Resume(**data)

    return resume


# ============================================================
# 8. READING PDF AND DOCX RESUMES
# ============================================================

# Resumes can come in different formats.
# Before sending them to the LLM, we need to extract their text.
#
# These two functions handle the most common formats:
# PDF and DOCX.


# Extracting text from PDF files.

def read_pdf(file_path):

    reader = PdfReader(file_path)

    text = ""

    # Going through every page because a resume
    # might contain more than one page.

    for page in reader.pages:

        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"

    return text


# Extracting text from Word documents.

def read_docx(file_path):

    document = Document(file_path)

    text = ""

    # Reading normal paragraphs from the document.

    for paragraph in document.paragraphs:

        if paragraph.text.strip():
            text += paragraph.text + "\n"

    # Some resumes use tables for skills, education
    # or work experience, so we extract those as well.

    for table in document.tables:

        for row in table.rows:

            for cell in row.cells:

                if cell.text.strip():
                    text += cell.text + "\n"

    return text


# This function checks the file extension and decides
# which extraction function should be used.

def read_resume(file_path):

    if file_path.suffix.lower() == ".pdf":
        return read_pdf(file_path)

    elif file_path.suffix.lower() == ".docx":
        return read_docx(file_path)

    else:
        return None


# ============================================================
# 9. COMPARING A RESUME WITH THE JOB DESCRIPTION
# ============================================================

# This function compares the structured job requirements
# with the structured information extracted from a candidate.
#
# The LLM checks matching skills, missing skills,
# experience requirements and overall suitability.

def final_score(job, resume):

    # Creating a schema for the final comparison result.
    match_schema = MatchResult.model_json_schema()

    prompt = f"""
    You are an HR recruiter.

    Compare the candidate's resume with the job description.

    JOB DESCRIPTION:
    {job.model_dump_json(indent=2)}

    CANDIDATE RESUME:
    {resume.model_dump_json(indent=2)}

    Return JSON matching this schema:

    {match_schema}

    Give me:

    1. Candidate name
    2. Matching skills
    3. Missing important skills
    4. Whether experience requirement is met
    5. Overall match percentage from 0 to 100
    6. A short final verdict

    Keep the response concise and easy to read.
    """

    message = {
        "role": "user",
        "content": prompt
    }

    messages = [message]

    response_format = {
        "type": "json_object"
    }

    # LLM CALL 2:
    # The model compares the candidate against the job requirements
    # and generates a score along with an explanation.

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        response_format=response_format
    )

    data = json.loads(response.choices[0].message.content)

    # Validating the final score and comparison details.
    return MatchResult(**data)


# ============================================================
# 10. PROCESSING ALL RESUMES IN THE FOLDER
# ============================================================

# Now that all our functions are ready, we can start
# processing multiple resumes automatically.
#
# All resumes should be placed inside a folder named "resumes".
#
# Each resume goes through two LLM calls:
# 1. Extract candidate information.
# 2. Compare the candidate with the job description.

resume_folder = Path("resumes")

# This list will store the final results of every candidate.
all_results = []


# Going through every file present in the resumes folder.

for file_path in resume_folder.iterdir():

    # We only want PDF and DOCX files.
    # Other file formats will be ignored.

    if file_path.suffix.lower() not in [".pdf", ".docx"]:
        continue

    print("\nProcessing:", file_path.name)

    # STEP 1:
    # Extracting text from the resume.

    resume_text = read_resume(file_path)

    if not resume_text or not resume_text.strip():
        print("No readable text found. Skipping this file.")
        continue

    # STEP 2:
    # Converting the raw resume text into structured information.
    # This makes it easier to compare candidates.

    parsed_resume = parse_resume(resume_text)

    # Giving the API a short break before the next request.
    # This helps avoid sending requests too quickly.

    time.sleep(5)

    # STEP 3:
    # Comparing the candidate's structured resume with the job.
    # The model returns a score and matching details.

    result = final_score(job, parsed_resume)

    # Another short delay before processing the next candidate.

    time.sleep(5)

    print("Score:", result.score)

    # Storing the candidate's name, score and comparison details.
    # We will use this information later to rank everyone.

    all_results.append({
        "name": parsed_resume.name,
        "score": result.score,
        "details": result.details
    })


# ============================================================
# 11. RANKING THE CANDIDATES
# ============================================================

# At this point, all candidates have been processed.
#
# Now we sort the results based on their matching percentage.
# reverse=True puts the highest-scoring candidates first.

all_results.sort(
    key=lambda candidate: candidate["score"],
    reverse=True
)


# Picking the two highest-scoring candidates.

top_2 = all_results[:2]

# Picking the two lowest-scoring candidates.
# Note: When there are fewer than two candidates,
# Python simply returns whatever is available.

worst_2 = all_results[-2:]


# ============================================================
# 12. DISPLAYING THE FINAL RESULTS
# ============================================================

print("\nTOP 2 CANDIDATES")

for candidate in top_2:

    print(
        candidate["name"],
        "-",
        candidate["score"],
        "%"
    )

    # Showing why this candidate received the score.

    print(candidate["details"])


print("\nLOWEST 2 CANDIDATES")

for candidate in worst_2:

    print(
        candidate["name"],
        "-",
        candidate["score"],
        "%"
    )

    print(candidate["details"])


# ============================================================
# PROJECT EXPLANATION - HOW EVERYTHING WORKS
# ============================================================

"""
WHAT DOES THIS PROJECT DO?

This project automates the initial resume screening process.

Normally, an HR recruiter has to open every resume,
read it manually, check the candidate's skills and experience,
and decide whether the person matches a particular job.

Here, we use an LLM to automate most of that work.


HOW DOES THE PROJECT WORK?

1. JOB DESCRIPTION ANALYSIS
   First, we provide a job description.
   The LLM reads it and extracts important information such as
   required skills, preferred skills, education and responsibilities.

   Pydantic makes sure the extracted information follows
   the structure we have defined.


2. RESUME READING
   We place multiple resumes inside a folder named "resumes".

   The application supports PDF and DOCX files.
   PyPDF extracts text from PDF files, while python-docx
   extracts paragraphs and tables from Word documents.


3. RESUME PARSING
   The extracted resume text is sent to the LLM.

   The LLM identifies candidate information such as:
   - Name and contact details
   - Technical skills
   - Previous experience and internships
   - Education
   - Projects
   - Certifications

   Pydantic validates the response and converts it
   into a structured Resume object.


4. RESUME AND JOB MATCHING
   Once the resume is parsed, we send both the job requirements
   and candidate information to the LLM.

   The model checks how well the candidate matches the role.

   It returns:
   - Matching skills
   - Missing important skills
   - Experience requirement status
   - Overall matching percentage
   - Final recruitment verdict


5. PROCESSING MULTIPLE RESUMES
   The application automatically goes through every PDF
   and DOCX file inside the resumes folder.

   Each candidate goes through the same parsing and matching process.

   We also add a small delay between API calls to avoid
   sending requests too quickly.


6. CANDIDATE RANKING
   After processing all resumes, we sort candidates
   according to their matching percentage.

   The application then displays:
   - Top 2 candidates
   - Lowest 2 candidates

   This makes it easier for recruiters to identify
   potentially suitable candidates quickly.


TECHNOLOGIES USED

1. Python
   Used to build the complete application and manage its workflow.

2. Groq API
   Used to connect the application with the language model.

3. OpenAI GPT-OSS-120B
   The model used for understanding job descriptions,
   parsing resumes and comparing candidates.

4. Pydantic
   Used to define data structures, generate JSON schemas
   and validate the LLM responses.

5. PyPDF
   Used to extract text from PDF resumes.

6. python-docx
   Used to extract text from Word documents.

7. python-dotenv
   Used to securely load the API key from the .env file.

8. JSON
   Used to convert and exchange structured information
   between Python and the LLM.


IN SIMPLE WORDS:

Job Description
       |
       v
LLM extracts job requirements
       |
       v
Structured Job Data
       |
       |
       v
Resume Folder (Multiple Resumes)
       |
       v
Extract text from PDF / DOCX
       |
       v
LLM parses each resume
       |
       v
Structured Candidate Data
       |
       v
LLM compares candidate with job
       |
       v
Matching Score + Explanation
       |
       v
Rank all candidates
       |
       v
Display Top 2 and Lowest 2


IMPORTANT NOTE:

The matching percentage is an LLM-generated estimate,
not a scientifically validated probability of job success.

The system should be used to assist recruiters,
not to make final hiring decisions automatically.
Human review is still important.
"""
