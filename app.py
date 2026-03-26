from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
import random
import numpy as np

app = Flask(
    __name__,
    template_folder="../frontend/templates",
    static_folder="../frontend/static"
)

CORS(app)


# ---------------------------------------------------
# HOME ROUTE
# ---------------------------------------------------

@app.route("/")
def index():
    return render_template("index.html")


# ---------------------------------------------------
# PLATFORM STATUS
# ---------------------------------------------------

@app.route("/api/status")
def status():

    return jsonify({
        "platform": "SolarChain",
        "status": "running",
        "version": "1.0",
        "type": "Decentralized Energy Trading SaaS"
    })


# ---------------------------------------------------
# ENERGY MARKET ANALYTICS
# ---------------------------------------------------

@app.route("/api/market/stats")
def market_stats():

    stats = {
        "active_producers": random.randint(10,50),
        "active_consumers": random.randint(50,150),
        "total_energy_traded": random.randint(1000,5000),
        "avg_market_price": round(random.uniform(1.2,4.5),2)
    }

    return jsonify(stats)


# ---------------------------------------------------
# AI DEMAND PREDICTION
# ---------------------------------------------------

@app.route("/api/ai/demand")
def demand_prediction():

    months = [
        "Jan","Feb","Mar","Apr","May","Jun",
        "Jul","Aug","Sep","Oct","Nov","Dec"
    ]

    demand = np.random.normal(80,15,12).astype(int)

    data = {
        "labels": months,
        "prediction": demand.tolist()
    }

    return jsonify(data)


# ---------------------------------------------------
# ENERGY PRICE FORECAST
# ---------------------------------------------------

@app.route("/api/ai/price")
def price_forecast():

    days = list(range(1,15))

    prices = [round(random.uniform(1,5),2) for _ in days]

    return jsonify({
        "days": days,
        "prices": prices
    })


# ---------------------------------------------------
# REAL TIME MARKET FEED
# ---------------------------------------------------

@app.route("/api/feed")
def activity_feed():

    events = [

        "Producer listed 50 kWh energy",
        "Consumer purchased 10 kWh",
        "Market price updated",
        "New trade executed",
        "Energy demand increased",
        "Blockchain event recorded"

    ]

    feed = []

    for i in range(5):

        feed.append({
            "event": random.choice(events),
            "time": f"{random.randint(1,59)} seconds ago"
        })

    return jsonify(feed)


# ---------------------------------------------------
# TRADE REPORT GENERATOR
# ---------------------------------------------------

@app.route("/api/reports/trades")
def trade_report():

    trades = []

    for i in range(10):

        trades.append({
            "trade_id": i+1,
            "energy_id": random.randint(1,5),
            "buyer": "0xA3F...9B2",
            "units": random.randint(5,50),
            "price": round(random.uniform(1,4),2)
        })

    return jsonify(trades)


# ---------------------------------------------------
# START SERVER
# ---------------------------------------------------

if __name__ == "__main__":

    print("SolarChain SaaS Platform Running")

    app.run(
        host="0.0.0.0",
        port=5050,
        debug=True
    )