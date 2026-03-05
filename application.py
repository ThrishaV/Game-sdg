from flask import Flask, render_template, request, redirect, session, url_for

app = Flask(__name__)
app.secret_key = "sdg_secret_key"

# =========================
# SDG-Based Scenarios
# =========================

scenarios = [
    {
        "sdg": "SDG 6 - Clean Water and Sanitation",
        "question": "Your village is facing severe water shortage.",
        "options": {
            "A": {
                "text": "Build Borewell (Short-term fix)",
                "economy": 10,
                "environment": -10,
                "happiness": 5,
                "feedback": "Overuse of groundwater can cause long-term environmental damage."
            },
            "B": {
                "text": "Invest in Rainwater Harvesting (Sustainable solution)",
                "economy": -5,
                "environment": 15,
                "happiness": 10,
                "feedback": "Sustainable water systems align with SDG 6 goals."
            },
            "C": {
                "text": "Do Nothing",
                "economy": 0,
                "environment": -15,
                "happiness": -10,
                "feedback": "Inaction can worsen social inequality and water crisis."
            }
        }
    },
    {
        "sdg": "SDG 12 - Responsible Consumption and Production",
        "question": "Waste management crisis in your town.",
        "options": {
            "A": {
                "text": "Open Dump Yard",
                "economy": 10,
                "environment": -15,
                "happiness": -5,
                "feedback": "Open dumping increases pollution and health risks."
            },
            "B": {
                "text": "Build Recycling Plant",
                "economy": -10,
                "environment": 20,
                "happiness": 15,
                "feedback": "Recycling promotes sustainability and reduces waste footprint."
            },
            "C": {
                "text": "Burn Waste",
                "economy": 5,
                "environment": -20,
                "happiness": -10,
                "feedback": "Burning waste causes air pollution and health hazards."
            }
        }
    },
    {
        "sdg": "SDG 4 - Quality Education",
        "question": "You must decide education funding policy.",
        "options": {
            "A": {
                "text": "Invest in Digital Education",
                "economy": -5,
                "environment": 5,
                "happiness": 20,
                "feedback": "Education empowers communities and drives sustainable growth."
            },
            "B": {
                "text": "Reduce Education Budget",
                "economy": 10,
                "environment": 0,
                "happiness": -20,
                "feedback": "Underfunding education widens inequality gaps."
            },
            "C": {
                "text": "Maintain Current System",
                "economy": 0,
                "environment": 0,
                "happiness": 0,
                "feedback": "No reform may slow long-term development."
            }
        }
    }
]

# =========================
# Routes
# =========================

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        session["player"] = request.form.get("name")
        session["economy"] = 50
        session["environment"] = 50
        session["happiness"] = 50
        session["round"] = 0
        session["history"] = []
        session["last_feedback"] = None
        return redirect(url_for("game"))
    return render_template("index.html")


@app.route("/game", methods=["GET", "POST"])
def game():
    if request.method == "POST":
        choice = request.form.get("choice")
        round_num = session["round"]

        if choice:
            selected = scenarios[round_num]["options"][choice]

            session["economy"] += selected["economy"]
            session["environment"] += selected["environment"]
            session["happiness"] += selected["happiness"]
            session["last_feedback"] = selected["feedback"]

            session["history"].append({
                "economy": session["economy"],
                "environment": session["environment"],
                "happiness": session["happiness"]
            })

        session["round"] += 1

    # Game Over Condition
    if (session["economy"] <= 20 or
        session["environment"] <= 20 or
        session["happiness"] <= 20):
        return redirect(url_for("result", gameover="true"))

    if session["round"] >= len(scenarios):
        return redirect(url_for("result"))

    current = scenarios[session["round"]]

    return render_template("game.html",
                           scenario=current,
                           economy=session["economy"],
                           environment=session["environment"],
                           happiness=session["happiness"],
                           feedback=session.get("last_feedback"))


@app.route("/result")
def result():
    gameover = request.args.get("gameover")

    final_score = session["economy"] + session["environment"] + session["happiness"]

    leaderboard = session.get("leaderboard", [])
    leaderboard.append({
        "name": session["player"],
        "score": final_score
    })

    leaderboard = sorted(leaderboard, key=lambda x: x["score"], reverse=True)
    session["leaderboard"] = leaderboard[:5]

    return render_template("result.html",
                           economy=session["economy"],
                           environment=session["environment"],
                           happiness=session["happiness"],
                           final_score=final_score,
                           history=session["history"],
                           gameover=gameover)


@app.route("/leaderboard")
def leaderboard():
    return render_template("leaderboard.html",
                           leaderboard=session.get("leaderboard", []))


if __name__ == "__main__":
    app.run(debug=True)