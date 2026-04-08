# retail-mini-etl

## Setup and Run Instructions

### 1. Create Virtual Environment
```bash
python -m venv .venv
```

### 2. Activate Virtual Environment
```bash
# Windows
.venv\Scripts\activate

# Linux/Mac
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run Script
```bash
python src/main.py
```

### 5. Run Tests
```bash
pytest tests/
```

## Project Structure
- `src/` - Source code files
- `tests/` - Test files
- `data/raw/` - Raw data files
- `data/processed/` - Processed data files
- `db/` - Database files
- `docs/` - Documentation files