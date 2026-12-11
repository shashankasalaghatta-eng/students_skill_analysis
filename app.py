import os
import sqlite3
import hashlib
import secrets
from datetime import datetime

import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

# ============================================================
# STUDENT SKILL GAP ANALYSER
# ============================================================

st.set_page_config(
    page_title="SkillTrack | Student Skill Gap Analyser",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_DIR = os.path.join(BASE_DIR, "database")
os.makedirs(DB_DIR, exist_ok=True)
DB_PATH = os.path.join(DB_DIR, "skill_gap.db")

SKILLS = [
    "Machine Learning",
    "Computer Networks",
    "Cloud Computing",
    "Software Engineering and Project Management System",
    "Research Methodology & IPR",
    "Environmental Studies"
]

LEVELS = {"Beginner": 1, "Intermediate": 2, "Advanced": 3}
LEVEL_NAMES = {v: k for k, v in LEVELS.items()}

CAREERS = {
    "Machine Learning Engineer": {
        "Machine Learning": 3,
        "Computer Networks": 1,
        "Cloud Computing": 2,
        "Software Engineering and Project Management System": 2
    },
    "Cloud Engineer": {
        "Cloud Computing": 3,
        "Computer Networks": 3,
        "Software Engineering and Project Management System": 2,
        "Machine Learning": 1
    },
    "Software Developer": {
        "Software Engineering and Project Management System": 3,
        "Computer Networks": 2,
        "Cloud Computing": 2,
        "Machine Learning": 2
    },
    "Research Analyst": {
        "Research Methodology & IPR": 3,
        "Machine Learning": 2,
        "Environmental Studies": 1
    },
    "Environmental Analyst": {
        "Environmental Studies": 3,
        "Research Methodology & IPR": 2,
        "Computer Networks": 1
    }
}

RESOURCES = {
    "Machine Learning": [
        ("Google Machine Learning Crash Course", "https://developers.google.com/machine-learning/crash-course"),
        ("Scikit-learn Documentation", "https://scikit-learn.org/stable/")
    ],
    "Computer Networks": [
        ("Cisco Networking Academy", "https://www.netacad.com/"),
        ("Computer Networks Tutorials", "https://www.geeksforgeeks.org/computer-network-tutorials/")
    ],
    "Cloud Computing": [
        ("AWS Skill Builder", "https://skillbuilder.aws/"),
        ("Microsoft Learn Azure", "https://learn.microsoft.com/en-us/azure/")
    ],
    "Software Engineering and Project Management System": [
        ("Atlassian Agile Tutorials", "https://www.atlassian.com/agile"),
        ("Software Engineering Tutorials", "https://www.geeksforgeeks.org/software-engineering/")
    ],
    "Research Methodology & IPR": [
        ("WIPO Intellectual Property", "https://www.wipo.int/"),
        ("Shodhganga Research Repository", "https://shodhganga.inflibnet.ac.in/")
    ],
    "Environmental Studies": [
        ("UN Environment Programme", "https://www.unep.org/"),
        ("National Geographic Education", "https://education.nationalgeographic.org/")
    ]
}

# ============================================================
# QUESTION BANK
# FORMAT: Question|Option A|Option B|Option C|Option D|Answer
# 25 QUESTIONS PER SUBJECT = 150 QUESTIONS
# ============================================================

RAW_QUESTIONS = {

"Machine Learning": [
"What is Machine Learning?|A field of AI that learns patterns from data|A type of computer hardware|A database language|A networking device|A",
"Which learning method uses labelled training data?|Unsupervised learning|Supervised learning|Reinforcement learning|Random learning|B",
"Which algorithm is commonly used for classification?|Linear Regression|K-Means|Decision Tree|PCA|C",
"What is regression used to predict?|Continuous numerical values|Only text labels|Network addresses|Database tables|A",
"Which algorithm groups similar data points?|Linear Regression|K-Means|Naive Bayes|Decision Tree|B",
"What is overfitting?|Model performs well only on training data|Model has no parameters|Data is deleted|Model never trains|A",
"What is a training dataset?|Data used to train a model|Data used only for display|A database backup|A testing report|A",
"What is a test dataset used for?|Training the model|Evaluating model performance|Deleting features|Changing labels|B",
"What does accuracy measure?|Correct predictions divided by total predictions|Number of columns|Training time only|Dataset size|A",
"Which library is widely used for machine learning in Python?|Scikit-learn|Tkinter|Pygame|BeautifulSoup|A",
"What is a feature in machine learning?|An input variable|A predicted result only|A programming error|A database password|A",
"What is a target variable?|The value to be predicted|A missing file|A training algorithm|A software licence|A",
"What is classification?|Predicting categories or classes|Predicting only continuous values|Sorting files|Compressing data|A",
"What is unsupervised learning?|Learning from unlabelled data|Learning only from labelled data|Manual programming|Hardware installation|A",
"Which algorithm is based on Bayes theorem?|Naive Bayes|K-Means|KNN only|Linear Regression|A",
"What does KNN stand for?|K-Nearest Neighbors|Known Network Node|Kernel Number Notation|Key Neural Network|A",
"What is a confusion matrix?|A table comparing actual and predicted classes|A database schema|A network diagram|A software schedule|A",
"What does precision measure?|Correct positive predictions among predicted positives|Total training rows|Number of features|Model execution time|A",
"What does recall measure?|Correct positive predictions among actual positives|Total number of classes|Dataset memory|Training speed|A",
"What is cross-validation used for?|Evaluating model performance across data splits|Deleting training data|Creating a website|Encrypting files|A",
"What is feature scaling?|Adjusting feature values to comparable ranges|Removing all features|Changing class names|Increasing dataset rows|A",
"Which technique helps reduce overfitting?|Regularization|Adding random errors|Removing test data|Ignoring validation|A",
"What is a neural network inspired by?|The human brain|A file system|A router|A spreadsheet|A",
"What is reinforcement learning based on?|Rewards and penalties|Only labelled images|Database queries|Manual sorting|A",
"What does PCA help with?|Dimensionality reduction|Password management|Network routing|Web hosting|A"
],

"Computer Networks": [
"What does LAN stand for?|Local Area Network|Large Access Node|Logical Area Number|Long Area Network|A",
"Which protocol provides reliable data delivery?|UDP|TCP|ARP|ICMP|B",
"What does IP stand for?|Internet Protocol|Internal Program|Integrated Port|Internet Process|A",
"How many layers are in the OSI model?|4|5|7|8|C",
"Which device forwards packets between networks?|Hub|Router|Repeater|Modem only|B",
"What does DNS do?|Translates domain names into IP addresses|Encrypts files|Assigns MAC addresses|Creates websites|A",
"Which protocol automatically assigns IP addresses?|FTP|SMTP|DHCP|HTTP|C",
"Which address identifies a network interface at the data-link layer?|IP address|MAC address|Port number|URL|B",
"Which protocol is connectionless?|TCP|UDP|HTTPS|SSH|B",
"What is the default port number for HTTP?|21|25|80|443|C",
"What is the default port number for HTTPS?|20|53|110|443|D",
"Which OSI layer handles routing?|Physical|Data Link|Network|Presentation|C",
"What is the main purpose of a switch?|Connect devices within a LAN|Translate domain names|Assign IP addresses|Provide web hosting|A",
"Which command checks network reachability?|mkdir|ping|copy|format|B",
"What does URL stand for?|Uniform Resource Locator|Universal Routing Link|Unified Record List|User Reference Location|A",
"Which protocol is used to transfer web pages?|HTTP|SMTP|FTP|ARP|A",
"What is a subnet mask used for?|Identifying network and host portions of an IP address|Encrypting data|Finding a website title|Creating passwords|A",
"Which protocol is commonly used to send email?|SMTP|HTTP|DHCP|ARP|A",
"What does FTP stand for?|File Transfer Protocol|Fast Transport Program|File Tracking Process|Fixed Transfer Port|A",
"What is a firewall used for?|Filtering network traffic based on security rules|Increasing screen brightness|Editing documents|Compressing images|A",
"What is bandwidth?|Data transfer capacity of a connection|Physical cable length|Number of computers only|IP address size|A",
"What is packet switching?|Sending data in smaller packets|Sending only analogue signals|Storing files permanently|Creating passwords|A",
"Which topology connects devices to a central device?|Bus|Ring|Star|Mesh only|C",
"What is IPv6 address length?|32 bits|64 bits|128 bits|256 bits|C",
"What does the TCP three-way handshake establish?|A TCP connection|A DNS record|A wireless password|A file transfer|A"
],

"Cloud Computing": [
"What is cloud computing?|Providing computing services over the internet|Using only local storage|A programming language|A network cable|A",
"Which is an example of cloud storage?|Amazon S3|Keyboard|RAM chip|Local printer|A",
"What does IaaS stand for?|Infrastructure as a Service|Internet as a System|Information as a Software|Internal Application Service|A",
"What does PaaS stand for?|Platform as a Service|Program as a System|Private Application Storage|Protocol as a Service|A",
"What does SaaS stand for?|Software as a Service|Storage as a System|Security as a Service|Server as a Software|A",
"Which is a cloud service provider?|Amazon Web Services|Microsoft Word only|Notepad|Paint|A",
"What is scalability in cloud computing?|Ability to increase or decrease resources|Deleting user accounts|Changing a password|Formatting a hard disk|A",
"What is elasticity?|Automatically adjusting resources according to demand|Making a screen flexible|Compressing files|Changing IP addresses|A",
"What is a virtual machine?|A software-based computer environment|A physical keyboard|A network protocol|A database query|A",
"What is virtualization?|Creating virtual versions of computing resources|Printing documents|Writing HTML|Encrypting emails|A",
"What is a public cloud?|Cloud infrastructure available to multiple customers|A computer used by one person only|A private USB drive|An offline database|A",
"What is a private cloud?|Cloud infrastructure dedicated to one organization|A public website|A shared printer|A local text editor|A",
"What is a hybrid cloud?|Combination of public and private cloud environments|Only a public cloud|Only local storage|A wireless network|A",
"What is cloud deployment?|Making an application available in a cloud environment|Deleting application code|Changing a file extension|Creating a spreadsheet|A",
"What does AWS stand for?|Amazon Web Services|Advanced Web Software|Automated Wireless System|Application Work Storage|A",
"What is an availability zone?|An isolated location within a cloud region|A programming variable|A database table|A type of password|A",
"What is a cloud region?|A geographical area containing cloud infrastructure|A website theme|A user account|A network cable|A",
"What is serverless computing?|Running code without managing servers directly|Computing without electricity|Using no software|Using only local computers|A",
"What is load balancing?|Distributing workloads across multiple resources|Deleting unused files|Changing passwords|Compressing databases|A",
"What is cloud backup?|Storing copies of data in cloud storage|Deleting old data|Formatting a server|Changing a domain name|A",
"What is multi-tenancy?|Multiple customers sharing cloud infrastructure securely|One user having multiple keyboards|Using multiple browsers|Connecting two printers|A",
"What is an SLA?|Service Level Agreement|Software Login Application|System Link Address|Server Location Area|A",
"What is cloud monitoring?|Tracking cloud resource performance and health|Changing a computer wallpaper|Writing source code|Creating a logo|A",
"What is an API used for in cloud services?|Allowing software systems to communicate|Cleaning a monitor|Formatting a disk|Changing screen size|A",
"What is cloud security concerned with?|Protecting cloud data, applications and infrastructure|Increasing internet advertisements|Designing websites only|Changing file names|A"
],

"Software Engineering and Project Management System": [
"What is software engineering?|Systematic development and maintenance of software|Only writing HTML|Computer hardware repair|Data entry|A",
"What is SDLC?|Software Development Life Cycle|System Data Link Control|Software Design Logic Code|System Development Local Computer|A",
"Which is a phase of SDLC?|Requirement analysis|Keyboard cleaning|Monitor replacement|Cable testing only|A",
"What is the purpose of requirement analysis?|Understanding stakeholder needs|Deleting source code|Installing hardware|Changing passwords|A",
"What is a software prototype?|An early model of a proposed system|The final database backup|A network cable|A programming language|A",
"Which model follows sequential development phases?|Waterfall model|Spiral model only|Agile only|Prototype only|A",
"What is Agile development?|Iterative and incremental software development|A one-time hardware setup|A database backup method|A network protocol|A",
"What is Scrum?|An Agile framework|A programming language|A database engine|An operating system|A",
"What is a sprint in Scrum?|A time-boxed development period|A software licence|A database table|A testing tool only|A",
"Who prioritizes items in the product backlog?|Product Owner|Network Administrator|End User only|Database Server|A",
"What is a Gantt chart used for?|Displaying project tasks and schedules|Writing source code|Encrypting files|Testing network speed|A",
"What is project scope?|The work and deliverables included in a project|The size of a monitor|The number of keyboards|The internet speed|A",
"What is a project milestone?|A significant point in project progress|A source code error|A database password|A network device|A",
"What is risk management?|Identifying and responding to project risks|Ignoring project problems|Deleting project files|Changing programming language|A",
"What is software testing?|Checking software for defects and expected behaviour|Designing a logo only|Installing a printer|Writing a project title|A",
"What is unit testing?|Testing individual components or units|Testing the entire organization|Testing internet speed|Testing a keyboard|A",
"What is integration testing?|Testing interactions between combined components|Testing only one variable|Testing the monitor|Testing a network cable|A",
"What is regression testing?|Checking that changes have not broken existing functionality|Deleting old test cases|Changing user passwords|Creating a project schedule|A",
"What is version control used for?|Tracking changes in source code|Increasing CPU speed|Managing electricity|Creating presentations|A",
"Which tool is commonly used for version control?|Git|Paint|Calculator|Notepad only|A",
"What is a use case?|A description of interaction between an actor and a system|A database password|A coding error|A network address|A",
"What is a software requirement specification?|A document describing software requirements|A user photograph|A hardware invoice|A network cable diagram only|A",
"What is project management?|Planning and controlling project work|Only writing code|Only designing graphics|Only purchasing hardware|A",
"What is a critical path?|The longest dependent task path determining minimum project duration|A shortcut in source code|A network cable route|A database query|A",
"What is maintenance in software engineering?|Modifying software after delivery|Deleting the entire system|Buying a new keyboard|Changing the project name|A"
],

"Research Methodology & IPR": [
"What is research?|Systematic investigation to discover or verify knowledge|Random guessing|Only copying information|A computer network|A",
"What is research methodology?|The systematic approach used to conduct research|A programming language|A database format|A hardware device|A",
"What is a research problem?|An issue or question that requires investigation|A computer virus|A software licence|A network address|A",
"What is a hypothesis?|A testable proposed explanation|A final certificate|A random file|A database password|A",
"What is primary data?|Data collected directly by the researcher|Previously published data only|A copied report|A software manual|A",
"What is secondary data?|Data already collected by another source|Data collected only through experiments|A new interview|A live observation only|A",
"Which is a primary data collection method?|Interview|Published textbook|Government report|Research article review|A",
"What is a sample in research?|A subset of a population|The entire universe|A computer program|A project schedule|A",
"What is a population in research?|The complete group being studied|A single questionnaire|A sample result|A research title|A",
"What is a literature review?|A critical study of existing research|A list of computer parts|A project budget|A programming test|A",
"What is qualitative research?|Research focused on non-numerical information|Research using only numerical data|A database backup|A network test|A",
"What is quantitative research?|Research involving numerical data and analysis|Research using only opinions|A software update|A patent application|A",
"What is plagiarism?|Presenting another person's work as your own|Citing a source correctly|Collecting original data|Writing a hypothesis|A",
"What is a citation?|Acknowledging the source of information|Deleting a reference|Changing a research title|A data table|A",
"What is a research abstract?|A brief summary of a research work|A list of all passwords|A full textbook|A software programme|A",
"What does IPR stand for?|Intellectual Property Rights|Internet Protocol Routing|Internal Project Report|Information Processing Rules|A",
"What is a patent?|A legal right granted for an invention|A general website|A research questionnaire|A software bug|A",
"What does copyright protect?|Original literary and artistic works|Only physical buildings|Internet speed|A network address|A",
"What is a trademark?|A sign identifying goods or services|A research method|A computer algorithm only|A data collection form|A",
"What is industrial design protection concerned with?|Visual appearance of a product|A product's internet connection|A software password|A research sample|A",
"What is a questionnaire?|A set of questions used to collect information|A type of patent|A computer processor|A network protocol|A",
"What is peer review?|Evaluation of research by experts in the field|Checking computer hardware|A project payment|A website design method|A",
"What is informed consent?|Voluntary agreement after receiving relevant information|Automatic data deletion|A software licence|A research conclusion|A",
"What is a research variable?|A characteristic that can take different values|A fixed page number|A patent certificate|A computer cable|A",
"What is the purpose of a bibliography?|Listing sources consulted or cited|Listing computer components|Storing passwords|Recording network traffic|A"
],

"Environmental Studies": [
"What is the environment?|Surroundings including living and non-living components|Only buildings|Only computers|Only roads|A",
"What is an ecosystem?|Interaction between organisms and their environment|A computer network|A software application|A transport system|A",
"What are biotic components?|Living components of an ecosystem|Non-living components|Only minerals|Only water|A",
"What are abiotic components?|Non-living environmental components|Plants only|Animals only|Microorganisms only|A",
"What is biodiversity?|Variety of life forms|Amount of rainfall only|Number of buildings|Internet connectivity|A",
"What is deforestation?|Large-scale removal of forests|Planting more trees|Water conservation|Recycling paper|A",
"What is the greenhouse effect?|Warming caused by heat-trapping gases|Cooling caused by rainfall|Ozone formation only|Soil erosion|A",
"Which gas is a major greenhouse gas?|Carbon dioxide|Oxygen|Argon|Neon|A",
"What is global warming?|Long-term rise in Earth's average temperature|Daily weather change|Ocean tides|Soil formation|A",
"What is climate change?|Long-term changes in climate patterns|A single rainy day|A short power cut|A daily temperature reading|A",
"What is renewable energy?|Energy from naturally replenished sources|Energy from finite fossil fuels only|Energy from plastic waste only|Energy from batteries only|A",
"Which is a renewable energy source?|Solar energy|Coal|Petroleum|Natural gas|A",
"What is sustainable development?|Meeting present needs without compromising future generations|Using all resources immediately|Stopping all development|Increasing waste production|A",
"What is the 3R principle?|Reduce, Reuse, Recycle|Read, Record, Repeat|Repair, Remove, Replace|Run, Rest, Return|A",
"What is water conservation?|Using and managing water carefully|Wasting clean water|Increasing water pollution|Removing all rivers|A",
"What is air pollution?|Contamination of the atmosphere|Cleaning the atmosphere|Planting trees|Rainwater harvesting|A",
"What is water pollution?|Contamination of water bodies|Water purification|Groundwater recharge|Water conservation|A",
"What is soil erosion?|Removal of topsoil by wind or water|Formation of clouds|Growth of forests|Water filtration|A",
"What is the ozone layer important for?|Absorbing much of the Sun's harmful ultraviolet radiation|Producing fossil fuels|Creating rainfall|Increasing soil fertility|A",
"What is an endangered species?|A species facing a high risk of extinction|A species found everywhere|A newly planted crop|A domestic animal only|A",
"What is rainwater harvesting?|Collecting and storing rainwater|Discharging sewage|Burning waste|Removing groundwater|A",
"What is composting?|Decomposition of organic waste into useful material|Burning plastic|Dumping chemicals|Producing petrol|A",
"What is noise pollution?|Unwanted or excessive sound|Clean drinking water|Soil fertility|Solar radiation|A",
"What is e-waste?|Discarded electrical and electronic equipment|Food waste|Garden waste|Paper waste only|A",
"What is the main aim of environmental conservation?|Protecting natural resources and ecosystems|Increasing pollution|Destroying habitats|Wasting energy|A"
]
}

# ============================================================
# CONVERT AND VALIDATE QUESTION BANK
# ============================================================

# Convert and validate the question bank.
QUESTION_BANK = {}

for skill, items in RAW_QUESTIONS.items():
    valid_questions = []

    for item in items:
        parts = [part.strip() for part in item.split("|")]

        # Each question must have:
        # 1 question + 4 options + 1 correct answer
        if len(parts) == 6 and parts[5] in ["A", "B", "C", "D"]:
            valid_questions.append(tuple(parts))

    QUESTION_BANK[skill] = valid_questions

# Display question counts for debugging.
print("\nQUESTION BANK CHECK")
for skill in SKILLS:
    count = len(QUESTION_BANK.get(skill, []))
    print(f"{skill}: {count} questions")

    if count != 25:
        raise ValueError(
            f"{skill} has {count} valid questions. Exactly 25 are required."
        )

# ============================================================
# DATABASE
# ============================================================

def db():
    return sqlite3.connect(DB_PATH, check_same_thread=False)


def init_db():
    with db() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS students(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            usn TEXT UNIQUE NOT NULL,
            branch TEXT NOT NULL,
            semester TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TEXT DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS questions(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            skill TEXT NOT NULL,
            question TEXT NOT NULL,
            option_a TEXT NOT NULL,
            option_b TEXT NOT NULL,
            option_c TEXT NOT NULL,
            option_d TEXT NOT NULL,
            correct_answer TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS assessments(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_usn TEXT NOT NULL,
            skill TEXT NOT NULL,
            correct INTEGER NOT NULL,
            total INTEGER NOT NULL,
            score REAL NOT NULL,
            level TEXT NOT NULL,
            date TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS career_requirements(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            career TEXT NOT NULL,
            skill TEXT NOT NULL,
            required_level INTEGER NOT NULL,
            UNIQUE(career, skill)
        );

        CREATE TABLE IF NOT EXISTS student_selected_skills(
            student_usn TEXT NOT NULL,
            skill TEXT NOT NULL,
            career TEXT NOT NULL DEFAULT '',
            PRIMARY KEY(student_usn, skill)
        );
        """)

        student_columns = {
            row[1] for row in conn.execute(
                "PRAGMA table_info(students)"
            ).fetchall()
        }

        if "created_at" not in student_columns:
            conn.execute(
                "ALTER TABLE students ADD COLUMN created_at TEXT DEFAULT ''"
            )

        selected_columns = {
            row[1] for row in conn.execute(
                "PRAGMA table_info(student_selected_skills)"
            ).fetchall()
        }

        if "career" not in selected_columns:
            conn.execute(
                "ALTER TABLE student_selected_skills "
                "ADD COLUMN career TEXT NOT NULL DEFAULT ''"
            )

        placeholders = ",".join("?" for _ in SKILLS)

        conn.execute(
            f"DELETE FROM questions WHERE skill NOT IN ({placeholders})",
            SKILLS
        )

        # Remove the extra question from the earlier Machine Learning bank.
        conn.execute(
            "DELETE FROM questions WHERE skill=? AND question=?",
            ("Machine Learning", "What is a model in machine learning?")
        )

        # Seed questions only when the subject has no questions.
        # Faculty-added questions are preserved on later restarts.
        for skill in SKILLS:
            count = conn.execute(
                "SELECT COUNT(*) FROM questions WHERE skill=?",
                (skill,)
            ).fetchone()[0]

            if count == 0:
                for question in QUESTION_BANK[skill]:
                    conn.execute("""
                        INSERT INTO questions
                        (skill, question, option_a, option_b,
                         option_c, option_d, correct_answer)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (skill, *question))

        # Add default career requirements without overwriting faculty edits.
        for career, requirements in CAREERS.items():
            for skill, level in requirements.items():
                conn.execute("""
                    INSERT OR IGNORE INTO career_requirements
                    (career, skill, required_level)
                    VALUES (?, ?, ?)
                """, (career, skill, level))


init_db()

# ============================================================
# PASSWORD SECURITY
# ============================================================

def password_hash(password, salt=None):
    salt = salt or secrets.token_hex(16)

    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        180000
    ).hex()

    return f"{salt}${digest}"


def verify_password(password, stored):
    try:
        if "$" not in stored:
            old_hash = hashlib.sha256(password.encode()).hexdigest()
            return secrets.compare_digest(old_hash, stored)

        salt, _ = stored.split("$", 1)

        return secrets.compare_digest(
            password_hash(password, salt),
            stored
        )

    except Exception:
        return False

# ============================================================
# DESIGN
# ============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: #f5f7fc;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#101a35 0%,#17264b 100%);
}

[data-testid="stSidebar"] * {
    color: #edf2ff !important;
}

h1, h2, h3 {
    font-family: 'Manrope', sans-serif !important;
    color: #152342;
}

.hero {
    background: linear-gradient(120deg,#17264b,#3656a5 58%,#6b7fe0);
    color: white;
    padding: 30px 34px;
    border-radius: 22px;
    margin-bottom: 22px;
    box-shadow: 0 14px 34px rgba(37,61,125,.15);
}

.hero-title {
    font-size: 32px;
    font-weight: 800;
    margin: 8px 0;
}

.hero-kicker {
    text-transform: uppercase;
    letter-spacing: 2px;
    font-size: 11px;
    font-weight: 700;
    opacity: .8;
}

.hero-sub {
    opacity: .9;
}

.hero * {
    color: white !important;
}

.panel {
    background: white;
    padding: 20px 22px;
    border: 1px solid #e7ebf4;
    border-radius: 16px;
    box-shadow: 0 5px 18px rgba(26,45,86,.045);
    margin-bottom: 14px;
}

.small-muted {
    color: #71809d;
    font-size: 13px;
}

div.stButton > button,
div.stFormSubmitButton > button {
    background: #c6384b !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 700;
    min-height: 42px;
}

div.stButton > button:hover,
div.stFormSubmitButton > button:hover {
    background: #a92e40 !important;
}

[data-baseweb="tag"] {
    background: #3656a5 !important;
    color: white !important;
}

[data-baseweb="tag"] span {
    color: white !important;
}

[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e7ebf4;
    padding: 15px 17px;
    border-radius: 15px;
}
</style>
""", unsafe_allow_html=True)


def hero(title, subtitle, kicker="SKILLTRACK • STUDENT DEVELOPMENT"):
    st.markdown(f"""
    <div class="hero">
        <div class="hero-kicker">{kicker}</div>
        <div class="hero-title">{title}</div>
        <div class="hero-sub">{subtitle}</div>
    </div>
    """, unsafe_allow_html=True)


def section_title(title, caption=None):
    st.markdown(f"### {title}")

    if caption:
        st.caption(caption)

# ============================================================
# ACCOUNT FUNCTIONS
# ============================================================

def register_student(name, usn, branch, semester, email, password):
    with db() as conn:
        conn.execute("""
            INSERT INTO students
            (name, usn, branch, semester, email, password, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            name.strip(),
            usn.strip().upper(),
            branch,
            semester,
            email.strip().lower(),
            password_hash(password),
            datetime.now().strftime("%Y-%m-%d %H:%M")
        ))


def login_student(email, password):
    with db() as conn:
        row = conn.execute("""
            SELECT name, usn, branch, semester, email, password
            FROM students
            WHERE email=?
        """, (email.strip().lower(),)).fetchone()

    if row and verify_password(password, row[5]):
        return row[:5]

    return None

# ============================================================
# STUDENT SKILLS
# ============================================================

def get_selected_skills(usn):
    with db() as conn:
        rows = conn.execute("""
            SELECT skill
            FROM student_selected_skills
            WHERE student_usn=?
        """, (usn,)).fetchall()

    return [row[0] for row in rows if row[0] in SKILLS]


def save_selected_skills(usn, selected):
    valid = list(dict.fromkeys(
        skill for skill in selected if skill in SKILLS
    ))

    with db() as conn:
        conn.execute(
            "DELETE FROM student_selected_skills WHERE student_usn=?",
            (usn,)
        )

        conn.executemany("""
            INSERT INTO student_selected_skills
            (student_usn, skill, career)
            VALUES (?, ?, '')
        """, [(usn, skill) for skill in valid])

# ============================================================
# ASSESSMENT AND ANALYSIS
# ============================================================

def latest_assessments(usn):
    with db() as conn:
        rows = conn.execute("""
            SELECT skill, score, level, date
            FROM assessments
            WHERE student_usn=?
            ORDER BY id DESC
        """, (usn,)).fetchall()

    latest = {}

    for row in rows:
        if row[0] not in latest:
            latest[row[0]] = {
                "score": row[1],
                "level": row[2],
                "date": row[3]
            }

    return latest


def career_requirements(career):
    with db() as conn:
        rows = conn.execute("""
            SELECT skill, required_level
            FROM career_requirements
            WHERE career=?
        """, (career,)).fetchall()

    return {row[0]: row[1] for row in rows}


def build_gap_rows(usn, career):
    latest = latest_assessments(usn)
    rows = []

    for skill, required in career_requirements(career).items():
        result = latest.get(skill)

        if result:
            current = LEVELS[result["level"]]
            gap = required - current

            status = (
                "Improvement Required"
                if gap > 0
                else "Requirement Achieved"
            )

            score = result["score"]
            current_name = result["level"]
            gap_value = max(0, gap)

        else:
            score = None
            current_name = "Not Assessed"
            gap_value = None
            status = "Not Assessed"

        rows.append({
            "Skill": skill,
            "Score (%)": score,
            "Current Level": current_name,
            "Required Level": LEVEL_NAMES[required],
            "Gap": gap_value,
            "Status": status
        })

    return pd.DataFrame(rows)


def assessment_count(usn):
    with db() as conn:
        return conn.execute("""
            SELECT COUNT(*)
            FROM assessments
            WHERE student_usn=?
        """, (usn,)).fetchone()[0]

# ============================================================
# LOGIN AND REGISTRATION PAGE
# ============================================================

def auth_page():
    hero(
        "Build your skills. Shape your career.",
        "Assess your subject knowledge, understand career requirements, "
        "and follow a clear improvement path.",
        "AI-BASED STUDENT SKILL ASSESSMENT"
    )

    left, right = st.columns([1.05, .95], gap="large")

    with left:
        st.markdown("""
        <div class="panel">
            <h3>What you can do</h3>
            <p>✓ Assess six academic and technical subjects</p>
            <p>✓ Take 25 MCQs for each selected subject</p>
            <p>✓ Compare your skills with career requirements</p>
            <p>✓ Identify areas needing improvement</p>
            <p>✓ Track your assessment progress</p>
        </div>

        <div class="panel">
            <h3>SkillTrack Platform</h3>
            <p>6 subjects • 150 MCQ questions • Student reports</p>
            <p class="small-muted">
                A student-focused skill assessment and career development platform.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with right:
        login_tab, register_tab, faculty_tab = st.tabs([
            "Student Login",
            "Create Account",
            "Faculty Login"
        ])

        with login_tab:
            st.markdown("#### Welcome back")

            with st.form("student_login_form"):
                email = st.text_input("Email address")
                password = st.text_input("Password", type="password")

                submitted = st.form_submit_button(
                    "Sign in",
                    type="primary",
                    use_container_width=True
                )

            if submitted:
                user = login_student(email, password)

                if user:
                    st.session_state.user = user
                    st.session_state.role = "student"
                    st.rerun()
                else:
                    st.error("Invalid email or password.")

        with register_tab:
            st.markdown("#### Create your student account")

            with st.form("register_form"):
                name = st.text_input("Full name")
                usn = st.text_input("University Seat Number (USN)")

                branch = st.selectbox("Branch", [
                    "Information Science & Engineering",
                    "Computer Science & Engineering",
                    "Electronics & Communication",
                    "Other"
                ])

                semester = st.selectbox(
                    "Semester",
                    [str(i) for i in range(1, 9)],
                    index=5
                )

                email = st.text_input("Email address")
                password = st.text_input("Create password", type="password")
                confirm = st.text_input("Confirm password", type="password")

                submitted = st.form_submit_button(
                    "Create account",
                    type="primary",
                    use_container_width=True
                )

            if submitted:
                if not all([
                    name.strip(),
                    usn.strip(),
                    email.strip(),
                    password
                ]):
                    st.error("Please complete all required fields.")

                elif "@" not in email or "." not in email:
                    st.error("Enter a valid email address.")

                elif len(password) < 8:
                    st.error("Password must contain at least 8 characters.")

                elif password != confirm:
                    st.error("Passwords do not match.")

                else:
                    try:
                        register_student(
                            name,
                            usn,
                            branch,
                            semester,
                            email,
                            password
                        )

                        st.success(
                            "Registration successful. Please sign in."
                        )

                    except sqlite3.IntegrityError:
                        st.error(
                            "This USN or email is already registered."
                        )

        with faculty_tab:
            st.markdown("#### Faculty access")

            with st.form("faculty_login_form"):
                username = st.text_input("Faculty username")
                password = st.text_input(
                    "Faculty password",
                    type="password"
                )

                submitted = st.form_submit_button(
                    "Faculty sign in",
                    type="primary",
                    use_container_width=True
                )

            if submitted:
                try:
                    faculty_username = st.secrets.get(
                        "FACULTY_USERNAME",
                        "faculty"
                    )

                    faculty_password = st.secrets.get(
                        "FACULTY_PASSWORD",
                        "Faculty@123"
                    )

                except Exception:
                    faculty_username = "faculty"
                    faculty_password = "Faculty@123"

                if (
                    username == faculty_username
                    and password == faculty_password
                ):
                    st.session_state.user = (
                        "Faculty", "", "", "", ""
                    )
                    st.session_state.role = "faculty"
                    st.rerun()

                else:
                    st.error("Invalid faculty credentials.")

            st.caption("Demo login: faculty / Faculty@123")

# ============================================================
# STUDENT SIDEBAR
# ============================================================

def student_sidebar():
    user = st.session_state.user

    with st.sidebar:
        st.markdown("## 🎓 SkillTrack")
        st.caption("Student workspace")
        st.markdown(f"**{user[0]}**")
        st.caption(f"{user[1]} • {user[2]}")
        st.divider()

        page = st.radio(
            "WORKSPACE",
            [
                "Overview",
                "My Skills",
                "Take Assessment",
                "Career Gap Analysis",
                "Reports",
                "Progress Tracking"
            ],
            key="student_nav"
        )

        st.divider()

        if st.button("Log out", use_container_width=True):
            for key in [
                "user",
                "role",
                "student_nav",
                "last_result"
            ]:
                st.session_state.pop(key, None)

            st.rerun()

    return page

# ============================================================
# OVERVIEW
# ============================================================

def overview_page():
    user = st.session_state.user

    hero(
        f"Welcome, {user[0].split()[0]}!",
        "Your learning journey starts with understanding your current skills.",
        "STUDENT OVERVIEW"
    )

    latest = latest_assessments(user[1])
    selected = get_selected_skills(user[1])

    average = (
        round(
            sum(v["score"] for v in latest.values()) / len(latest),
            1
        )
        if latest else 0
    )

    a, b, c, d = st.columns(4)

    a.metric("Skills selected", len(selected))
    b.metric("Skills assessed", f"{len(latest)} / 6")
    c.metric("Average score", f"{average}%" if latest else "—")
    d.metric("Assessments taken", assessment_count(user[1]))

    col1, col2 = st.columns([1.25, .75], gap="large")

    with col1:
        section_title("Recent assessment activity")

        with db() as conn:
            df = pd.read_sql_query("""
                SELECT skill AS Skill,
                       score AS Score,
                       level AS Level,
                       date AS Date
                FROM assessments
                WHERE student_usn=?
                ORDER BY id DESC
                LIMIT 8
            """, conn, params=(user[1],))

        if df.empty:
            st.info(
                "No assessments yet. Select your skills and begin."
            )
        else:
            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

    with col2:
        section_title("Your profile")

        st.markdown(f"""
        <div class="panel">
            <b>{user[0]}</b>
            <p class="small-muted">{user[1]}</p>
            <hr>
            <p><b>Branch</b><br>{user[2]}</p>
            <p><b>Semester</b><br>{user[3]}</p>
            <p><b>Email</b><br>{user[4]}</p>
        </div>
        """, unsafe_allow_html=True)

# ============================================================
# MY SKILLS
# New students have NO skills selected by default.
# ============================================================

def my_skills_page():
    user = st.session_state.user

    hero(
        "My Skills",
        "Choose the subjects you want to focus on. "
        "You can update your selection whenever your goals change.",
        "SKILL PREFERENCES"
    )

    selected = get_selected_skills(user[1])

    with st.form("skills_form"):
        chosen = st.multiselect(
            "Select your skills",
            options=SKILLS,
            default=selected,
            placeholder="Choose your skills...",
            help="No skills are selected automatically."
        )

        save = st.form_submit_button(
            "Save my skills",
            type="primary"
        )

    if save:
        save_selected_skills(user[1], chosen)

        st.success(
            f"Successfully saved {len(chosen)} selected skills."
        )

        st.rerun()

    section_title("Skill categories")

    cols = st.columns(2)

    for i, skill in enumerate(SKILLS):
        with cols[i % 2]:
            st.markdown(f"""
            <div class="panel">
                <b>{skill}</b>
                <div class="small-muted">
                    25 MCQ assessment questions
                </div>
            </div>
            """, unsafe_allow_html=True)

    if selected:
        st.info("Your saved skills: " + ", ".join(selected))
    else:
        st.info(
            "No skills selected yet. Select your preferred skills above "
            "and click Save my skills."
        )

# ============================================================
# TAKE ASSESSMENT
# ============================================================

def assessment_page():
    user = st.session_state.user

    hero(
        "Technical Skill Assessment",
        "Complete 25 multiple-choice questions for each selected subject.",
        "ASSESSMENT CENTER"
    )

    selected = get_selected_skills(user[1])

    if not selected:
        st.warning("You have not selected any skills yet.")

        st.info(
            "Open My Skills, select your subjects, and save your selection."
        )

        if st.button("Go to My Skills", type="primary"):
            st.session_state.student_nav = "My Skills"
            st.rerun()

        return

    skill = st.selectbox(
        "Choose a skill for assessment",
        selected
    )

    with db() as conn:
        qs = conn.execute("""
            SELECT id, question, option_a, option_b,
                   option_c, option_d, correct_answer
            FROM questions
            WHERE skill=?
            ORDER BY id
            LIMIT 25
        """, (skill,)).fetchall()

    if len(qs) != 25:
        st.error(
            f"Expected 25 questions for {skill}, but found {len(qs)}. "
            "Please contact faculty."
        )
        return

    st.caption("25 questions • One mark per correct answer")

    with st.form(f"assessment_form_{SKILLS.index(skill)}"):
        answers = []

        for i, q in enumerate(qs, 1):
            st.markdown(f"""
            <div class="panel">
                <b>Question {i} of 25</b><br>
                {q[1]}
            </div>
            """, unsafe_allow_html=True)

            options = {
                "A": q[2],
                "B": q[3],
                "C": q[4],
                "D": q[5]
            }

            answer = st.radio(
                "Select one answer",
                list(options.keys()),
                format_func=lambda x, opts=options: (
                    f"{x}. {opts[x]}"
                ),
                key=f"answer_{skill}_{q[0]}",
                index=None
            )

            answers.append(answer)

        submitted = st.form_submit_button(
            "Submit assessment",
            type="primary",
            use_container_width=True
        )

    if submitted:
        if any(answer is None for answer in answers):
            st.error(
                "Please answer all 25 questions before submitting."
            )
            return

        correct = sum(
            1
            for q, answer in zip(qs, answers)
            if q[6] == answer
        )

        score = round(correct / 25 * 100, 2)

        if score <= 40:
            level = "Beginner"
        elif score <= 70:
            level = "Intermediate"
        else:
            level = "Advanced"

        date = datetime.now().strftime("%Y-%m-%d %H:%M")

        with db() as conn:
            conn.execute("""
                INSERT INTO assessments
                (student_usn, skill, correct, total, score, level, date)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                user[1],
                skill,
                correct,
                25,
                score,
                level,
                date
            ))

        st.session_state.last_result = {
            "skill": skill,
            "correct": correct,
            "score": score,
            "level": level
        }

        st.rerun()

    result = st.session_state.get("last_result", {})

    if result.get("skill") == skill:
        st.success(
            f"Result: {result['score']}% — {result['level']}"
        )

        st.caption(
            f"Correct answers: {result['correct']} / 25"
        )

# ============================================================
# CAREER GAP ANALYSIS
# ============================================================

def gap_analysis_page():
    user = st.session_state.user

    hero(
        "Career Gap Analysis",
        "Compare your assessed proficiency with the requirements "
        "of your target career.",
        "CAREER READINESS"
    )

    career = st.selectbox(
        "Choose your target career",
        list(CAREERS.keys()),
        key="gap_career"
    )

    df = build_gap_rows(user[1], career)

    gaps = int(
        (df["Status"] == "Improvement Required").sum()
    )

    achieved = int(
        (df["Status"] == "Requirement Achieved").sum()
    )

    not_assessed = int(
        (df["Status"] == "Not Assessed").sum()
    )

    a, b, c = st.columns(3)

    a.metric("Skills needing improvement", gaps)
    b.metric("Requirements achieved", achieved)
    c.metric("Not assessed", not_assessed)

    section_title("Current vs required proficiency")

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    assessed = df[
        df["Current Level"] != "Not Assessed"
    ].copy()

    if not assessed.empty:
        assessed["Current"] = assessed["Current Level"].map(LEVELS)
        assessed["Required"] = assessed["Required Level"].map(LEVELS)

        fig, ax = plt.subplots(figsize=(10, 4.5))

        x = range(len(assessed))
        width = .36

        ax.bar(
            [i - width / 2 for i in x],
            assessed["Current"],
            width,
            label="Current"
        )

        ax.bar(
            [i + width / 2 for i in x],
            assessed["Required"],
            width,
            label="Required"
        )

        ax.set_xticks(list(x))

        ax.set_xticklabels(
            assessed["Skill"],
            rotation=25,
            ha="right"
        )

        ax.set_yticks([1, 2, 3])
        ax.set_yticklabels([
            "Beginner",
            "Intermediate",
            "Advanced"
        ])

        ax.set_ylim(0, 3.5)
        ax.set_title("Current skill level vs career requirement")
        ax.legend()

        fig.tight_layout()

        st.pyplot(fig, use_container_width=True)
        plt.close(fig)

    section_title("Recommended learning resources")

    improvements = df[
        df["Status"] == "Improvement Required"
    ]

    if improvements.empty:
        st.success(
            "No assessed skill gaps found for this career."
        )

    for skill in improvements["Skill"].tolist():
        with st.expander(skill):
            for title, url in RESOURCES.get(skill, []):
                st.markdown(f"- [{title}]({url})")

    if not_assessed:
        st.info(
            "Assess skills marked Not Assessed to complete your comparison."
        )

# ============================================================
# REPORTS
# ============================================================

def reports_page():
    user = st.session_state.user

    hero(
        "Skill Gap Report",
        "Review your career readiness and download your report.",
        "REPORT CENTER"
    )

    career = st.selectbox(
        "Career goal for report",
        list(CAREERS.keys()),
        key="report_career"
    )

    df = build_gap_rows(user[1], career)

    col1, col2 = st.columns(2)

    col1.write(
        f"**Student:** {user[0]}  \n**USN:** {user[1]}"
    )

    col2.write(
        f"**Branch:** {user[2]}  \n**Career goal:** {career}"
    )

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    csv = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download CSV report",
        csv,
        file_name=f"{user[1]}_skill_gap_report.csv",
        mime="text/csv",
        type="primary"
    )

# ============================================================
# PROGRESS TRACKING
# ============================================================

def progress_page():
    user = st.session_state.user

    hero(
        "Progress Tracking",
        "Follow your assessment history and monitor your scores.",
        "LEARNING PROGRESS"
    )

    with db() as conn:
        df = pd.read_sql_query("""
            SELECT skill AS Skill,
                   correct AS Correct,
                   total AS Total,
                   score AS Score,
                   level AS Level,
                   date AS Date
            FROM assessments
            WHERE student_usn=?
            ORDER BY id
        """, conn, params=(user[1],))

    if df.empty:
        st.info(
            "No assessment history yet. Complete an assessment first."
        )
        return

    st.dataframe(
        df.sort_values("Date", ascending=False),
        use_container_width=True,
        hide_index=True
    )

    for skill in df["Skill"].unique():
        part = df[df["Skill"] == skill]

        with st.expander(
            f"{skill} • {len(part)} attempt(s)",
            expanded=True
        ):
            fig, ax = plt.subplots(figsize=(8, 2.8))

            ax.plot(
                range(1, len(part) + 1),
                part["Score"],
                marker="o"
            )

            ax.set_xlabel("Attempt")
            ax.set_ylabel("Score (%)")
            ax.set_ylim(0, 100)
            ax.grid(alpha=.25)

            st.pyplot(fig, use_container_width=True)
            plt.close(fig)

# ============================================================
# FACULTY DASHBOARD
# ============================================================

def faculty_dashboard():
    hero(
        "Faculty Dashboard",
        "Manage students, questions, career requirements "
        "and assessment results.",
        "FACULTY WORKSPACE"
    )

    students_tab, questions_tab, careers_tab, results_tab = st.tabs([
        "Students",
        "Question Bank",
        "Career Requirements",
        "Assessment Results"
    ])

    # STUDENTS
    with students_tab:
        with db() as conn:
            students = pd.read_sql_query("""
                SELECT name AS Name,
                       usn AS USN,
                       branch AS Branch,
                       semester AS Semester,
                       email AS Email,
                       created_at AS Registered
                FROM students
                ORDER BY name
            """, conn)

        st.metric("Registered students", len(students))

        st.dataframe(
            students,
            use_container_width=True,
            hide_index=True
        )

    # QUESTION BANK
    with questions_tab:
        st.markdown("#### Add a question")

        with st.form("faculty_add_question"):
            skill = st.selectbox("Skill", SKILLS)
            question = st.text_input("Question")
            a = st.text_input("Option A")
            b = st.text_input("Option B")
            c = st.text_input("Option C")
            d = st.text_input("Option D")

            correct = st.selectbox(
                "Correct option",
                ["A", "B", "C", "D"]
            )

            add = st.form_submit_button(
                "Add question",
                type="primary"
            )

        if add:
            if not all([
                question.strip(),
                a.strip(),
                b.strip(),
                c.strip(),
                d.strip()
            ]):
                st.error(
                    "Complete all question and option fields."
                )

            else:
                with db() as conn:
                    conn.execute("""
                        INSERT INTO questions
                        (skill, question, option_a, option_b,
                         option_c, option_d, correct_answer)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (
                        skill,
                        question,
                        a,
                        b,
                        c,
                        d,
                        correct
                    ))

                st.success("Question added.")
                st.rerun()

        with db() as conn:
            qdf = pd.read_sql_query("""
                SELECT id AS ID,
                       skill AS Skill,
                       question AS Question,
                       correct_answer AS Answer
                FROM questions
                ORDER BY skill, id
            """, conn)

        st.markdown("#### Existing questions")

        st.dataframe(
            qdf,
            use_container_width=True,
            hide_index=True
        )

        with st.form("delete_question_form"):
            qid = st.number_input(
                "Question ID to delete",
                min_value=1,
                step=1
            )

            delete = st.form_submit_button("Delete question")

        if delete:
            with db() as conn:
                cur = conn.execute(
                    "DELETE FROM questions WHERE id=?",
                    (int(qid),)
                )

            if cur.rowcount:
                st.success("Question deleted.")
                st.rerun()
            else:
                st.warning("Question ID was not found.")

    # CAREER REQUIREMENTS
    with careers_tab:
        career = st.selectbox(
            "Select career",
            list(CAREERS.keys()),
            key="faculty_career"
        )

        current = career_requirements(career)

        with st.form("career_requirements_form"):
            edited = {}

            for skill in SKILLS:
                if skill in current:
                    edited[skill] = st.selectbox(
                        skill,
                        [1, 2, 3],
                        index=current[skill] - 1,
                        format_func=lambda x: LEVEL_NAMES[x],
                        key=f"req_{career}_{skill}"
                    )

            save = st.form_submit_button(
                "Save career requirements",
                type="primary"
            )

        if save:
            with db() as conn:
                for skill, level in edited.items():
                    conn.execute("""
                        UPDATE career_requirements
                        SET required_level=?
                        WHERE career=? AND skill=?
                    """, (level, career, skill))

            st.success("Career requirements updated.")

    # ASSESSMENT RESULTS
    with results_tab:
        with db() as conn:
            results = pd.read_sql_query("""
                SELECT student_usn AS USN,
                       skill AS Skill,
                       correct AS Correct,
                       total AS Total,
                       score AS Score,
                       level AS Level,
                       date AS Date
                FROM assessments
                ORDER BY id DESC
            """, conn)

        st.metric(
            "Total assessment attempts",
            len(results)
        )

        st.dataframe(
            results,
            use_container_width=True,
            hide_index=True
        )

        if not results.empty:
            st.download_button(
                "Download assessment data (CSV)",
                results.to_csv(index=False).encode("utf-8"),
                "assessment_results.csv",
                "text/csv"
            )

# ============================================================
# MAIN APPLICATION
# ============================================================

def main():
    if "user" not in st.session_state:
        st.session_state.user = None

    if "role" not in st.session_state:
        st.session_state.role = None

    if not st.session_state.user:
        auth_page()
        return

    if st.session_state.role == "faculty":
        with st.sidebar:
            st.markdown("## 🎓 SkillTrack")
            st.caption("Faculty workspace")
            st.markdown("**Faculty account**")
            st.divider()

            if st.button("Log out", use_container_width=True):
                st.session_state.user = None
                st.session_state.role = None
                st.rerun()

        faculty_dashboard()
        return

    page = student_sidebar()

    if page == "Overview":
        overview_page()

    elif page == "My Skills":
        my_skills_page()

    elif page == "Take Assessment":
        assessment_page()

    elif page == "Career Gap Analysis":
        gap_analysis_page()

    elif page == "Reports":
        reports_page()

    elif page == "Progress Tracking":
        progress_page()


if __name__ == "__main__":
    main()