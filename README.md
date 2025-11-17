# 📰 News Orchestrator - AI-Powered Event Timeline Generator

![Streamlit](https://img.shields.io/badge/Streamlit-App-orange)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)

**News Orchestrator** is a Streamlit web application that analyzes news articles on any topic using **Groq AI (Llama 3.3 70B)** and generates an interactive, chronological event timeline. It also provides key highlights, source credibility, detected entities, and discrepancies.

---

## 🔹 Features

- Search for news articles via **Google News RSS**
- Analyze events using **Groq Llama 3.3 70B**
- Extract **timeline events** with dates and milestones
- **Visualize timelines** interactively using Plotly
- Display **key highlights**, **sources & credibility**, and **entities**
- Export results in **JSON, CSV, or TXT**
- Modern **light-themed dashboard** with metrics and cards

---

## 💻 Demo

![App Screenshot](screenshot.png)  
*Replace `screenshot.png` with an actual screenshot of your app.*

---

## ⚙️ Installation

1. Clone the repository:

```bash
git clone https://github.com/yourusername/news-orchestrator.git
cd news-orchestrator


#Install Dependencies
pip install -r requirements.txt

#Run the app
streamlit run app.py


🚀 Usage

1.Get a FREE Groq API key from console.groq.com

2.Enter your API key in the sidebar

3.Enter a news topic or event (e.g., Chandrayaan-3 Mission)

4.Click Analyze

5Explore timeline, highlights, sources, entities, and charts

6.Download results in JSON, CSV, or TXT


# PROJECT STRUCTURE
news-orchestrator/
├── app.py                    # Main Streamlit app
├── news_analysis.ipynb       # Notebook for testing/analysis
├── requirements.txt          # Dependencies
├── README.md                 # Project documentation
├── assets/                   # Screenshots and images
│   ├── screenshot1.png
│   ├── screenshot2.png
│   ├── screenshot3.png
│   ├── screenshot4.png
│   ├── screenshot5.png
│   ├── screenshot6.png


🛠️ Dependencies

Python 3.10+

Streamlit

Groq (Python SDK)

Pandas

Plotly

Requests
