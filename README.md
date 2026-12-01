
# Telecom Customer Churn Analytics Dashboard

An interactive dashboard designed to analyze customer churn, identify customer behavior patterns, and explore factors associated with customer retention in the telecommunications industry.

## Project Overview

Customer churn is a major challenge for telecommunications companies. Understanding why customers leave helps businesses improve customer retention and make better decisions.

This project explores customer churn through data analysis, SQL queries, and an interactive dashboard built with Python and Streamlit.

## Business Objectives

- Measure the overall customer churn rate.
- Identify customer segments with higher churn rates.
- Analyze the relationship between customer tenure and churn.
- Explore the impact of monthly charges, contracts, and payment methods.
- Examine how subscribed services and family status relate to customer churn.
- Present key findings through interactive visualizations.

## Tools & Technologies

- **Python:** Data analysis and dashboard development.
- **Pandas:** Data manipulation and preparation.
- **SQL / PostgreSQL:** Data exploration and analytical queries.
- **Streamlit:** Interactive dashboard development.
- **Plotly:** Data visualization.

## Key Performance Indicators

The dashboard provides an overview of customer retention performance:

| KPI | Result |
|---|---:|
| Total Customers | 7,043 |
| Churned Customers | 1,869 |
| Overall Churn Rate | 26.54% |
| Average Monthly Charges | $64.76 |

## Dashboard Features

The dashboard includes:

- **Customer Overview:** Main KPIs and churn distribution.
- **Contract Analysis:** Churn comparison across contract types.
- **Tenure Analysis:** Churn patterns across customer tenure groups.
- **Monthly Charges Analysis:** Relationship between monthly charges and churn.
- **Customer Services Analysis:** Churn rates across subscribed services.
- **Payment Method Analysis:** Comparison of churn by payment method.
- **Customer Segmentation:** Analysis based on partner and dependent status.
- **Additional Customer Analysis:** Detailed churn statistics by selected attributes.

Interactive filters allow users to explore different customer segments.

## Key Findings

The analysis highlights several patterns:

- Customers with month-to-month contracts show higher churn.
- New customers have a higher churn rate than long-term customers.
- Customers with higher monthly charges tend to have higher churn rates.
- Electronic check users show a relatively high churn rate.

These findings can help businesses identify customer segments that may require targeted retention strategies.

## Project Structure

```text
telecom-customer-churn-dashboard/
│
├── app.py
├── requirements.txt
├── README.md
└── cleaned_telecom_customers.csv  (local dataset, not included)
```

## How to Run the Project

1. Clone or download this repository.
2. Install the required dependencies:

```bash
pip install -r requirements.txt
```

3. Place the cleaned dataset file named `cleaned_telecom_customers.csv` in the project folder.
4. Run the Streamlit application:

```bash
streamlit run app.py
```

5. Open the local URL provided by Streamlit in your browser.

## Project Purpose

This project demonstrates practical skills in data preparation, SQL analysis, data visualization, and interactive business intelligence reporting.

---

**Developed as a Data Analytics portfolio project.**
