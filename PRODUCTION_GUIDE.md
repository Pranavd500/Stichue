# Stichue Online Judge - Production Deployment

## 🚀 Live System

**URL**: https://stichue-1.onrender.com/

## ✅ Features Implemented

### Core Functionality
- ✅ **Problem Management**: Create problems with multiple test cases
- ✅ **Code Submission**: Submit code in 5 languages (Python, JavaScript, C++, C, Java)
- ✅ **Real-time Verdict**: Instant feedback on code correctness
- ✅ **Test Case Execution**: Run against sample and hidden test cases
- ✅ **Performance Metrics**: Track execution time and memory usage

### Languages Supported
1. **Python 3.11** - 2000ms timeout, 128MB memory
2. **JavaScript (Node.js 20)** - 2000ms timeout, 128MB memory
3. **C++ (GCC 13)** - 1000ms timeout, 256MB memory
4. **C (GCC 13)** - 1000ms timeout, 256MB memory
5. **Java 17** - 3000ms timeout, 512MB memory

### UI
- Dark theme with GitHub-style colors (blue #58a6ff, green #238636)
- Filter problems by difficulty (Easy, Medium, Hard)
- Real-time problem details and test case display
- Syntax-highlighted code editor
- Instant result feedback with test case breakdown

## 📊 Sample Problems Included

1. **Hello World** (Easy) - Basic output
2. **Add Two Numbers** (Easy) - Function implementation
3. **Simple Sum** (Easy) - Input parsing
4. **Even or Odd** (Easy) - Conditional logic
5. **Factorial** (Easy) - Recursion/loops
6. **Reverse String** (Easy) - String manipulation
7. **Count Vowels** (Medium) - String processing
8. **Prime Number Check** (Medium) - Algorithm logic

## 🏗️ Architecture

### Infrastructure
- **API Server**: Render.com (auto-deploys from GitHub)
- **Database**: PostgreSQL on Render
- **Job Queue**: UpStash Redis (with database polling fallback)
- **Execution**: Synchronous on API server for instant results
- **Code Execution**: Direct subprocess with language-specific handlers

### Data Flow
```
UI (Browser)
    ↓
FastAPI Server (Render)
    ↓
Synchronous Code Execution
    ↓
Database (PostgreSQL)
    ↓
Result returned to UI
```

## 🔧 How to Use

### As a Student
1. Go to https://stichue-1.onrender.com/
2. Click "Load Problems" to see available problems
3. Select a problem from the sidebar
4. Choose language from dropdown
5. Write your solution in the code editor
6. Click "Submit"
7. View results instantly:
   - Verdict: ACCEPTED / FAILED / RUNTIME_ERROR / TIMEOUT
   - Execution time
   - Test case results with expected vs actual output

### As an Admin (Create Problems)

#### Via API (curl):
```bash
curl -X POST https://stichue-1.onrender.com/problems \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Problem Name",
    "slug": "problem-slug",
    "description": "Problem description",
    "difficulty": "easy",
    "test_cases": [
      {
        "input": "sample input",
        "expected_output": "expected output",
        "is_sample": true
      }
    ]
  }'
```

#### Difficulty Levels:
- `easy` - Basic problems
- `medium` - Intermediate problems
- `hard` - Advanced problems

## 📈 Performance

- **Submission Processing**: 200-400ms (depending on code complexity)
- **API Response Time**: <100ms
- **UI Load Time**: <1s

### Sample Results
- Python: 95-100ms per test case
- JavaScript: 100-120ms per test case
- C++: 50-80ms per test case
- Java: 150-200ms per test case (includes startup time)

## 🔐 Security Features

- Code execution in isolated subprocess
- Timeout protection (prevents infinite loops)
- Memory limits enforced per language
- Input size limits (max 65KB code)
- Output size limits (max 1MB per test)

## 🚨 Error Handling

Possible verdicts:
- **ACCEPTED**: All test cases passed
- **WRONG_ANSWER**: Output doesn't match expected
- **RUNTIME_ERROR**: Code crashed or exited with non-zero code
- **TIME_LIMIT_EXCEEDED**: Code took too long
- **INTERNAL_ERROR**: System error during execution

## 📱 API Endpoints

### Problems
- `GET /problems` - List all problems
- `GET /problems/{id}` - Get problem details
- `POST /problems` - Create new problem
- `POST /problems/{id}/test-cases` - Add test cases

### Submissions
- `POST /submissions` - Create submission
- `GET /submissions/{id}` - Get submission result
- `GET /submissions` - List all submissions

### System
- `GET /health` - System health check
- `GET /languages` - Available languages

## 🛠️ Deployment Details

### Technology Stack
- **Backend**: Python 3.11 with FastAPI
- **Database**: PostgreSQL (Render managed)
- **Cache/Queue**: Redis (UpStash)
- **Frontend**: HTML5 + JavaScript (served from API)
- **Hosting**: Render.com (free tier)

### Environment Variables
```
DATABASE_URL=postgresql://user:pass@host/db
REDIS_URL=redis://default:pass@host:port
DEBUG=false
```

### Auto-deployment
Changes pushed to GitHub main branch automatically deploy within 2-5 minutes.

## 📝 Code Examples

### Python Solution
```python
# Problem: Add Two Numbers
a, b = map(int, input().split())
print(a + b)
```

### C++ Solution
```cpp
#include <iostream>
using namespace std;

int main() {
    int a, b;
    cin >> a >> b;
    cout << a + b << endl;
    return 0;
}
```

### Java Solution
```java
import java.util.Scanner;

public class Solution {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int a = sc.nextInt();
        int b = sc.nextInt();
        System.out.println(a + b);
    }
}
```

## 📞 Support

For issues or questions:
1. Check the problem description carefully
2. Verify your code syntax for the language
3. Test with the provided sample test cases
4. Check output format (spaces, newlines, case-sensitivity)

## 🔄 Future Enhancements

Potential improvements:
- [ ] Leaderboard and scoring
- [ ] Problem difficulty ratings
- [ ] User authentication
- [ ] Submission history and analytics
- [ ] Discussion forum
- [ ] Custom test case submission
- [ ] Code plagiarism detection
- [ ] Advanced statistics and progress tracking

---

**Last Updated**: 2026-12-27
**Status**: ✅ Production Ready
