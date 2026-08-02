# AI Retail Analytics Platform

An end-to-end Retail Analytics Platform that helps businesses analyze sales performance, understand customer behavior, generate product recommendations, and make data-driven decisions through interactive dashboards and machine learning techniques.

## 🚀 Features

### 🔐 Authentication

* User Registration
* User Login & Logout
* Password Hashing using Werkzeug
* Session Management
* Protected Routes
* SQLite Database Integration

### 📊 Dashboard Analytics

* Total Revenue
* Total Orders
* Total Customers
* Average Order Value
* Monthly Revenue Trends
* Monthly Order Trends

### 📈 Sales Analytics

* Revenue by Country
* Top Selling Products
* Top Customers by Revenue
* Revenue Distribution Analysis
* Interactive Filters:

  * Date Range
  * Country
  * Product

### 👥 Customer Segmentation

* RFM Analysis (Recency, Frequency, Monetary)
* K-Means Clustering
* Customer Categories:

  * VIP Customers
  * Loyal Customers
  * Regular Customers
  * At-Risk Customers

### 🎯 Product Recommendation Engine

* Collaborative Filtering
* Frequently Bought Together Analysis
* Personalized Product Recommendations
* Customer Purchase Pattern Analysis

### 🔮 Sales Forecasting

* Future Sales Prediction
* Trend Analysis
* Business Planning Support

### 🤖 AI Business Insights

* Best Performing Products
* Highest Revenue Months
* Customer Revenue Contributions
* Sales Growth Insights

### 📑 Report Export

* CSV Export
* Excel Export
* PDF Export

---

## 🛠️ Tech Stack

### Backend

* Python
* Flask
* Pandas
* NumPy
* Scikit-Learn
* SQLite

### Frontend

* HTML
* CSS
* JavaScript
* Chart.js

### Machine Learning

* K-Means Clustering
* RFM Analysis
* Collaborative Filtering
* Forecasting Models

---

## 📂 Project Structure

```text
AI-Retail-Analytics-Platform/
│
├── app.py
├── models.py
├── auth.py
├── analytics.py
├── forecasting.py
├── recommendations.py
├── chatbot.py
├── requirements.txt
│
├── database/
│   └── retail.db
│
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── analytics.html
│   ├── recommendations.html
│   ├── forecast.html
│   └── chatbot.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── app.js
│   └── images/
│
└── online_retail.xlsx
```

---

## 📊 Dataset

This project uses the **UCI Online Retail Dataset**, which contains transactional data from a UK-based online retail store.

### Dataset Features

* InvoiceNo
* StockCode
* Description
* Quantity
* InvoiceDate
* UnitPrice
* CustomerID
* Country

Dataset Source:

[UCI Machine Learning Repository - Online Retail Dataset](https://archive.ics.uci.edu/ml/datasets/online+retail?utm_source=chatgpt.com)

---

## ⚙️ Installation

### Clone Repository

```bash
git clone https://github.com/yourusername/AI-Retail-Analytics-Platform.git

cd AI-Retail-Analytics-Platform
```

### Create Virtual Environment

```bash
python -m venv venv
```

### Activate Environment

Windows:

```bash
venv\Scripts\activate
```

Linux / Mac:

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

---

## ▶️ Run Application

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

---

## 📸 Dashboard Modules

### Dashboard

* Revenue KPIs
* Orders KPIs
* Customer KPIs
* Sales Overview

### Analytics

* Monthly Revenue Trend
* Monthly Orders Trend
* Revenue by Country
* Product Analytics

### Recommendations

* Similar Product Suggestions
* Frequently Bought Together Products

### Forecasting

* Future Sales Prediction
* Business Trend Analysis

---

## 🎯 Business Impact

The platform helps retailers:

* Improve sales performance analysis
* Identify top-performing products
* Understand customer purchasing behavior
* Create targeted marketing campaigns
* Increase cross-selling opportunities
* Forecast future demand
* Support data-driven business decisions

---

## 🔮 Future Enhancements

* Real-Time Analytics
* Inventory Optimization
* AI Chat Assistant (Gemini/OpenAI)
* Multi-Store Retail Support
* Cloud Deployment (AWS/Azure)
* Advanced Deep Learning Forecasting
* Mobile Application

---

## 👨‍💻 Author

**Siri Poojitha**

B.Tech CSE (AI & ML)
GITAM University, Visakhapatnam

GitHub: [siripoojitha2908](https://github.com/siripoojitha2908?utm_source=chatgpt.com)

---

## ⭐ Acknowledgements

* UCI Machine Learning Repository
* Flask Documentation
* Scikit-Learn Documentation
* Chart.js Documentation

If you found this project useful, consider giving it a ⭐ on GitHub.


<img width="626" height="416" alt="image" src="https://github.com/user-attachments/assets/fd788ae0-97c5-4b6c-86bb-ee77532101b4" />

<img width="945" height="473" alt="image" src="https://github.com/user-attachments/assets/18b7660f-b7c0-4e52-94b5-d71bda9c2a6d" />

<img width="951" height="473" alt="image" src="https://github.com/user-attachments/assets/dd7623d4-8283-434f-902b-4fc41498bb0a" />

<img width="948" height="449" alt="image" src="https://github.com/user-attachments/assets/a1f507b2-7e21-45d8-adae-061b3ecdab13" />

