# 🌿 GreenVision AI

![Python](https://img.shields.io/badge/Python-3.10-3776AB?style=flat&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-2.0+-000000?style=flat&logo=flask&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Enabled-2496ED?style=flat&logo=docker&logoColor=white)
![Selenium](https://img.shields.io/badge/Selenium-RPA-43B02A?style=flat&logo=selenium&logoColor=white)
![GitLab CI](https://img.shields.io/badge/GitLab%20CI-Pipeline-FC6D26?style=flat&logo=gitlab&logoColor=white)

**GreenVision AI** is an advanced computer vision web application designed to identify and classify various types of vegetables with high precision. Built with a robust **Flask** backend and integrated with a **Dockerized TensorFlow Serving** model, it provides real-time inference and maintains a history of user predictions.

This project demonstrates a full-stack DevOps approach, featuring **Automated RPA Testing with Selenium**, **CI/CD pipelines**, and containerized deployment.

---

## 🚀 Key Features

- **🤖 Dual AI Engines**: Choose between **Engine S** (Standard, vegetable_23) and **Engine X** (Experimental, vegetable_101) for optimized performance vs. accuracy.
- **📸 Image Analysis**: Upload vegetable images for instant classification into 10+ categories (e.g., Bitter Gourd, Capsicum, Pumpkin).
- **👤 User Management**: Secure Sign-up and Login functionality to personalize the experience.
- **📜 Prediction History**: Automatically saves prediction results and images for logged-in users.
- **🗑️ Data Control**: Users can easily view and clear their prediction history.
- **🐳 Microservices Architecture**: Decoupled frontend/backend from the model inference server (hosted on Render).

---

## 🛠️ Tech Stack

- **Backend**: Python, Flask, SQLAlchemy
- **Data Processing**: NumPy, Pillow
- **Machine Learning**: TensorFlow Serving (External Microservice)
- **Containerization**: Docker
- **Testing**: Pytest, Selenium WebDriver (Headless Chrome)
- **CI/CD**: GitLab CI/CD

---

## 🏁 Getting Started

### Prerequisites

- Python 3.10+
- Chrome Browser (for local RPA testing)
- Docker (optional, for containerized run)

### 📥 1. Clone the Repository

```bash
git clone https://gitlab.com/your-username/greenvision-ai.git
cd greenvision-ai
```

### 💻 2. Local Setup (Manual)

1. **Create venv**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the Application**:
   ```bash
   python run.py
   ```
   Access the app at `http://localhost:5000`.

### 🐳 3. Docker Setup

Build and run the application in an isolated container.

```bash
# Build the image
docker build -t greenvision-app .

# Run the container
docker run -p 5000:5000 greenvision-app
```

---

## 🧪 Testing & RPA

This project employs a comprehensive testing strategy, including unit tests, integration tests, and **Robotic Process Automation (RPA)** for GUI testing.

### Run Unit Tests

Execute standard checks for API, Auth, and Routes.

```bash
pytest tests/test_api.py tests/test_auth.py tests/test_routes.py
```

### Run Selenium RPA Tests 🤖

We use **Selenium** to simulate real user interactions (Login, Upload, Predict, Clear History). The tests run in **headless mode** for CI efficiency.

```bash
pytest tests/test_selenium.py
```

> **Note**: Ensure you have `chromedriver` installed and in your PATH, or use the provided Docker environment.

---

## 🔄 CI/CD Pipeline

The project uses `.gitlab-ci.yml` to automate quality assurance:

1. **Test Stage**: Runs unit tests and calculates code coverage.
2. **GUI Test Stage**: Spins up a headless environment with Chromium to run Selenium RPA flows.

---

## 📂 Project Structure

```tree
.
├── app/
│   ├── models/       # Database models (User, Prediction)
│   ├── routes/       # Blueprints (API, Auth, Main)
│   ├── templates/    # HTML Frontend
│   └── utils/        # Helpers
├── tests/            # Pytest & Selenium scripts
├── Dockerfile        # Container definition
├── requirements.txt  # Dependencies
└── run.py            # Entry point
```

---

## 👨‍💻 Student Information

| Field | Detail |
| :--- | :--- |
| **Name** | Andrew Pang |
| **Student ID** | P2423708 |
| **Class** | DAAA/2B/04 |
| **Module** | ST1516 DevOps & AI Automation |

---

*Developed for CA2 Assignment.*
