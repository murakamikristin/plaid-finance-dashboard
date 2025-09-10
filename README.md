# Clarity: Personal Finance Dashboard
Clarity is a web application designed to provide clear insights into personal spending habits by connecting to bank accounts, automatically categorizing transactions with a custom machine learning model, and visualizing data in an interactive dashboard.

### 📍 Project Status
**Status:** In Progress (under active development)

### ✨ Project Goals & Features
The primary goal of this project is to build a full-stack data product that moves beyond simple analysis and demonstrates an end-to-end data science workflow, from data engineering and ETL to advanced machine learning and data visualization.

**Key Features:**
* __Secure Bank Connection:__ Uses the **Plaid API** to securely connect to and fetch transaction data from real financial institutions
* __Hybrid AI Categorization Engine:__ A sophisticated, two-tiered system to provide highly accurate and personalized transaction categories.
  * __Tier 1: Local ML Model:__ A fast and efficient Scikit-learn model trained on user data to handle common, recurring transactions.
  * __[Planned] Tier 2: LLM Fallback:__ For new or ambiguous merchants, the system escalates to a **GPT-4o endpoint**. This leverages the model's vast world knowledge to intelligently categorize previously unseen transactions.
* __Interactive Dashboard:__ A clean, minimal user interface built with **Streamlit** that includes:
  * __Dynamic Budgeting:__ Allows users to set and adjust monthly budgets for each spending category.
  * __Overview Page:__ Ranked, color-coded budget progress rings to quickly see spending status & a cumulative spend line chart to track spending against a budget over time.
  * __**[Planned]** Transactions Page:__ Includes a fully interactive table of all transactions, allowing the user to **sort, filter, and search** through the entire financial history
  * __[Planned] Accounts Page:__ A detailed breakdown of spending and balances by individual credit card or bank account, including information like payment due dates.
* __[Planned] Programmatic Labeling:__ To efficiently bootstrap the training process, a script uses **GPT-4o** to perform a "first pass" categorization on raw transaction data, turning a tedious manual labeling process into a quick human-in-the-loop review.
* __[Planned] AI-Powered Insights:__ A feature that will use an LLM to generate plain-English summaries of spending habits, identify unusual activity, and suggest potential areas for savings.
* __[Planned] Time-Series Forecasting:__ A planned feature to forecast future spending in specific categories.

### Application Preview
![Image](https://github.com/user-attachments/assets/64099d4b-f0ea-4fe1-9bd7-bf9dc533f12d)

![Image](https://github.com/user-attachments/assets/984a921b-c141-4190-9a99-0069159e5b44)

### 💻 Tech Stack
* __Backend & Data Science__
  * Python
  * Pandas
  * Scikit-learn
  * SQLite
* __API & Services__
  * Plaid API
  * OpenAI API (GPT-4o)
* __Frontend & Visualization__
  * Streamlit
  * Plotly
* __Development Environment__
  * GitHub Codespaces
  * Git & GitHub

### 🚀 How to Run
1. Clone the repository
2. Install dependencies: pip install -r requirements.txt
3. Set the necessary environment variables (PLAID_CLIENT_ID, PLAID_SANDBOX_KEY, OPENAI_API_KEY)
4. Run the Streamlit app: streamlit run app.py
