<div align="center">
  <h1>🌾 Farm-Weather AI Pipeline</h1>
  <p><b>Author:</b> MUHAMMED FARDAN NAHEEM</p>

  ![Python](https://img.shields.io/badge/Python-14354C?style=for-the-badge&logo=python&logoColor=white)
  ![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
  ![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
  ![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)
  ![Scikit-Learn](https://img.shields.io/badge/scikit_learn-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)
</div>

<br>

> A full-stack, real-time predictive agricultural intelligence dashboard designed to optimize crop suitability, forecast localized micro-weather, and track live APMC market commodities.

<div align="center">
  <img src="https://via.placeholder.com/900x450/0f172a/22d3ee?text=Take+a+screenshot+of+your+dashboard+and+drop+the+image+file+here" alt="Dashboard UI" width="100%">
</div>

<br>

### 🚀 System Architecture and Features

The system utilizes an asymmetric FastAPI backend to process live Open-Meteo telemetry through a trained Machine Learning matrix. This matrix accurately predicts rainfall probabilities while the backend simultaneously scrapes live morning trading prices from government portals. 

A geographic telemetry fence automatically detects browser coordinates and cross-references them against regional boundaries to ensure data relevance and prevent out-of-bounds errors. The core machine learning engine utilizes a RandomForestRegressor model trained on historical datasets to forecast localized hourly precipitation and temperature spikes. 

To overcome the latency of official government APIs, a real-time market scraping proxy is integrated. This proxy bypasses outdated database records by using BeautifulSoup4 to scrape live morning commodity prices for crops like Paddy, Pepper, and Ginger directly from the Agmarknet live bulletin. All of this data is fed into an interactive agronomic matrix on the frontend, which maps dynamic climate parameters against crop lifecycle needs and displays planting schedules in an interactive layout.

### 🛠️ Technology Stack

The backend infrastructure is powered by Python, FastAPI, and Uvicorn. All machine learning operations and data manipulations are handled using Scikit-Learn, Pandas, and Joblib. Real-time data scraping is executed via BeautifulSoup4 and HTTPX. The frontend user interface is constructed using Vanilla JavaScript, HTML5, Tailwind CSS, and Leaflet.js for geographic mapping.

### ⚙️ Installation and Deployment Steps

Clone the repository to your local development environment and navigate into the root project directory. Activate your Python virtual environment to isolate the project dependencies. 

Install the required backend dependencies by running `pip install fastapi uvicorn pandas scikit-learn beautifulsoup4 httpx` in your terminal. 

Boot the FastAPI server by executing the deployment command `python -m uvicorn backend.main:app --reload`. Finally, open the `frontend/index.html` file directly in your web browser to initialize the application and trigger the location telemetry sync.