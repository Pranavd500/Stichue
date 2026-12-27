# Stichue - Online Judge System

A modern, full-featured online judge for competitive programming and coding assessment.

[![Live Demo](https://img.shields.io/badge/Live%20Demo-stichue--1.onrender.com-blue)](https://stichue-1.onrender.com/)
[![Python](https://img.shields.io/badge/Python-3.11-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Latest-brightgreen)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-green)]()

## 🌟 Features

- **Multi-Language Support**: Python, JavaScript, C++, C, Java
- **Real-time Verdict**: Instant feedback on code correctness
- **Multiple Test Cases**: Support for sample and hidden test cases
- **Performance Tracking**: Execution time and memory usage monitoring
- **Professional UI**: Dark-themed, responsive interface
- **REST API**: Complete API for problem management and submissions
- **Secure Execution**: Isolated subprocess execution with timeout protection

## 🚀 Quick Start

### Live Demo
Visit: https://stichue-1.onrender.com/

### Local Setup

```bash
# Clone repository
git clone https://github.com/Pranavd500/Stichue.git
cd Stichue

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export DATABASE_URL="sqlite:///./stichue.db"
export REDIS_URL="redis://localhost:6379"

# Start services
./start.sh

# Access UI
open http://localhost:8000
```

## 📋 Supported Languages

| Language | Version | Timeout | Memory |
|----------|---------|---------|--------|
| Python | 3.11 | 2000ms | 128MB |
| JavaScript | Node 20 | 2000ms | 128MB |
| C++ | GCC 13 | 1000ms | 256MB |
| C | GCC 13 | 1000ms | 256MB |
| Java | 17 | 3000ms | 512MB |

## 📁 Project Structure

```
stichue/
├── app/
│   ├── api/              # FastAPI endpoints
│   ├── runner/           # Code execution engines
│   ├── services/         # Business logic
│   ├── models/           # Database models
│   ├── schemas/          # Pydantic schemas
│   ├── db/              # Database configuration
│   ├── core/            # Configuration & logging
│   └── queue/           # Job queue management
├── requirements.txt      # Python dependencies
├── Dockerfile           # Docker configuration
├── docker-compose.yml   # Local development setup
├── index.html          # Frontend UI
└── README.md
```

## 🔧 API Usage

### Create Problem
```bash
curl -X POST https://stichue-1.onrender.com/problems \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Add Two Numbers",
    "slug": "add-two-numbers",
    "description": "Write a function to add two numbers",
    "difficulty": "easy",
    "test_cases": [
      {
        "input": "2 3",
        "expected_output": "5",
        "is_sample": true
      }
    ]
  }'
```

### Submit Code
```bash
curl -X POST https://stichue-1.onrender.com/submissions \
  -H "Content-Type: application/json" \
  -d '{
    "problem_id": 1,
    "language": "python",
    "code": "a, b = map(int, input().split())\nprint(a + b)"
  }'
```

### Get Submission Result
```bash
curl https://stichue-1.onrender.com/submissions/1
```

## 📊 Architecture

```
┌─────────────────┐
│   Web Browser   │
│   (UI/HTML)     │
└────────┬────────┘
         │
    HTTP │
         ▼
┌─────────────────────────────────┐
│   FastAPI Server (Render)       │
│  - Problem Management           │
│  - Submission Handling          │
│  - Code Execution               │
│  - Static File Serving          │
└────────┬────────────────────────┘
         │
    ┌────┴─────┬──────────┐
    ▼           ▼          ▼
┌────────┐ ┌─────────┐ ┌──────┐
│ DB     │ │ Redis   │ │ File │
│PostgreS│ │ UpStash │ │System│
└────────┘ └─────────┘ └──────┘
```

## 🔐 Security

- **Isolated Execution**: Code runs in separate subprocess
- **Timeout Protection**: Prevents infinite loops
- **Memory Limits**: Enforced per language
- **Input Validation**: Code size limits (65KB max)
- **Output Limits**: 1MB max per test case
- **No File Access**: Code cannot access file system

## 📈 Performance

- **Submission Processing**: 200-400ms
- **API Response**: <100ms
- **Database Query**: <50ms
- **UI Load Time**: <1s

## 🛠️ Tech Stack

- **Backend**: FastAPI, Python 3.11
- **Database**: PostgreSQL
- **Cache**: Redis (UpStash)
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Hosting**: Render.com
- **VCS**: GitHub with auto-deployment

## 📝 Example Problems

The system includes 8 sample problems:

1. **Hello World** - Basic output
2. **Add Two Numbers** - Function implementation
3. **Simple Sum** - Input parsing
4. **Even or Odd** - Conditional logic
5. **Factorial** - Recursion
6. **Reverse String** - String manipulation
7. **Count Vowels** - String processing
8. **Prime Number Check** - Algorithm logic

## 🎯 Verdicts

- ✅ **ACCEPTED** - All test cases passed
- ❌ **WRONG_ANSWER** - Output mismatch
- 💥 **RUNTIME_ERROR** - Code crashed
- ⏱️ **TIME_LIMIT_EXCEEDED** - Too slow
- ⚠️ **INTERNAL_ERROR** - System error

## 📚 Documentation

- [Production Guide](./PRODUCTION_GUIDE.md) - Detailed deployment guide
- [Architecture](./ARCHITECTURE.md) - System design and components
- [API Reference](#-api-usage) - API endpoint documentation

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Commit changes
4. Push to branch
5. Submit pull request

## 📄 License

MIT License - see LICENSE file for details

## 👤 Author

Created by Pranav

## 🙏 Acknowledgments

- FastAPI team for excellent framework
- PostgreSQL and Redis communities
- Render.com for free hosting

---

**Status**: ✅ Production Ready

**Live URL**: https://stichue-1.onrender.com/
