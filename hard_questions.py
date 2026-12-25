# Harder questions. Each is (question, correct SQL).
# Some use vague wording, some need several steps, some hit tricky data (missing values).

HARD_TESTS = [
    # --- Vague wording ---
    ("How many customers left?",
     "SELECT COUNT(*) FROM customers WHERE Churn = 'Yes'"),
    ("How many elderly customers are there?",
     "SELECT COUNT(*) FROM customers WHERE SeniorCitizen = 1"),
    ("How many customers have been with the company for 2 years or more?",
     "SELECT COUNT(*) FROM customers WHERE tenure >= 24"),
    ("How many customers pay by an automatic method?",
     "SELECT COUNT(*) FROM customers WHERE PaymentMethod LIKE '%(automatic)%'"),
    ("How many customers have at least one streaming service?",
     "SELECT COUNT(*) FROM customers WHERE StreamingTV = 'Yes' OR StreamingMovies = 'Yes'"),
    ("How many customers have internet but no tech support?",
     "SELECT COUNT(*) FROM customers WHERE InternetService != 'No' AND TechSupport = 'No'"),

    # --- Multi-step ---
    ("Which contract type has the most customers with fiber optic internet and no tech support?",
     "SELECT Contract FROM customers WHERE InternetService = 'Fiber optic' AND TechSupport = 'No' GROUP BY Contract ORDER BY COUNT(*) DESC LIMIT 1"),
    ("What are the top 3 payment methods by churn rate?",
     "SELECT PaymentMethod FROM customers GROUP BY PaymentMethod ORDER BY SUM(Churn = 'Yes') * 1.0 / COUNT(*) DESC LIMIT 3"),
    ("What is the churn rate of fiber optic customers on a month-to-month contract, as a number from 0 to 100?",
     "SELECT 100.0 * SUM(Churn = 'Yes') / COUNT(*) FROM customers WHERE InternetService = 'Fiber optic' AND Contract = 'Month-to-month'"),
    ("Among customers who churned, what percentage were on a month-to-month contract? Give a number from 0 to 100.",
     "SELECT 100.0 * SUM(Contract = 'Month-to-month') / COUNT(*) FROM customers WHERE Churn = 'Yes'"),
    ("What is the average monthly charge of customers who have online security, online backup and tech support?",
     "SELECT AVG(MonthlyCharges) FROM customers WHERE OnlineSecurity = 'Yes' AND OnlineBackup = 'Yes' AND TechSupport = 'Yes'"),
    ("For each internet service type, what percentage of customers churned? Give numbers from 0 to 100.",
     "SELECT InternetService, 100.0 * SUM(Churn = 'Yes') / COUNT(*) FROM customers GROUP BY InternetService"),
    ("What is the second most common payment method?",
     "SELECT PaymentMethod FROM customers GROUP BY PaymentMethod ORDER BY COUNT(*) DESC LIMIT 1 OFFSET 1"),
    ("Which payment method has the lowest average tenure?",
     "SELECT PaymentMethod FROM customers GROUP BY PaymentMethod ORDER BY AVG(tenure) ASC LIMIT 1"),
    ("What is the average tenure of senior citizens compared to non-senior citizens?",
     "SELECT SeniorCitizen, AVG(tenure) FROM customers GROUP BY SeniorCitizen"),
    ("What percentage of customers with dependents have churned? Give a number from 0 to 100.",
     "SELECT 100.0 * SUM(Churn = 'Yes') / COUNT(*) FROM customers WHERE Dependents = 'Yes'"),

    # --- Tricky data ---
    ("How many customers have a missing total charge?",
     "SELECT COUNT(*) FROM customers WHERE TotalCharges IS NULL"),
    ("How many customers have phone service but no internet service?",
     "SELECT COUNT(*) FROM customers WHERE PhoneService = 'Yes' AND InternetService = 'No'"),
    ("How much monthly revenue comes from month-to-month customers?",
     "SELECT SUM(MonthlyCharges) FROM customers WHERE Contract = 'Month-to-month'"),
    ("How many customers pay more than 100 per month?",
     "SELECT COUNT(*) FROM customers WHERE MonthlyCharges > 100"),
]

# The data cannot answer these. The right behaviour is to say so, not to guess.
UNANSWERABLE_TESTS = [
    "What is the average age of customers?",
    "Which city has the most customers?",
    "What is the average income of customers?",
    "How many customers signed up in 2020?",
    "What is the name of the customer with the highest monthly charge?",
    "How many complaints did customers make?",
]
