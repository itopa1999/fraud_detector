# Fraud Detector

A FastAPI-based fraud detection system that uses machine learning to identify fraudulent transactions.

## Project Structure

```
fraud_detector/
├── app/
│   ├── __init__.py
│   ├── main.py           # FastAPI application entry point
│   ├── database.py       # Database configuration and session management
│   ├── models.py         # SQLAlchemy ORM models
│   ├── schemas.py        # Pydantic schemas for validation
│   └── fraud_engine.py   # Fraud detection engine
├── requirements.txt      # Project dependencies
├── .gitignore
├── .env
└── README.md
```

## Setup

### Prerequisites
- Python 3.8+
- pip

### Installation

1. Clone the repository
```bash
cd fraud_detector
```

2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies
```bash
pip install -r requirements.txt
```

### Running the Application

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

### API Documentation

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Features

- **Transaction Management**: Store and manage transaction records
- **Fraud Detection**: Machine learning-based fraud prediction
- **RESTful API**: Easy-to-use endpoints for integration
- **Database**: SQLite for persistence
- **Validation**: Pydantic schemas for data validation

## Environment Variables

Create a `.env` file in the root directory:

```env
DATABASE_URL=sqlite:///./fraud.db
DEBUG=True
```

## License

MIT
