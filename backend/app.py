import os
from io import BytesIO

import pandas as pd
from flask import Flask, flash, make_response, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from analytics import apply_filters, build_customer_segments, build_insights, build_product_analytics, format_currency
from auth import login_required
from chatbot import get_chatbot_reply
from forecasting import build_forecast
from models import get_db_connection, init_db, load_data
from recommendations import build_recommendations, build_similarity_matrix

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret-key")

init_db()

RECOMMENDATION_CACHE = {}


def get_recommendation_context(data: pd.DataFrame):
    cache_key = (len(data), data["invoiceno"].nunique() if "invoiceno" in data.columns else 0)
    if cache_key not in RECOMMENDATION_CACHE:
        similarity_df, products = build_similarity_matrix(data)
        RECOMMENDATION_CACHE[cache_key] = {"similarity_df": similarity_df, "products": products}
    return RECOMMENDATION_CACHE[cache_key]


@app.context_processor
def inject_user():
    return {"current_user": session.get("user_name")}


@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or not password:
            flash("All fields are required.", "danger")
            return redirect(url_for("register"))

        conn = get_db_connection()
        existing = conn.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if existing:
            flash("An account with that email already exists.", "warning")
            conn.close()
            return redirect(url_for("register"))

        conn.execute(
            "INSERT INTO users (name, email, password_hash, created_at) VALUES (?, ?, ?, datetime('now'))",
            (name, email, generate_password_hash(password)),
        )
        conn.commit()
        conn.close()
        flash("Registration successful. Please log in.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        conn = get_db_connection()
        user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        conn.close()

        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            flash("Welcome back!", "success")
            return redirect(url_for("dashboard"))

        session.pop("user_id", None)
        session.pop("user_name", None)
        flash("Invalid email or password.", "danger")
        return redirect(url_for("login"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    data = load_data()
    filtered = apply_filters(data, request.args)

    revenue = float(filtered["revenue"].sum())
    orders = int(filtered["invoiceno"].nunique())
    customers = int(filtered["customerid"].dropna().nunique())
    products_sold = int(filtered["quantity"].sum())
    average_order = revenue / orders if orders else 0

    monthly = filtered.groupby(filtered["invoicedate"].dt.to_period("M"))["revenue"].sum().reset_index()
    monthly["invoicedate"] = monthly["invoicedate"].astype(str)

    context = {
        "title": "Dashboard",
        "kpis": [
            {"title": "Total Revenue", "value": format_currency(revenue)},
            {"title": "Total Orders", "value": f"{orders:,}"},
            {"title": "Total Customers", "value": f"{customers:,}"},
            {"title": "Average Order Value", "value": format_currency(average_order)},
            {"title": "Products Sold", "value": f"{products_sold:,}"},
        ],
        "monthly_labels": monthly["invoicedate"].tolist(),
        "monthly_values": [round(float(v), 2) for v in monthly["revenue"].tolist()],
        "insights": build_insights(filtered),
        "countries": sorted(filtered["country"].dropna().unique().tolist()),
        "products": sorted(filtered["description"].dropna().unique().tolist()),
    }
    return render_template("dashboard.html", **context)


@app.route("/analytics")
@login_required
def analytics():
    data = load_data()
    filtered = apply_filters(data, request.args)

    if filtered.empty:
        monthly_revenue = pd.DataFrame(columns=["invoicedate", "revenue"])
        monthly_orders = pd.DataFrame(columns=["invoicedate", "invoiceno"])
        revenue_by_country_data = []
        top_products_data = []
        top_customers_data = []
        revenue_distribution_data = []
        product_analytics = {"top": [], "bottom": [], "ranking": []}
        customer_segments = {"segments": [], "segment_summary": [], "pie": []}
    else:
        monthly_revenue = filtered.groupby(filtered["invoicedate"].dt.to_period("M"))["revenue"].sum().reset_index()
        monthly_orders = filtered.groupby(filtered["invoicedate"].dt.to_period("M"))["invoiceno"].nunique().reset_index()
        monthly_revenue["invoicedate"] = monthly_revenue["invoicedate"].astype(str)
        monthly_orders["invoicedate"] = monthly_orders["invoicedate"].astype(str)

        revenue_by_country = filtered.groupby("country")["revenue"].sum().sort_values(ascending=False).head(10)
        revenue_by_country_data = [{"label": str(label), "value": round(float(value), 2)} for label, value in revenue_by_country.items()]

        top_products = filtered.groupby("description")["revenue"].sum().sort_values(ascending=False).head(10)
        top_products_data = [{"label": str(label), "value": round(float(value), 2)} for label, value in top_products.items()]

        top_customers = filtered.groupby("customerid")["revenue"].sum().sort_values(ascending=False).head(10)
        top_customers_data = [{"label": str(label), "value": round(float(value), 2)} for label, value in top_customers.items()]

        revenue_values = filtered["revenue"].fillna(0)
        revenue_distribution = pd.cut(revenue_values, bins=6, labels=["0-250", "250-500", "500-1000", "1000-2500", "2500-5000", "5000+"], include_lowest=True)
        revenue_distribution_counts = pd.Series(revenue_distribution).value_counts().sort_index()
        revenue_distribution_data = [{"label": str(label), "value": int(count)} for label, count in revenue_distribution_counts.items()]

        product_analytics = build_product_analytics(filtered)
        customer_segments = build_customer_segments(filtered)

    context = {
        "title": "Sales & Customer Analytics",
        "monthly_revenue_labels": monthly_revenue["invoicedate"].tolist() if not monthly_revenue.empty else [],
        "monthly_revenue_values": [round(float(v), 2) for v in monthly_revenue["revenue"].tolist()] if not monthly_revenue.empty else [],
        "monthly_order_labels": monthly_orders["invoicedate"].tolist() if not monthly_orders.empty else [],
        "monthly_order_values": [int(v) for v in monthly_orders["invoiceno"].tolist()] if not monthly_orders.empty else [],
        "country_labels": [item["label"] for item in revenue_by_country_data],
        "country_values": [item["value"] for item in revenue_by_country_data],
        "product_labels": [item["label"] for item in top_products_data],
        "product_values": [item["value"] for item in top_products_data],
        "customer_labels": [item["label"] for item in top_customers_data],
        "customer_values": [item["value"] for item in top_customers_data],
        "distribution_labels": [item["label"] for item in revenue_distribution_data],
        "distribution_values": [item["value"] for item in revenue_distribution_data],
        "product_analytics": product_analytics,
        "customer_segments": customer_segments,
        "countries": sorted(filtered["country"].dropna().astype(str).unique().tolist()),
        "products": sorted(filtered["description"].dropna().astype(str).unique().tolist()),
    }
    return render_template("analytics.html", **context)


@app.route("/forecast")
@login_required
def forecast():
    data = load_data()
    filtered = apply_filters(data, request.args)
    forecast_30 = build_forecast(filtered, horizon=30)
    forecast_90 = build_forecast(filtered, horizon=90)
    context = {
        "title": "Sales Forecasting",
        "forecast_30": forecast_30,
        "forecast_90": forecast_90,
        "countries": sorted(filtered["country"].dropna().unique().tolist()),
        "products": sorted(filtered["description"].dropna().unique().tolist()),
    }
    return render_template("forecast.html", **context)


@app.route("/recommendations")
@login_required
def recommendations():
    data = load_data()
    filtered = apply_filters(data, request.args)
    product_name = request.args.get("product") or None

    recommendation_context = get_recommendation_context(filtered)
    similarity_df = recommendation_context["similarity_df"]
    products = recommendation_context["products"]

    recommendations_data = []
    if similarity_df is not None and not similarity_df.empty and product_name:
        recommendations_data = build_recommendations(filtered, product_name, top_n=5)

    context = {
        "title": "Recommendations",
        "recommendations": recommendations_data,
        "products": sorted(products),
        "selected_product": product_name,
    }
    return render_template("recommendations.html", **context)


@app.route("/chatbot", methods=["GET", "POST"])
@login_required
def chatbot():
    data = load_data()
    conn = get_db_connection()
    history = conn.execute("SELECT question, answer, created_at FROM chat_history WHERE user_id = ? ORDER BY id DESC LIMIT 10", (session["user_id"],)).fetchall()
    conn.close()

    if request.method == "POST":
        question = request.form.get("question", "").strip()
        if question:
            answer = get_chatbot_reply(question, data)
            conn = get_db_connection()
            conn.execute(
                "INSERT INTO chat_history (user_id, question, answer, created_at) VALUES (?, ?, ?, datetime('now'))",
                (session["user_id"], question, answer),
            )
            conn.commit()
            conn.close()
            flash("Assistant response generated.", "success")
            history = [{"question": question, "answer": answer, "created_at": "Just now"}] + list(history)

    context = {"title": "AI Assistant", "history": history}
    return render_template("chatbot.html", **context)


@app.route("/export/<export_type>")
@login_required
def export_report(export_type):
    data = load_data()
    if export_type == "csv":
        output = data.to_csv(index=False)
        response = make_response(output)
        response.headers["Content-Disposition"] = "attachment; filename=retail_report.csv"
        response.mimetype = "text/csv"
    elif export_type == "excel":
        output = BytesIO()
        data.to_excel(output, index=False)
        output.seek(0)
        response = make_response(output.getvalue())
        response.headers["Content-Disposition"] = "attachment; filename=retail_report.xlsx"
        response.mimetype = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    elif export_type == "pdf":
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas

        output = BytesIO()
        pdf = canvas.Canvas(output, pagesize=letter)
        pdf.setTitle("Retail Analytics Report")
        pdf.drawString(50, 760, "Retail Analytics Report")
        pdf.drawString(50, 740, f"Revenue: {format_currency(float(data['revenue'].sum()))}")
        pdf.drawString(50, 720, f"Orders: {int(data['invoiceno'].nunique())}")
        pdf.drawString(50, 700, f"Customers: {int(data['customerid'].dropna().nunique())}")
        pdf.save()
        output.seek(0)
        response = make_response(output.getvalue())
        response.headers["Content-Disposition"] = "attachment; filename=retail_report.pdf"
        response.mimetype = "application/pdf"
    else:
        flash("Unsupported export type.", "danger")
        return redirect(url_for("dashboard"))

    conn = get_db_connection()
    conn.execute("INSERT INTO saved_reports (user_id, report_type, created_at) VALUES (?, ?, datetime('now'))", (session["user_id"], export_type))
    conn.commit()
    conn.close()
    return response


if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", threaded=True)