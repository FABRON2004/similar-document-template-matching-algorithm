"""
Generates synthetic training documents for the categories that have no
public dataset: business, education, financial, and "other".
Medical uses real MTSamples reports plus a few synthetic record forms.

Layouts, wording, headings and noise are randomised so a classifier cannot
simply memorise one template.
"""
import random
from faker import Faker

fake = Faker()


def pick(xs, k=None):
    return random.sample(xs, k) if k else random.choice(xs)


def money():
    return f"{random.choice(['$', 'Rs. ', '₹', '€'])}{random.randint(1, 9999) * random.choice([10, 100, 1000]):,}"


def noise(text):
    """Randomly drop lines / lowercase / add OCR-like junk so docs aren't pristine."""
    lines = [l for l in text.split("\n") if l.strip()]
    if random.random() < 0.4:
        lines = [l for l in lines if random.random() > 0.2]
    if random.random() < 0.2:
        lines = [l.upper() if random.random() < 0.3 else l for l in lines]
    if random.random() < 0.15:
        lines.insert(random.randrange(len(lines) + 1), pick(["Page 1 of 2", "CONFIDENTIAL", "Draft v2", "Ref: " + fake.bothify("??-####")]))
    return "\n".join(lines)


# ---------------------------------------------------------------- business
BUS_TITLES = ["Business Proposal", "Project Proposal", "Service Agreement", "Request for Proposal Response",
              "Partnership Proposal", "Statement of Work", "Sales Proposal", "Marketing Plan", "Business Plan",
              "Consulting Proposal", "Master Services Agreement", "Strategic Growth Plan"]
BUS_SECTIONS = ["Executive Summary", "Company Overview", "Market Analysis", "Objectives", "Scope of Work",
                "Proposed Solution", "Deliverables", "Project Timeline", "Milestones", "Pricing and Payment Terms",
                "Team and Management", "Competitive Analysis", "Marketing Strategy", "Sales Forecast",
                "Risk Assessment", "Terms and Conditions", "Client Responsibilities", "Next Steps",
                "Why Choose Us", "Case Studies", "Value Proposition", "Operations Plan", "Go-To-Market Strategy"]
BUS_SENT = [
    "We propose to deliver {x} for {c} within {n} weeks.",
    "Our team has helped over {n} clients improve revenue and reduce operating costs.",
    "The total project fee is {m}, payable in {n} installments upon milestone approval.",
    "This agreement is entered into between {c} (the Client) and {c2} (the Vendor).",
    "The vendor will provide ongoing support and account management after launch.",
    "Target customers include small and mid-sized enterprises seeking scalable solutions.",
    "We expect to capture {n}% market share within the first two years of operation.",
    "Stakeholders will review deliverables at each milestone before payment is released.",
    "Either party may terminate this contract with {n} days written notice.",
    "Our competitive advantage lies in pricing, service quality and customer retention.",
    "The sales forecast projects steady growth driven by new partnerships and renewals.",
    "Confidentiality: both parties agree not to disclose proprietary business information.",
    "Thank you for the opportunity to submit this proposal. We look forward to partnering with you.",
]
BUS_X = ["a custom CRM platform", "a digital marketing campaign", "a supply chain optimisation", "website redevelopment",
         "cloud migration services", "an employee training programme", "brand strategy and positioning", "a mobile app"]


BUS_VOC = ["revenue","clients","vendor","contract","pricing","stakeholders","quarter","strategy","market share","competitors",
           "partnership","budget","forecast","pipeline","deliverables","supplier","margin","customers","sales team","growth plan",
           "go-to-market","investors","funding","subscription","retention","onboarding","negotiation","invoice terms","account managers",
           "distribution","brand","campaign","procurement","logistics","operations","KPIs","launch","expansion","cost reduction"]
BUS_FRAMES = ["Our plan is to {a} while improving {b} and {c} over the next {n} months.",
              "The {a} team will review {b} with {c} before the {q} planning meeting.",
              "Key risks include {a}, {b} and pressure on {c}; mitigation steps are outlined below.",
              "We are seeking {m} in funding to scale {a}, strengthen {b} and hire for {c}.",
              "Please find attached our offer covering {a}, {b} and {c}, valid for {n} days.",
              "Goals for {q}: grow {a}, renegotiate {b}, and approve the {c} budget."]

def business_free():
    k = random.choice(["memo", "pitch", "email", "agreement", "plan"])
    head = {"memo": "Internal Memo", "pitch": "Startup Pitch", "email": "Subject: " + pick(["Proposal follow-up", "Contract renewal", "Partnership offer", "Pricing update"]),
            "agreement": pick(["AGREEMENT", "Terms of Service", "Vendor Contract"]), "plan": pick(["Business Plan", "Growth Strategy", "Operating Plan"])}[k]
    body = [random.choice(BUS_FRAMES).format(a=pick(BUS_VOC), b=pick(BUS_VOC), c=pick(BUS_VOC), n=random.randint(2, 24),
                                             q=pick(["Q1","Q2","Q3","Q4"]), m=money()) for _ in range(random.randint(1, 5))]
    if k == "email": body = ["Hi " + fake.first_name() + ","] + body + ["Regards, " + fake.name()]
    if k == "agreement": body.append("This agreement is between " + fake.company() + " and " + fake.company() + "; either party may terminate with notice.")
    return noise("\n".join([head] + body))


def business():
    if random.random() < 0.45:
        return business_free()
    c, c2 = fake.company(), fake.company()
    parts = [pick(BUS_TITLES) if random.random() < 0.9 else "", f"Prepared for: {c}" if random.random() < 0.7 else "",
             f"Prepared by: {c2}" if random.random() < 0.6 else "", f"Date: {fake.date()}" if random.random() < 0.6 else ""]
    for s in pick(BUS_SECTIONS, random.randint(3, 8)):
        parts.append(s)
        for _ in range(random.randint(1, 3)):
            parts.append(pick(BUS_SENT).format(x=pick(BUS_X), c=c, c2=c2, n=random.randint(2, 36), m=money()))
    return noise("\n".join(parts))


# ---- extra everyday business documents (invoices, quotes, POs, minutes, letters, NDAs)
def business_docs():
    c, c2 = fake.company(), fake.company()
    k = random.choice(["invoice", "quotation", "po", "minutes", "offer", "nda", "template", "report", "sow"])
    ph = lambda x: random.choice([f"[{x}]", f"{{{{{x}}}}}", f"<{x}>", x + ":", f"{x}: ________"])
    if k == "invoice":
        rows = [f"{pick(BUS_X)}  {random.randint(1,9)}  {money()}" for _ in range(random.randint(1, 4))]
        return noise("\n".join([pick(["INVOICE", "Tax Invoice", "Commercial Invoice"]), f"Invoice No: {fake.bothify('INV-####')}",
            f"Bill To: {c}", f"From: {c2}", "Description  Qty  Amount", *rows, f"Subtotal {money()}", "GST 18%",
            f"Total Due {money()}", f"Payment due within {random.choice([15,30,45])} days. Bank transfer details enclosed."]))
    if k == "quotation":
        return noise("\n".join([pick(["Quotation", "Price Quote", "Estimate"]), f"Quote No: {fake.bothify('Q-###')}", f"Prepared for: {c}",
            f"Item: {pick(BUS_X)}", f"Unit price {money()}", "Terms: valid for 30 days, delivery within 4 weeks, 50% advance.", "Authorized signatory"]))
    if k == "po":
        return noise("\n".join(["Purchase Order", f"PO Number: {fake.bothify('PO-####')}", f"Vendor: {c2}", f"Ship to: {c}",
            f"Item {pick(BUS_X)} Qty {random.randint(1,50)} Unit price {money()}", "Delivery date, payment terms net 30, approved by procurement manager"]))
    if k == "minutes":
        return noise("\n".join([pick(["Meeting Minutes", "Minutes of Meeting"]), f"Date: {fake.date()}", "Attendees: " + ", ".join(fake.first_name() for _ in range(3)),
            "Agenda", f"1. {pick(BUS_VOC)} review", f"2. {pick(BUS_VOC)} update", "Action Items", f"- {fake.first_name()} to share the {pick(BUS_VOC)} report by Friday", "Next meeting scheduled"]))
    if k == "offer":
        return noise("\n".join([pick(["Offer Letter", "Employment Agreement", "Appointment Letter"]), f"Dear {fake.first_name()},",
            f"We are pleased to offer you the position of {pick(['Sales Executive','Operations Manager','Account Manager','Business Analyst'])} at {c}.",
            "Compensation, joining date, probation period, notice period and company policies are outlined below.", "Sincerely, HR Manager"]))
    if k == "nda":
        return noise("\n".join([pick(["Non-Disclosure Agreement", "Confidentiality Agreement"]), f"This agreement is made between {c} and {c2}.",
            "Confidential information, term, governing law, obligations of the receiving party, signatures."]))
    if k == "template":  # blank, placeholder-heavy business templates
        title = pick(BUS_TITLES)
        parts = [f"{ph('Company Name')}", title + " Template", f"Prepared for {ph('Client Name')}", f"Prepared by {ph('Your Name')}", f"Date {ph('Date')}"]
        for sct in pick(BUS_SECTIONS, random.randint(3, 8)):
            parts += [sct, ph("Write here")]
        return noise("\n".join(parts))
    if k == "sow":
        return noise("\n".join(["Statement of Work", f"Client: {c}", f"Vendor: {c2}", "Scope, deliverables, acceptance criteria, schedule, fees and change control."]))
    return noise("\n".join([pick(["Quarterly Business Review", "Sales Report", "Market Analysis Report"]), *[pick(BUS_SENT).format(x=pick(BUS_X), c=c, c2=c2, n=random.randint(2, 36), m=money()) for _ in range(3)]]))

_business_orig = business
def business():
    return business_docs() if random.random() < 0.35 else _business_orig()


# --------------------------------------------------------------- education
EDU_SUBJECTS = ["Mathematics", "Physics", "Chemistry", "Data Structures", "English Literature", "Biology",
                "Operating Systems", "Economics", "History", "Machine Learning", "Calculus II", "Database Systems",
                "Psychology 101", "Organic Chemistry", "Statistics", "Computer Networks", "Thermodynamics"]
EDU_UNI = ["University", "Institute of Technology", "College", "School of Engineering", "Academy"]


def education_free():
    k = random.choice(["result", "outline", "circular", "grade"])
    subs = pick(EDU_SUBJECTS, 4)
    if k == "result":
        return noise(f"{fake.city()} {pick(['Public School','High School','Junior College'])}\nAnnual Examination Result\nName: {fake.name()}  Class {random.randint(5,12)}\n" +
                     "  ".join(f"{x} {random.randint(40,99)}" for x in subs) + f"\nTotal {random.randint(250,480)}/500 Percentage {random.randint(50,97)}% Result: {pick(['PASS','PASS with distinction','Promoted'])}")
    if k == "outline":
        return noise(f"{pick(['CS','EE','ME','MA'])}{random.randint(101,499)} {subs[0]} - Course Outline\nInstructor: Prof. {fake.last_name()}. Topics covered: {', '.join(subs)}. Evaluation: quizzes, project, end-semester exam. Prerequisite: {subs[1]}. Minimum attendance required.")
    if k == "circular":
        return noise(f"Circular to students: the {pick(['mid-semester','final','supplementary'])} examinations begin next month. Hall tickets will be issued by the department. Fee payment, timetable and syllabus details are on the notice board. Principal.")
    return noise(f"Grade card, semester {random.randint(1,8)}. USN {fake.bothify('#??##???##')}. " + ", ".join(f"{x} {random.randint(2,4)} credits grade {pick(['O','A+','A','B+','B'])}" for x in subs) + f". SGPA {random.uniform(6,9.9):.2f}")


def education():
    if random.random() < 0.4:
        return education_free()
    kind = random.choice(["transcript", "reportcard", "syllabus", "certificate", "marksheet"])
    name, uni = fake.name(), f"{fake.city()} {pick(EDU_UNI)}"
    subs = pick(EDU_SUBJECTS, random.randint(4, 8))
    if kind in ("transcript", "marksheet"):
        head = [f"{uni}", pick(["Official Academic Transcript", "Statement of Marks", "Academic Record", "Grade Report"]),
                f"Student Name: {name}", f"Enrollment No: {fake.bothify('##??####')}",
                f"Programme: {pick(['B.Tech Computer Science', 'B.Sc Physics', 'MBA', 'B.A. Economics', 'M.Sc Chemistry'])}"]
        rows = [f"{s}  Credits: {random.randint(2, 5)}  Grade: {pick(['A', 'A-', 'B+', 'B', 'C+', 'O', 'S'])}  "
                f"Marks: {random.randint(45, 99)}/100" for s in subs]
        tail = [f"Semester {random.randint(1, 8)} GPA: {random.uniform(5.5, 9.9):.2f}",
                f"Cumulative GPA: {random.uniform(5.5, 9.9):.2f}", "Registrar signature", "Total credits earned: " + str(random.randint(60, 160))]
        return noise("\n".join(head + rows + tail))
    if kind == "reportcard":
        head = [f"{uni} Progress Report", f"Student: {name}", f"Class: {random.randint(1, 12)}{pick(['A', 'B', 'C'])}",
                f"Academic Year {random.randint(2018, 2026)}"]
        rows = [f"{s}: {random.randint(40, 100)} - Teacher remarks: {pick(['Excellent', 'Needs improvement', 'Good effort', 'Participates well'])}" for s in subs]
        tail = [f"Attendance: {random.randint(70, 100)}%", "Principal signature", "Class teacher remarks: promoted to next grade"]
        return noise("\n".join(head + rows + tail))
    if kind == "syllabus":
        lines = [f"Course Syllabus: {subs[0]}", f"Instructor: Dr. {name}", f"{uni}, Semester {pick(['Fall', 'Spring'])}",
                 "Course Description: this course introduces students to core concepts and methods.",
                 "Learning Outcomes: students will be able to analyse problems and apply theory.",
                 f"Grading: assignments {random.randint(10, 30)}%, midterm exam {random.randint(20, 30)}%, final exam {random.randint(30, 50)}%",
                 "Required textbook and reading list", "Weekly schedule: Week 1 introduction, Week 2 lectures and labs",
                 "Academic integrity and attendance policy", f"Office hours: {pick(['Mon', 'Tue', 'Wed'])} 2-4 pm"]
        return noise("\n".join(lines))
    lines = [f"{uni}", "Certificate of Completion", f"This is to certify that {name} has successfully completed the course in {subs[0]}",
             f"with First Class and a score of {random.randint(60, 99)} percent.", "Dean of Studies", f"Issued {fake.date()}"]
    return noise("\n".join(lines))


# --------------------------------------------------------------- financial
ASSETS = ["Cash and cash equivalents", "Accounts receivable", "Inventory", "Prepaid expenses", "Property, plant and equipment",
          "Intangible assets", "Short-term investments", "Goodwill"]
LIABS = ["Accounts payable", "Accrued expenses", "Short-term debt", "Long-term debt", "Deferred revenue", "Income taxes payable"]
INCOME = ["Revenue", "Cost of goods sold", "Gross profit", "Operating expenses", "Operating income", "Interest expense",
          "Income before taxes", "Net income", "Earnings per share"]


def financial():
    co = fake.company()
    kind = random.choice(["balance", "income", "cashflow", "bank", "loan"])
    yr = random.randint(2015, 2025)
    if kind == "balance":
        lines = [co, f"Consolidated Balance Sheet as of December 31, {yr}", "(in thousands)", "ASSETS"] + \
                [f"{a}  {random.randint(100, 99999):,}" for a in pick(ASSETS, random.randint(4, 7))] + \
                ["Total assets  " + f"{random.randint(50000, 900000):,}", "LIABILITIES AND STOCKHOLDERS' EQUITY"] + \
                [f"{a}  {random.randint(100, 99999):,}" for a in pick(LIABS, random.randint(3, 5))] + \
                ["Total liabilities", "Retained earnings", "Total stockholders' equity", "Total liabilities and equity"]
    elif kind == "income":
        lines = [co, f"Statement of Income for the year ended {yr}", "(in millions except per share data)"] + \
                [f"{a}  {random.randint(10, 99999):,}" for a in pick(INCOME, random.randint(5, 9))] + \
                ["Provision for income taxes", "Weighted average shares outstanding"]
    elif kind == "cashflow":
        lines = [co, f"Statement of Cash Flows fiscal {yr}", "Cash flows from operating activities",
                 "Depreciation and amortization  " + f"{random.randint(100, 9999):,}",
                 "Cash flows from investing activities", "Purchase of equipment", "Cash flows from financing activities",
                 "Proceeds from issuance of debt", "Dividends paid", "Net increase in cash"]
    elif kind == "bank":
        lines = [f"{fake.company()} Bank", "Account Statement", f"Account Number: XXXX{random.randint(1000, 9999)}",
                 f"Statement period: {fake.date()} to {fake.date()}", "Opening balance  " + money()] + \
                [f"{fake.date()}  {pick(['ATM withdrawal', 'Salary credit', 'UPI transfer', 'Card purchase', 'Interest credited'])}  {money()}"
                 for _ in range(random.randint(4, 9))] + ["Closing balance  " + money()]
    else:
        lines = [f"Loan Agreement between {co} and {fake.name()}", f"Principal amount: {money()}",
                 f"Interest rate: {random.uniform(5, 15):.2f}% per annum", f"Repayment term: {random.randint(12, 120)} months",
                 "Monthly instalment, collateral and default clauses", "Credit score and income verification required"]
    return noise("\n".join(lines))


# ---------------------------------------------------- medical (synthetic forms)
MED_FIELDS = ["Patient Name", "Date of Birth", "Medical Record Number", "Primary Physician", "Insurance Provider"]
MED_ITEMS = ["Diagnosis: hypertension", "Diagnosis: type 2 diabetes mellitus", "Allergies: penicillin", "Blood pressure 130/85 mmHg",
             "Heart rate 78 bpm", "Medications: metformin 500 mg twice daily", "Lab results: HbA1c 7.2%", "Chief complaint: chest pain",
             "Immunization record up to date", "Discharge summary and follow-up appointment in 2 weeks", "Prescription: amoxicillin 500 mg",
             "Surgical history: appendectomy", "Treatment plan and dosage instructions", "Ward number and attending nurse notes"]


def medical_form():
    lines = [pick(["Patient Health Record", "Discharge Summary", "Medical Report", "Clinic Visit Note", "Lab Report", "Prescription"]),
             f"{fake.company()} Hospital"]
    for f in pick(MED_FIELDS, random.randint(2, 5)):
        lines.append(f"{f}: {fake.name() if 'Name' in f or 'Physician' in f else fake.bothify('??####')}")
    lines += pick(MED_ITEMS, random.randint(4, 9))
    return noise("\n".join(lines))


# ------------------------------------------------------------------- other
def other():
    kind = random.choice(["resume", "recipe", "news", "travel", "letter", "tech", "chat", "sports", "howto", "review"])
    if kind == "chat":
        return noise(f"Hey {fake.first_name()}, are we still on for {pick(['lunch','the movie','the trek','dinner'])} on {pick(['Friday','Saturday','Sunday'])}? {fake.sentence()} Let me know, thanks!")
    if kind == "sports":
        return noise(f"{fake.city()} won the {pick(['cricket','football','tennis','kabaddi'])} match by {random.randint(1,9)} {pick(['runs','goals','sets'])} in front of a packed stadium. {fake.sentence()} The captain praised the team after the final whistle.")
    if kind == "howto":
        return noise(f"How to {pick(['bake bread','change a tyre','set up a router','plant tomatoes','learn guitar'])}: step 1 gather your tools, step 2 follow the instructions carefully, step 3 check the result. {fake.sentence()}")
    if kind == "review":
        return noise(f"Review: I bought this {pick(['phone','blender','backpack','novel','headphones'])} last month. {fake.paragraph(nb_sentences=3)} Overall {random.randint(2,5)} out of 5 stars.")
    if kind == "resume":
        return noise(f"{fake.name()}\n{fake.email()} | {fake.city()}\nSKILLS\nPython, React, SQL, AWS\nEXPERIENCE\nSoftware Engineer at {fake.company()}\n"
                     f"Built REST APIs and deployed services\nPROJECTS\n{fake.catch_phrase()}\nHobbies: chess, travel, photography")
    if kind == "recipe":
        return noise(f"{pick(['Paneer Butter Masala', 'Chocolate Cake', 'Pasta Arrabbiata', 'Masala Dosa'])}\nIngredients: 2 cups flour, 1 tsp salt, 3 tomatoes, butter\n"
                     "Instructions: mix the ingredients, heat the pan, cook for 20 minutes and serve warm. Serves 4.")
    if kind == "news":
        return noise(f"{fake.city()}: {fake.sentence(nb_words=9)}\n{fake.paragraph(nb_sentences=4)}\n{fake.paragraph(nb_sentences=3)}\nOfficials said the event drew thousands of spectators.")
    if kind == "travel":
        return noise(f"Trip itinerary to {fake.city()}\nDay 1: arrive, hotel check-in, beach walk\nDay 2: museum, local market, dinner\nDay 3: sightseeing and flight home\nPacking list: passport, sunscreen")
    if kind == "letter":
        return noise(f"Dear {fake.first_name()},\n{fake.paragraph(nb_sentences=4)}\nI hope you are doing well and look forward to seeing you soon.\nYours sincerely,\n{fake.name()}")
    return noise(f"README\nInstall dependencies with pip install -r requirements.txt\nRun the server with uvicorn. The API exposes REST endpoints and a React frontend. {fake.sentence()}\nLicense MIT")


GENERATORS = {"business": business, "education": education, "financial": financial,
              "medical": medical_form, "other": other}


def build(n_per_class, seed=0):
    random.seed(seed)
    Faker.seed(seed)
    return {k: [window(g()) for _ in range(n_per_class)] for k, g in GENERATORS.items()}


def window(text):
    """Randomly shorten a doc so length is not a shortcut feature."""
    if random.random() < 0.5 and len(text) > 250:
        n = random.randint(120, min(len(text), 2500))
        start = random.randint(0, max(0, len(text) - n))
        return text[start:start + n]
    return text


# ---------------------------------------------------------------- posters
# Infographics, slide covers, brochure covers: very little text, often just a
# title, OCR junk, and "Lorem ipsum" filler. The model must still get these right.
POSTER_TITLES = {
    "business": ["Business Growth Strategy", "Marketing Plan", "Startup Pitch Deck", "Sales Strategy", "Company Profile",
                 "Brand Strategy", "Project Management", "Business Proposal", "Quarterly Business Review", "Corporate Presentation",
                 "Customer Experience", "Entrepreneurship", "Team Leadership", "Product Launch Plan", "Marketing Report"],
    "education": ["Education", "Learning and Teaching", "School Curriculum", "Online Classes", "Study Skills", "Student Orientation",
                  "Academic Excellence", "University Admissions", "Back to School", "Classroom Activities", "Science Syllabus",
                  "Education Infographic", "Teachers Day", "Exam Preparation", "Student Handbook", "Graduation Ceremony"],
    "financial": ["How to Manage Your Finances", "Personal Finance Basics", "Budgeting 101", "Saving and Investing", "Financial Planning",
                  "Money Management", "Annual Financial Report", "Tax Guide", "Retirement Savings", "Finance Workshop",
                  "Smart Investing for Beginners", "Understanding Your Credit Score", "Finance and Banking", "Debt Free Journey",
                  "Stock Market Basics", "Savings and Budget Tips"],
    "medical": ["Medical Technology Breakthroughs", "Healthcare Innovation", "Patient Care Guide", "Hospital Services", "Health and Wellness",
                "Surgery Advances", "Public Health Awareness", "Medical Research", "Clinic Brochure", "Medical Conference",
                "Modern Medicine", "Nursing and Patient Safety", "Health Checkup Camp", "Medical Infographic", "Doctors Day", "Vaccination Drive"],
    "other": ["Summer Travel Guide", "Birthday Party Invitation", "Recipe Collection", "Photography Portfolio", "Music Festival",
              "Sports Day Highlights", "Nature and Wildlife", "Fashion Lookbook", "Wedding Invitation", "Gaming Tournament",
              "Art Exhibition", "Fitness Challenge", "Movie Night", "Home Decor Ideas", "Holiday Greetings", "Coffee Menu"],
}
POSTER_SUFFIX = ["", "", "Presentation", "Infographic", "Template", "Brochure", "Cover", "Slides"]
LOREM = ["Lorem ipsum dolor sit amet, consectetuer adipiscing elit.",
         "Lorem ipsum dolor sit amet, consectetuer adipiscing elit. Aenean commodo ligula eget dolor. Aenean massa.",
         "Cum sociis natoque penatibus et magnis dis parturient montes."]
OCR_JUNK = ["> ", "~", "o ", ", ", "..", "|", "- "]


def poster(label):
    title = pick(POSTER_TITLES[label])
    if random.random() < 0.5:
        title = " ".join(title.split())  # may be split over lines like real posters
        title = "\n".join(title.split()) if random.random() < 0.5 else title
    lines = [title]
    if random.random() < 0.4:
        lines.append(pick(POSTER_SUFFIX))
    if random.random() < 0.35:
        lines.append(fake.company().upper() + pick([" SCHOOL", " INSTITUTE", " GROUP", " ACADEMY", ""]))
    for _ in range(random.choice([0, 0, 2, 4, 8])):
        lines.append(pick(LOREM))
    if random.random() < 0.4:  # OCR noise
        lines = [l + pick(OCR_JUNK) if random.random() < 0.3 else l for l in lines]
    random.shuffle(lines) if random.random() < 0.2 else None
    return "\n".join(l for l in lines if l.strip())


_build_orig = build
def build(n_per_class, seed=0):
    out = _build_orig(n_per_class, seed)
    random.seed(seed + 99)
    return {k: [poster(k) for _ in range(n_per_class // 3)] + v for k, v in out.items()}
