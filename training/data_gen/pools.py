"""
Data pools for synthetic resume generation.
Each pool is deliberately diverse (not just tech/Indian names) so the
trained model doesn't just memorize one demographic/industry slice.
"""
import random

FIRST_NAMES = [
    "Priya", "Rahul", "Ananya", "Vikram", "Neha", "Arjun", "Sneha", "Rohan",
    "Kavya", "Aditya", "Pooja", "Karan", "Divya", "Sameer", "Meera", "Nikhil",
    "John", "Sarah", "Michael", "Emily", "David", "Olivia", "James", "Sophia",
    "Daniel", "Ava", "Chen", "Wei", "Yuki", "Mei", "Carlos", "Maria",
    "Fatima", "Ahmed", "Grace", "Thomas", "Laura", "Peter", "Ingrid", "Omar"
]

LAST_NAMES = [
    "Singh", "Sharma", "Patel", "Gupta", "Kumar", "Reddy", "Nair", "Iyer",
    "Mehta", "Joshi", "Verma", "Rao", "Desai", "Chopra", "Malhotra",
    "Anderson", "Mitchell", "Brown", "Carter", "Wilson", "Harris", "Walker",
    "Lewis", "Young", "Thompson", "Zhang", "Wang", "Garcia", "Rodriguez",
    "Hassan", "Khan", "Olsen", "Muller", "Dubois", "Rossi", "Kim", "Park"
]

CITIES_STATES = [
    ("Mumbai", "Maharashtra"), ("Bangalore", "Karnataka"), ("Delhi", "Delhi"),
    ("Pune", "Maharashtra"), ("Hyderabad", "Telangana"), ("Chennai", "Tamil Nadu"),
    ("Nagpur", "Maharashtra"), ("Ahmedabad", "Gujarat"), ("Kolkata", "West Bengal"),
    ("Jaipur", "Rajasthan"), ("Austin", "Texas"), ("Seattle", "Washington"),
    ("Toronto", "Ontario"), ("London", "England"), ("Singapore", "Singapore")
]

JOB_DOMAINS = {
    "data": {
        "titles": ["Data Scientist", "Data Analyst", "Data Engineer", "ML Engineer",
                   "Business Intelligence Analyst", "Analytics Consultant"],
        "skills": ["Python", "SQL", "Pandas", "NumPy", "Scikit-Learn", "TensorFlow",
                   "Tableau", "Power BI", "Spark", "Airflow", "AWS", "Docker"]
    },
    "finance": {
        "titles": ["Financial Analyst", "Investment Associate", "Finance Manager",
                   "Risk Analyst", "Accounts Executive"],
        "skills": ["Excel", "Financial Modeling", "SAP", "QuickBooks", "Bloomberg Terminal",
                   "Budgeting", "Forecasting", "VBA"]
    },
    "marketing": {
        "titles": ["Marketing Specialist", "Digital Marketing Manager", "SEO Analyst",
                   "Content Strategist", "Brand Manager"],
        "skills": ["SEO", "Google Analytics", "HubSpot", "Content Strategy",
                   "Social Media Marketing", "Email Marketing", "Canva"]
    },
    "hr": {
        "titles": ["HR Executive", "Talent Acquisition Specialist", "HR Business Partner",
                   "Recruiter", "HR Generalist"],
        "skills": ["Recruitment", "Employee Relations", "Onboarding", "HRIS",
                   "Performance Management", "MS Office"]
    },
    "engineering": {
        "titles": ["Software Engineer", "Backend Developer", "DevOps Engineer",
                   "QA Engineer", "Mobile Developer"],
        "skills": ["Java", "JavaScript", "React", "Node.js", "Kubernetes", "Git",
                   "CI/CD", "REST APIs", "MongoDB"]
    },
    "healthcare": {
        "titles": ["Registered Nurse", "Clinical Coordinator", "Healthcare Analyst",
                   "Medical Assistant"],
        "skills": ["Patient Care", "Clinical Documentation", "EHR Systems",
                   "HIPAA Compliance", "Medical Terminology"]
    }
}

COMPANY_PREFIXES = ["Tech", "Global", "Prime", "Apex", "Bright", "Nova", "Summit",
                     "Blue", "Metro", "Vertex", "Pioneer", "Core", "Stellar"]
COMPANY_SUFFIXES = ["Solutions", "Technologies", "Systems", "Analytics", "Consulting",
                     "Industries", "Enterprises", "Labs", "Group", "Partners"]

DEGREES = ["B.Tech", "B.E.", "B.Sc.", "BBA", "M.Tech", "MBA", "M.Sc."]
FIELDS = ["Computer Science", "Information Technology", "Electronics", "Finance",
          "Business Administration", "Data Science", "Mechanical Engineering"]
UNIVERSITIES = ["Delhi University", "Mumbai University", "IIT Bombay", "Pune University",
                "Anna University", "VIT University", "SRM University"]


def random_name():
    return random.choice(FIRST_NAMES), random.choice(LAST_NAMES)


def random_email(first, last):
    sep = random.choice([".", "_", ""])
    domain = random.choice(["gmail.com", "yahoo.com", "outlook.com"])
    return f"{first.lower()}{sep}{last.lower()}@{domain}"


def random_phone():
    country = random.choice(["+91", "+1", "+44"])
    if country == "+91":
        return f"{country} {random.randint(70000,99999)} {random.randint(10000,99999)}"
    return f"{country} {random.randint(200,999)}-{random.randint(100,999)}-{random.randint(1000,9999)}"


def random_location():
    city, state = random.choice(CITIES_STATES)
    return city, state


def random_company():
    return f"{random.choice(COMPANY_PREFIXES)}{random.choice(COMPANY_SUFFIXES)}"


def random_date_range(start_year_min=2017, start_year_max=2023):
    months = ["January", "March", "June", "August", "October", "February", "May"]
    start_year = random.randint(start_year_min, start_year_max)
    end_year = start_year + random.randint(1, 3)
    start = f"{random.choice(months)} {start_year}"
    if end_year >= 2026 and random.random() < 0.4:
        end = "Present"
    else:
        end = f"{random.choice(months)} {min(end_year, 2026)}"
    return start, end


def random_domain():
    return random.choice(list(JOB_DOMAINS.keys()))
