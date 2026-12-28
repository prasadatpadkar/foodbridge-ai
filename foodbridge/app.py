"""FoodBridge AI - SDG 12 prototype. Run: python app.py"""
import os
from datetime import datetime, timedelta

from flask import Flask, abort, flash, g, redirect, render_template, request, url_for

from core import db, matcher, parser, safety
from core.chatbot import Assistant
from core.predictor import DAYS, SurplusPredictor

CO2E_PER_KG = 2.5   # approx. from FAO (2013): 3.3 Gt CO2e / 1.3 Gt food wastage
KG_PER_MEAL = 0.4   # prototype assumption


def create_app(db_path="foodbridge.db"):
    app = Flask(__name__)
    app.secret_key = os.environ.get("SECRET_KEY", os.urandom(16))
    predictor, assistant = SurplusPredictor(), Assistant()

    def con():
        if "db" not in g:
            g.db = db.connect(db_path)
        return g.db

    @app.teardown_appcontext
    def close(_):
        if "db" in g:
            g.db.close()

    def expire():
        con().execute("UPDATE donations SET status='Expired' WHERE status IN ('Available','Claimed') AND safe_until < ?",
                      (datetime.now().isoformat(),))
        con().commit()

    def stats():
        rows = con().execute("SELECT * FROM donations").fetchall()
        done = [r for r in rows if r["status"] == "Collected"]
        meals = sum(matcher.meals_equivalent(r["quantity"], r["unit"]) for r in done)
        kg = round(meals * KG_PER_MEAL, 1)
        return {"posted": len(rows), "collected": len(done), "meals": meals, "kg": kg,
                "co2": round(kg * CO2E_PER_KG, 1),
                "available": sum(r["status"] == "Available" for r in rows)}, done

    @app.route("/")
    def home():
        expire()
        return render_template("home.html", s=stats()[0])

    @app.route("/predict", methods=["GET", "POST"])
    def predict():
        form = {"planned": 400, "registered": 400, "day_of_week": 4}
        result, error = None, None
        if request.method == "POST":
            form = request.form
            try:
                planned, registered = int(form["planned"]), int(form["registered"])
                day = int(form["day_of_week"])
                if not (100 <= registered <= 600 and 0 < planned <= 1000 and 0 <= day <= 6):
                    raise ValueError
                flags = {k: int(k in form) for k in ("is_holiday_eve", "is_rainy", "is_exam_week", "special_menu")}
                result = predictor.predict(planned, day_of_week=day, registered=registered, **flags)
            except (ValueError, KeyError):
                error = "Registered diners must be 100-600 and planned meals 1-1000."
        return render_template("predict.html", days=DAYS, form=form, result=result,
                               error=error, m=predictor.metrics)

    @app.route("/donate", methods=["GET", "POST"])
    def donate():
        text, fields = "", None
        if request.method == "POST" and request.form.get("action") == "parse":
            text = request.form.get("text", "")
            fields = parser.parse(text)
        elif request.method == "POST":
            f = request.form
            try:
                qty, ago = float(f["quantity"]), float(f["hours_ago"])
                if not (0 < qty <= 5000 and 0 <= ago <= 72) or f["area"] not in matcher.AREAS:
                    raise ValueError
                if (f["unit"] not in ("meals", "kg", "packets") or f["diet"] not in ("veg", "non-veg")
                        or (f["category"], f["storage"]) not in safety.WINDOW_HOURS or not f["food"].strip()):
                    raise ValueError
            except (ValueError, KeyError):
                flash("Please check the fields: food, quantity and area are required. Hot holding applies to cooked food only.")
                return render_template("donate.html", text="", fields=f, areas=matcher.AREAS)
            prepared = datetime.now() - timedelta(hours=ago)
            until = safety.safe_until(f["category"], f["storage"], prepared)
            if until <= datetime.now():
                flash("Not published: this food is past its safe collection window. Please do not donate it.")
                return render_template("donate.html", text="", fields=f, areas=matcher.AREAS)
            cur = con().execute(
                "INSERT INTO donations(donor,food,quantity,unit,diet,category,storage,area,prepared_at,safe_until)"
                " VALUES(?,?,?,?,?,?,?,?,?,?)",
                (f.get("donor", "").strip() or "Anonymous", f["food"].strip(), qty, f["unit"], f["diet"],
                 f["category"], f["storage"], f["area"], prepared.isoformat(), until.isoformat()))
            con().commit()
            return redirect(url_for("match", donation_id=cur.lastrowid))
        return render_template("donate.html", text=text, fields=fields, areas=matcher.AREAS)

    def get_donation(donation_id):
        row = con().execute("SELECT * FROM donations WHERE id=?", (donation_id,)).fetchone()
        if row is None:
            abort(404)
        return row

    def matches_for(row):
        return matcher.rank(dict(row), datetime.now(), datetime.fromisoformat(row["safe_until"]))

    @app.route("/match/<int:donation_id>")
    def match(donation_id):
        expire()
        row = get_donation(donation_id)
        return render_template("match.html", d=row, matches=matches_for(row) if row["status"] == "Available" else [])

    @app.post("/claim/<int:donation_id>")
    def claim(donation_id):
        expire()
        row = get_donation(donation_id)
        ngo = request.form.get("ngo")
        if row["status"] == "Available" and ngo in [m["name"] for m in matches_for(row)]:
            con().execute("UPDATE donations SET status='Claimed', ngo=? WHERE id=?", (ngo, donation_id))
            con().commit()
            flash(f"Claimed by {ngo}.")
        return redirect(url_for("listings"))

    @app.post("/collect/<int:donation_id>")
    def collect(donation_id):
        expire()
        con().execute("UPDATE donations SET status='Collected' WHERE id=? AND status='Claimed'", (donation_id,))
        con().commit()
        return redirect(url_for("listings"))

    @app.route("/listings")
    def listings():
        expire()
        rows = con().execute("SELECT * FROM donations ORDER BY id DESC").fetchall()
        return render_template("listings.html", rows=rows)

    @app.route("/assistant", methods=["GET", "POST"])
    def chat():
        history = []
        if request.method == "POST":
            questions = request.form.getlist("past") + [request.form.get("q", "").strip()]
            history = [(q, assistant.reply(q)) for q in questions[-6:] if q]
        return render_template("assistant.html", history=history)

    @app.route("/impact")
    def impact():
        expire()
        s, done = stats()
        by_area = {}
        for r in done:
            by_area[r["area"]] = by_area.get(r["area"], 0) + matcher.meals_equivalent(r["quantity"], r["unit"])
        return render_template("impact.html", s=s, by_area=sorted(by_area.items(), key=lambda x: -x[1]))

    @app.template_filter("clock")
    def clock(value):
        return datetime.fromisoformat(value).strftime("%d %b, %I:%M %p")

    return app


if __name__ == "__main__":
    create_app().run(port=int(os.environ.get("PORT", 5000)))
