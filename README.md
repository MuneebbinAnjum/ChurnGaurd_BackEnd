<h2>Bank Customer Churn Prediction System</h2>

<p>
  A command-line Python application that helps a bank identify customers who are likely to churn (leave the bank), 
  understand <em>why</em> they're at risk, and get actionable retention suggestions — all powered by a custom 
  rule-based scoring engine (no external ML model required).
</p>

<h3>Features</h3>
<ul>
  <li><strong>Smart Data Loading</strong> — automatically loads previously saved data, or cleans a raw dataset on first run</li>
  <li><strong>Automatic Data Cleaning</strong> — drops irrelevant columns, handles missing values, encodes categorical fields</li>
  <li><strong>Rule-Based Risk Engine</strong> — scores each customer using weighted business rules (activity, geography, credit score, age, balance, etc.)</li>
  <li><strong>Risk Classification</strong> — customers are labeled <code>Low</code>, <code>Medium</code>, or <code>High</code> risk</li>
  <li><strong>Reasoning + Suggestions</strong> — each prediction comes with a human-readable reason and a retention suggestion</li>
  <li><strong>Add / Delete Customers</strong> — interactively manage records with input validation</li>
  <li><strong>Search & Filter</strong> — search by Customer ID, or filter by risk level / geography</li>
  <li><strong>Persistent Storage</strong> — saves processed data to CSV so it's ready next time you run the app</li>
</ul>

<h3>How It Works</h3>
<ol>
  <li>On startup, the app loads <code>data/churn_data.csv</code> if it exists; otherwise it cleans <code>raw_churn.csv</code></li>
  <li>Each customer is passed through <code>calculate_risk_score()</code>, which adds/subtracts points based on factors like:
    <ul>
      <li>Inactive membership <code>(+2.5)</code></li>
      <li>Located in Germany <code>(+1.8)</code></li>
      <li>Low credit score (&lt;650) <code>(+2.0)</code></li>
      <li>Young adult, age 18–35 <code>(+1.2)</code></li>
      <li>Senior, age 60+ <code>(−1.0)</code></li>
      <li>High balance with only 1 product <code>(+1.5)</code></li>
      <li>No credit card <code>(+0.8)</code></li>
    </ul>
  </li>
  <li>The final score maps to a risk level: <code>Low &lt; 3.0</code>, <code>Medium &lt; 6.0</code>, <code>High ≥ 6.0</code></li>
  <li>Results (score, reason, suggestion) are stored back into the dataset and displayed through a simple menu-driven interface</li>
</ol>

<h3>Menu Options</h3>
<table>
  <tr><th>Option</th><th>Action</th></tr>
  <tr><td>1</td><td>📋 View All Customers</td></tr>
  <tr><td>2</td><td>🔍 Search Customer by ID</td></tr>
  <tr><td>3</td><td>🚨 View High-Risk Customers</td></tr>
  <tr><td>4</td><td>⚡ View Medium-Risk Customers</td></tr>
  <tr><td>5</td><td>✅ View Low-Risk Customers</td></tr>
  <tr><td>6</td><td>🌍 View Customers by Geography</td></tr>
  <tr><td>7</td><td>➕ Add a New Customer</td></tr>
  <tr><td>8</td><td>🗑️ Delete a Customer</td></tr>
  <tr><td>9</td><td>💾 Save & Exit</td></tr>
</table>

<h3>Tech Stack</h3>
<ul>
  <li><strong>Python 3</strong></li>
  <li><strong>Pandas</strong> — data loading, cleaning, and manipulation</li>
  <li><strong>OS module</strong> — file system checks and directory creation</li>
</ul>

<h3>Getting Started</h3>
<pre><code>pip install pandas
python main.py
</code></pre>
<p>
  Place a <code>raw_churn.csv</code> file (with columns like <code>CreditScore</code>, <code>Geography</code>, <code>Gender</code>, 
  <code>Age</code>, <code>Balance</code>, etc.) in the project folder before first run, or add customers manually through the menu.
</p>

## Author
**Muneeb Bin Anjum**
- Github: [MuneebbinAnjum](https:/github.com/MuneebbinAnjum)
