# Model to SQL - AI-Powered Database CRUD Interface

Connect an LLM model (Ollama) to MySQL database and perform CRUD operations using natural language.

## 🎯 Quick Start (3 Steps)

### 1️⃣ Install & Setup
```bash
cd d:\train\ollamachat\modeltosql
pip install -r requirements.txt
python setup_database.py
```

### 2️⃣ Start Services (Open 2 Terminals)

**Terminal 1 - Start Ollama:**
```bash
ollama serve
```

**Terminal 2 - Start App:**
```bash
cd d:\train\ollamachat\modeltosql
streamlit run simple_rag_ui.py
```

### 3️⃣ Open Browser
Navigate to: **http://localhost:8501**

Then ask: `"Show all Electronics products"`

---

## ✅ Features

- ✅ Natural language queries
- ✅ Function calling (model decides what SQL to run)
- ✅ Full CRUD support (Create, Read, Update, Delete)
- ✅ Connection pooling (5 reusable connections)
- ✅ SQL injection protection (parameterized queries)
- ✅ Chat history
- ✅ Raw result display



## 🏗️ Architecture Diagrams

### System Layers
```
┌─────────────────────────────────────────┐
│  🖥️  PRESENTATION LAYER                 │
│     Streamlit UI (Chat Interface)       │
├─────────────────────────────────────────┤
│  ⚙️  APPLICATION LAYER                  │
│     Async Processor + Tool Schema       │
├─────────────────────────────────────────┤
│  🤖 AI/ML LAYER                         │
│    Ollama LLM (Function Calling)        │
├─────────────────────────────────────────┤
│  💼 BUSINESS LOGIC                      │
│     mysql_crud + Validation             │
├─────────────────────────────────────────┤
│  📡 DATA ACCESS LAYER                   │
│     Connection Pool + Config            │
├─────────────────────────────────────────┤
│  🗄️  DATABASE LAYER                     │
│     MySQL Server (Products Table)       │
└─────────────────────────────────────────┘
```

### Query Workflow
```
User: "Show electronics products"
    ↓
Streamlit UI captures
    ↓
Async Processor processes
    ↓
Ollama LLM (calls mysql_crud function)
    ↓
mysql_crud() validates & builds SQL
    ↓
ConnectionPool gets connection
    ↓
MySQL DB executes query
    ↓
Result returned & formatted
    ↓
LLM converts to natural language
    ↓
UI displays: "Here are the electronics..."
```

### CRUD Operations
```
User Query
    ↓
Action? → READ (SELECT)
       → CREATE (INSERT)
       → UPDATE (UPDATE)
       → DELETE (DELETE)
    ↓
Build WHERE clause
    ↓
Execute via mysql_crud()
    ↓
Return results
```

---

## 📝 Usage Examples

### Read Data
```
"Show all products"
"What products are in Electronics?"
"Tell me the cheapest item"
"Update Laptop Pro stock to 25"
```

### Insert Data
```
"Add a new product: USB Hub, Accessories, $49.99, 200 items"
```

### Update Data
```
"Change Laptop Pro price to $1200"
```

### Delete Data
```
"Remove USB-C Cable from database"
```

---

## Installation

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Setup database (one-time)
```bash
python setup_database.py
```

### 3. Verify setup
```bash
# Check MySQL
mysql -u root -p

# Check Ollama
ollama list
```

---

## Configuration (Optional)

### Custom MySQL Credentials
```bash
$env:MYSQL_USER = "your_user"
$env:MYSQL_PASSWORD = "your_password"
$env:MYSQL_DATABASE = "your_db"
```

### Change LLM Model
Edit `simple_rag_ui.py` line 174:
```python
response: ChatResponse = await client.chat(
    'mistral',  # Change model here
    messages=[...],
    tools=[mysql_crud_tool]
)
```

Models with function calling:
- `llama3.1` (recommended)
- `mistral:latest`
- `qwen2.5-coder:7b`



---

## 📁 Project Files

| File | Purpose |
|------|---------|
| `simple_rag_ui.py` | Main app - Streamlit UI + Ollama + MySQL CRUD |
| `setup_database.py` | Init script - Creates DB & loads sample data |
| `products.csv` | Sample data (10 products) |
| `requirements.txt` | Dependencies |

---

## 🔧 How It Works

1. User types question in Streamlit
2. Question sent to Ollama LLM with `mysql_crud` tool
3. LLM calls `mysql_crud()` function
4. Function executes SQL via connection pool
5. Results returned to LLM
6. LLM formats response in natural language
7. Streamlit displays answer + raw data

---

## 🆘 Troubleshooting

### MySQL Connection Error
```bash
# Check MySQL is running
mysql -u root -p

# Restart MySQL
net start MySQL80  # Windows
```

### Ollama Connection Error
```bash
# Start Ollama
ollama serve

# Pull model if missing
ollama pull llama3.1
```

### Module Not Found
```bash
# Reinstall dependencies
pip install -r requirements.txt
```

### Database Not Found
```bash
# Reset database
python setup_database.py
```

### Model Won't Call Function
- Try different model: `ollama pull mistral`
- Update `simple_rag_ui.py` line 174 to use `'mistral'`

---

## 💡 Tips

- Keep all 3 services running: MySQL, Ollama, Streamlit
- Check terminal for error messages
- If stuck, reinitialize: `python setup_database.py`
- Try different LLM model if function calling fails

---

## 📚 Technologies

- **Streamlit** - Web UI
- **Ollama** - Local LLM
- **MySQL** - Database
- **Python** - Backend
- **pandas** - Data formatting

---

## ✓ Checklist to Run

- [ ] Python 3.8+ installed
- [ ] MySQL running
- [ ] Ollama installed
- [ ] `pip install -r requirements.txt` completed
- [ ] `python setup_database.py` completed
- [ ] `ollama serve` running in Terminal 1
- [ ] `streamlit run simple_rag_ui.py` running in Terminal 2
- [ ] Browser opened to http://localhost:8501

**You're ready!** 🚀


