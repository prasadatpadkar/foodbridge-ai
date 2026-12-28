"""Rebuild the project report with your own details.

    pip install reportlab pillow
    python docs/make_report.py --name "Asha Rao" --github https://github.com/asha/foodbridge-ai
"""
import argparse
import re
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

ap = argparse.ArgumentParser()
ap.add_argument("--name", default="")
ap.add_argument("--github", default="")
args = ap.parse_args()

SHOTS = Path(__file__).parent / "screenshots"
safe_name = re.sub(r"[^\w]+", "", args.name) or "YourName"
OUT = f"SDG_FoodBridgeAI_{safe_name}.pdf"
GREEN = colors.HexColor("#1f6f4a")
W = A4[0] - 4 * cm

ss = getSampleStyleSheet()
body = ParagraphStyle("b", parent=ss["Normal"], fontSize=11, leading=15.5, spaceAfter=7)
bullet = ParagraphStyle("bl", parent=body, leftIndent=14, bulletIndent=3, spaceAfter=3)
h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontSize=15, textColor=GREEN, spaceBefore=10, spaceAfter=8)
h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=12, textColor=GREEN, spaceAfter=4)
cell = ParagraphStyle("c", parent=body, fontSize=10, leading=13, spaceAfter=0)
center = ParagraphStyle("ct", parent=body, alignment=1, fontSize=13, leading=19)

story = []
P = lambda t, s=body: story.append(Paragraph(t, s))
H = lambda t: P(t, h1)
S = lambda t: P(t, h2)


def B(*items):
    for i in items:
        story.append(Paragraph(i, bullet, bulletText="•"))


def table(rows, widths):
    t = Table([[Paragraph(c, cell) for c in r] for r in rows], colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), .5, colors.HexColor("#c9d6cc")),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e3efe6")),
                           ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    story.extend([t, Spacer(1, 10)])


def missing(text):
    return f'<font color="#c0392b"><b>[{text}]</b></font>'


name = escape(args.name) if args.name else missing("YOUR NAME")
link = (f'<link href="{escape(args.github)}" color="blue">{escape(args.github)}</link>'
        if args.github else missing("PASTE YOUR GITHUB REPOSITORY LINK HERE"))

# Cover
story.append(Spacer(1, 4 * cm))
P("FoodBridge AI", ParagraphStyle("t", parent=ss["Title"], fontSize=32, leading=38, textColor=GREEN))
P("Predicting and redistributing surplus food", center)
story.append(Spacer(1, 1 * cm))
P("Artificial Intelligence Final Project<br/>Build a Solution for a Sustainable Development Goal<br/>"
  "<b>SDG 12: Responsible Consumption and Production</b>", center)
story.append(Spacer(1, 2 * cm))
P(f"Submitted by: {name}", center)
P(f"GitHub: {link}", center)
story.append(Spacer(1, 2 * cm))
table([["Section", "Title"]] + [[str(i), t] for i, t in enumerate(
    ["Selected SDG and reason for selection", "Problem statement", "Project objective",
     "Proposed solution and solution description", "Project features", "Technology stack",
     "Project screenshots", "Open source repository", "Future scope"], 1)], [2.5 * cm, W - 2.5 * cm])
story.append(PageBreak())

H("1. Selected SDG and Reason for Selection")
P("<b>Selected goal:</b> SDG 12, Responsible Consumption and Production.")
P("SDG 12 is about using resources efficiently and cutting waste in how goods are produced and consumed. "
  "This project works on <b>Target 12.3</b>: halve per-person food waste at retail and consumer level by 2030.")
P("<b>Why it matters:</b> UNEP's Food Waste Index Report 2024 estimates that about 1.05 billion tonnes of food "
  "were wasted in 2022, close to one fifth of the food available to consumers, while about 783 million people "
  "faced hunger. Wasted food also wastes the water, land, energy and labour used to produce it, and adds "
  "greenhouse gas emissions. The topic was selected because it is visible in daily life and a small, "
  "local software tool can act on it.")

H("2. Problem Statement")
S("What is the problem?")
P("Hostel messes, office canteens, restaurants and event venues often cook more than is eaten, because the number "
  "of diners is guessed. The leftover food is frequently thrown away: there is no quick way to find an organisation "
  "that can take it, and cooked food stays safe only for a short time.")
S("Where does it exist?")
P("In institutional and event kitchens, especially in large cities. This prototype uses Bengaluru localities as its "
  "example setting. In India, the UNEP 2024 estimate for household food waste alone is about 55 kg per person a year, "
  "roughly 78 million tonnes. That figure shows the scale of the wider issue; it does not measure canteen waste.")
S("Who is affected?")
B("People facing food insecurity, including shelter residents and children's homes.",
  "Kitchen operators, who pay for ingredients, fuel and labour that are thrown away.",
  "NGOs and volunteers, who receive offers late or without clear details.",
  "Communities and the environment, through landfill waste and emissions.")
S("Why is it serious?")
P("WHO advises that cooked food should not stay at room temperature for more than 2 hours. A donation arranged "
  "through a chain of phone calls can easily miss that window, so edible food becomes waste.")
S("What could happen if it is not solved?")
P("Avoidable spending continues, nearby people miss meals that were available, landfill load and emissions grow, "
  "and India and other countries fall further from the 2030 target.")

H("3. Project Objective")
P("To build a web application that helps a kitchen <b>cook closer to real demand</b> and, when food is still left, "
  "<b>get it to a suitable NGO before it becomes unsafe</b>. Specific objectives:")
B("Estimate how many people will eat and suggest how many meals to cook.",
  "Let a donor post surplus food in under a minute.",
  "Block food that is past its collection window.",
  "Rank NGOs by distance, capacity and diet acceptance.",
  "Track each donation and report the estimated impact.")

H("4. Proposed Solution and Solution Description")
P("FoodBridge AI is a web application with two lines of defence against waste: <b>prevent</b> surplus by "
  "prediction, and <b>recover</b> surplus by fast matching.")
S("How the system works")
table([["Step", "What happens", "Method"],
       ["1. Predict", "Manager enters diners, day, holiday, rain, exam week and menu.", "Random Forest regression"],
       ["2. Describe", "Donor types one sentence; the app fills the form for review.", "Rule-based text parsing"],
       ["3. Check", "A collect-before time is set from food category and storage.", "Safety rules"],
       ["4. Match", "Unsuitable or too-distant NGOs are removed; the rest are ranked.", "Weighted scoring"],
       ["5. Track", "Status moves Available, Claimed, Collected (or Expired).", "SQLite database"],
       ["6. Report", "Meals, kilograms and CO<sub>2</sub>e are totalled.", "Dashboard"]],
      [2.6 * cm, 9.4 * cm, W - 12 * cm])
S("Architecture")
P("Browser (HTML, CSS)  →  Flask server  →  AI and rule modules (predictor, parser, safety, matcher, assistant)  →  SQLite")
S("The prediction model")
P("The model learns the share of registered diners who actually eat. No open canteen-level dataset was used: it is "
  "trained on 1,200 <b>synthetic</b> records and tested on 300. Its mean absolute error is <b>9.1 meals</b>, against "
  "<b>30.1 meals</b> for a baseline that assumes average turnout. This shows the method can learn the patterns built "
  "into the data; it is not evidence of accuracy in a real kitchen. The suggested quantity adds a 5% buffer.")
S("Matching score")
P("An NGO is considered only if it accepts the diet type and can arrive in time (30 minutes handling plus travel at "
  "18 km/h). Score = 50% nearness + 30% share of the donation it can take + 20% size fit.")
S("Who will use it")
P("Kitchen and mess managers, restaurants, event organisers, grocery sellers, NGOs and volunteers.")

H("5. Project Features")
for title, text in [
    ("Home dashboard", "Shows donations posted, available food, meals collected and estimated emissions avoided."),
    ("Surplus prediction", "Estimates diners and likely surplus, and suggests a cooking quantity. Model error is shown on screen."),
    ("One-sentence donation", "Reads quantity, food, diet, storage, age and area from plain English. The user checks the fields."),
    ("Safety window", "Sets a collect-before time and refuses to publish food that is already past it."),
    ("Smart NGO matching", "Ranks up to three suitable organisations with distance, time and capacity."),
    ("Claim and tracking", "An NGO claims a donation and it is later marked collected. Old listings expire."),
    ("AI assistant", "Answers common questions using TF-IDF similarity, and says so when it is not sure."),
    ("Impact dashboard", "Totals meals, food weight and CO<sub>2</sub>e, with a chart of meals by area.")]:
    B(f"<b>{title}.</b> {text}")

H("6. Technology Stack")
table([["Layer", "Technology"],
       ["Language", "Python 3"], ["Web framework", "Flask, Jinja templates"],
       ["Machine learning", "scikit-learn RandomForestRegressor, pandas, NumPy"],
       ["NLP", "scikit-learn TF-IDF with cosine similarity; regular expressions"],
       ["Database", "SQLite"], ["Frontend", "HTML5, CSS3 (responsive)"],
       ["Testing", "pytest (7 tests)"], ["Version control", "Git and GitHub"]], [4.5 * cm, W - 4.5 * cm])
P("The application runs on a laptop with no paid API or API key.")

story.append(PageBreak())
H("7. Project Screenshots (Proof of Work)")
P("Captured from the running application. Organisations and donations shown are fictional sample data.")
for i, (f, caption) in enumerate([
    ("01_home", "Homepage with live summary"),
    ("02_predict", "Surplus prediction for a Friday before a holiday"),
    ("03_donate", "One sentence converted into a filled donation form"),
    ("04_match", "NGOs ranked for the new donation"),
    ("05_claimed", "Donation claimed by an NGO"),
    ("06_collected", "Status updated to Collected"),
    ("07_assistant", "Assistant answering user questions"),
    ("08_impact", "Impact dashboard"),
    ("09_unsafe_blocked", "Food cooked 5 hours ago is refused")], 1):
    path = str(SHOTS / f"{f}.png")
    iw, ih = ImageReader(path).getSize()
    width = W * 0.94
    img = Image(path, width=width, height=width * ih / iw)
    frame = Table([[img]])
    frame.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), .8, colors.HexColor("#9fb3a5"))]))
    story.append(KeepTogether([Paragraph(f"Figure {i}: {caption}", h2), frame, Spacer(1, 12)]))

H("8. Open Source Repository")
P(f"<b>Repository link:</b> {link}")
P("The repository holds the source code, tests, screenshots, a README and an MIT licence.")
S("Run the project")
P('<font name="Courier">pip install -r requirements.txt<br/>python seed.py<br/>python app.py</font><br/>'
  "Then open http://127.0.0.1:5000")
S("Current limitations")
B("Training data is synthetic and NGOs are fictional.",
  "Safety windows other than the 2-hour room-temperature rule are assumptions; receivers must inspect all food.",
  "Impact figures assume 0.4 kg per meal and about 2.5 kg CO<sub>2</sub>e per kg of food.",
  "There is no login or verification of donors and NGOs, and no live maps or notifications.",
  "Text parsing and the assistant understand a limited range of English phrasing.")

H("9. Future Scope")
B("Train on real attendance records from a pilot mess, and retrain regularly.",
  "Add verified logins for donors and NGOs.",
  "Use live maps for routing and volunteer pickup.",
  "Send SMS or WhatsApp alerts when food is listed.",
  "Build an Android and iOS app, with Hindi, Kannada and other languages.",
  "Add photo-based food recognition as a support for, not a replacement of, human safety checks.",
  "Connect a generative AI model for a more flexible assistant.")

H("References")
for text, url in [
    ("UNEP, Food Waste Index Report 2024", "https://www.unep.org/resources/publication/food-waste-index-report-2024"),
    ("UNEP press release on the 2024 report", "https://www.unep.org/news-and-stories/press-release/world-squanders-over-1-billion-meals-day-un-report"),
    ("WHO, Five Keys to Safer Food", "https://www.who.int/publications/i/item/9789241594639"),
    ("FAO (2013), Food Wastage Footprint", "https://www.fao.org/4/i3347e/i3347e.pdf")]:
    B(f'{text}: <link href="{url}" color="blue">{url}</link>')


def footer(c, d):
    c.setFont("Helvetica", 8.5)
    c.setFillColor(colors.grey)
    c.drawString(2 * cm, 1.1 * cm, "FoodBridge AI · SDG 12")
    c.drawRightString(A4[0] - 2 * cm, 1.1 * cm, f"Page {d.page}")


SimpleDocTemplate(OUT, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.7 * cm,
                  bottomMargin=1.8 * cm, title="FoodBridge AI - SDG 12 Project", author=args.name or "Student"
                  ).build(story, onFirstPage=footer, onLaterPages=footer)
print("Wrote", OUT)
