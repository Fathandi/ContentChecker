# ============================================================================
# 1. WEB MAIN ENTRY POINT (tests/integration/web_main.py)
# ============================================================================
"""
Web application entry point using FastAPI

Run with: 
  uvicorn tests.integration.web_main:app --reload
  
Or from project root:
  python -m uvicorn tests.integration.web_main:app --reload
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import asyncio
import logging
import sys
from pathlib import Path
from typing import Dict, List
from datetime import datetime

# Add project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.infrastructure.logging.logger import setup_logging
from src.infrastructure.config.settings import get_settings

# Initialize
settings = get_settings()
setup_logging()
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Grammar & Style Checker Web API"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
    
    async def send_message(self, message: dict, websocket: WebSocket):
        await websocket.send_json(message)

manager = ConnectionManager()


# ============================================================================
# 2. REST API ENDPOINTS
# ============================================================================

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "timestamp": datetime.now().isoformat()
    }


@app.post("/api/check")
async def check_text(request: dict):
    """
    Synchronous text checking endpoint
    
    Body:
    {
        "text": "Text to check",
        "language": "id",  # optional
        "check_types": ["grammar", "style"]  # optional
    }
    """
    try:
        text = request.get("text", "")
        if not text:
            raise HTTPException(status_code=400, detail="Text is required")
        
        # Create checker service
        checker_service = CheckerService()
        
        # Perform check
        result = await checker_service.check_text(
            text=text,
            language=request.get("language", "id"),
            check_types=request.get("check_types", ["grammar", "style"])
        )
        
        return {
            "success": True,
            "data": result,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Check error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/batch-check")
async def batch_check(request: dict):
    """
    Batch checking for multiple texts
    
    Body:
    {
        "texts": ["text1", "text2", ...],
        "language": "id"
    }
    """
    try:
        texts = request.get("texts", [])
        if not texts:
            raise HTTPException(status_code=400, detail="Texts array is required")
        
        checker_service = CheckerService()
        results = []
        
        for text in texts:
            result = await checker_service.check_text(text)
            results.append(result)
        
        return {
            "success": True,
            "data": results,
            "count": len(results),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Batch check error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# 3. WEBSOCKET FOR REAL-TIME CHECKING
# ============================================================================

@app.websocket("/ws/check")
async def websocket_check(websocket: WebSocket):
    """
    WebSocket endpoint for real-time checking
    
    Send:
    {
        "type": "check",
        "text": "Text to check",
        "language": "id"
    }
    
    Receive:
    {
        "type": "result",
        "data": {...},
        "timestamp": "..."
    }
    """
    await manager.connect(websocket)
    checker_service = CheckerService()
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_json()
            
            if data.get("type") == "check":
                text = data.get("text", "")
                
                # Send processing status
                await manager.send_message({
                    "type": "status",
                    "message": "Checking...",
                    "timestamp": datetime.now().isoformat()
                }, websocket)
                
                # Perform check
                result = await checker_service.check_text(
                    text=text,
                    language=data.get("language", "id")
                )
                
                # Send result
                await manager.send_message({
                    "type": "result",
                    "data": result,
                    "timestamp": datetime.now().isoformat()
                }, websocket)
                
            elif data.get("type") == "ping":
                await manager.send_message({
                    "type": "pong",
                    "timestamp": datetime.now().isoformat()
                }, websocket)
                
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        logger.info("WebSocket client disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}", exc_info=True)
        manager.disconnect(websocket)


# ============================================================================
# 4. CHECKER SERVICE (src/application/services/checker_service.py)
# ============================================================================

"""
Service layer untuk web integration
Menggunakan existing domain logic

IMPORTANT: Buat file ini di: src/application/services/checker_service.py
"""

from typing import Dict, List
import logging

# Import existing checkers jika ada
# from src.domain.checker.grammar_checker import GrammarChecker
# from src.domain.checker.style_checker import StyleChecker

logger = logging.getLogger(__name__)

class CheckerService:
    """
    Application service untuk checking logic
    Bridges web layer dengan domain layer
    
    TEMPORARY: Menggunakan mock implementation
    TODO: Replace dengan real GrammarChecker dan StyleChecker
    """
    
    def __init__(self):
        # TODO: Uncomment saat sudah ada
        # self.grammar_checker = GrammarChecker()
        # self.style_checker = StyleChecker()
        logger.info("CheckerService initialized (mock mode)")
    
    async def check_text(
        self, 
        text: str, 
        language: str = "id",
        check_types: List[str] = None
    ) -> Dict:
        """
        Main checking method
        
        Args:
            text: Text to check
            language: Language code
            check_types: Types of checks to perform
            
        Returns:
            Dictionary with check results
        """
        if check_types is None:
            check_types = ["grammar", "style"]
        
        logger.info(f"Checking text: {len(text)} chars, language: {language}")
        
        # MOCK IMPLEMENTATION - Replace dengan real logic
        results = {
            "original_text": text,
            "language": language,
            "issues": self._mock_check(text, check_types),
            "statistics": {},
            "suggestions": []
        }
        
        # Calculate statistics
        results["statistics"] = self._calculate_stats(text, results["issues"])
        
        # Generate suggestions
        results["suggestions"] = self._generate_suggestions(results["issues"])
        
        return results
    
    def _mock_check(self, text: str, check_types: List[str]) -> List[Dict]:
        """Mock checker - replace dengan real implementation"""
        issues = []
        
        # Simple mock: cari kata yang typo umum
        if "grammar" in check_types:
            if "yg" in text.lower():
                issues.append({
                    "type": "grammar",
                    "severity": "warning",
                    "message": "Singkatan 'yg' sebaiknya ditulis lengkap 'yang'",
                    "suggestion": text.replace("yg", "yang"),
                    "position": text.lower().find("yg")
                })
            
            if "dgn" in text.lower():
                issues.append({
                    "type": "grammar",
                    "severity": "warning",
                    "message": "Singkatan 'dgn' sebaiknya ditulis lengkap 'dengan'",
                    "suggestion": text.replace("dgn", "dengan"),
                    "position": text.lower().find("dgn")
                })
        
        if "style" in check_types:
            # Check kalimat terlalu panjang
            sentences = text.split('.')
            for i, sentence in enumerate(sentences):
                if len(sentence.split()) > 20:
                    issues.append({
                        "type": "style",
                        "severity": "info",
                        "message": f"Kalimat {i+1} terlalu panjang ({len(sentence.split())} kata). Pertimbangkan memecah menjadi 2 kalimat.",
                        "suggestion": "Pecah kalimat menjadi lebih pendek",
                        "position": text.find(sentence)
                    })
        
        return issues
    
    def _calculate_stats(self, text: str, issues: List) -> Dict:
        """Calculate text statistics"""
        return {
            "total_words": len(text.split()),
            "total_characters": len(text),
            "total_issues": len(issues),
            "grammar_issues": len([i for i in issues if i.get("type") == "grammar"]),
            "style_issues": len([i for i in issues if i.get("type") == "style"])
        }
    
    def _generate_suggestions(self, issues: List) -> List[str]:
        """Generate improvement suggestions"""
        suggestions = []
        
        if len(issues) > 10:
            suggestions.append("Banyak isu ditemukan. Fokus perbaiki isu grammar terlebih dahulu.")
        
        grammar_count = len([i for i in issues if i.get("type") == "grammar"])
        if grammar_count > 5:
            suggestions.append("Perhatikan penggunaan tanda baca dan struktur kalimat.")
        
        return suggestions


# ============================================================================
# 5. FRONTEND EXAMPLE (index.html)
# ============================================================================

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Grammar & Style Checker</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 16px;
            padding: 40px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        }
        h1 {
            color: #333;
            margin-bottom: 10px;
        }
        .subtitle {
            color: #666;
            margin-bottom: 30px;
        }
        textarea {
            width: 100%;
            height: 200px;
            padding: 15px;
            border: 2px solid #ddd;
            border-radius: 8px;
            font-size: 16px;
            font-family: inherit;
            resize: vertical;
        }
        textarea:focus {
            outline: none;
            border-color: #667eea;
        }
        .buttons {
            margin: 20px 0;
            display: flex;
            gap: 10px;
        }
        button {
            padding: 12px 24px;
            border: none;
            border-radius: 8px;
            font-size: 16px;
            cursor: pointer;
            transition: all 0.3s;
        }
        .btn-primary {
            background: #667eea;
            color: white;
        }
        .btn-primary:hover {
            background: #5568d3;
        }
        .btn-secondary {
            background: #e0e0e0;
            color: #333;
        }
        .results {
            margin-top: 30px;
        }
        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-bottom: 20px;
        }
        .stat-card {
            background: #f5f5f5;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
        }
        .stat-value {
            font-size: 32px;
            font-weight: bold;
            color: #667eea;
        }
        .stat-label {
            color: #666;
            margin-top: 5px;
        }
        .issue {
            background: #fff3cd;
            border-left: 4px solid #ffc107;
            padding: 15px;
            margin: 10px 0;
            border-radius: 4px;
        }
        .issue.error {
            background: #f8d7da;
            border-left-color: #dc3545;
        }
        .loading {
            text-align: center;
            color: #667eea;
            padding: 20px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>📝 Grammar & Style Checker</h1>
        <p class="subtitle">Periksa tata bahasa dan gaya penulisan Anda</p>
        
        <textarea id="textInput" placeholder="Ketik atau paste teks Anda di sini..."></textarea>
        
        <div class="buttons">
            <button class="btn-primary" onclick="checkText()">🔍 Check Text</button>
            <button class="btn-secondary" onclick="clearText()">🗑️ Clear</button>
        </div>
        
        <div id="results" class="results" style="display: none;">
            <h2>Hasil Pemeriksaan</h2>
            <div id="stats" class="stats"></div>
            <div id="issues"></div>
        </div>
        
        <div id="loading" class="loading" style="display: none;">
            Sedang memeriksa...
        </div>
    </div>

    <script>
        // REST API version
        async function checkText() {
            const text = document.getElementById('textInput').value;
            
            if (!text.trim()) {
                alert('Please enter some text to check');
                return;
            }
            
            document.getElementById('loading').style.display = 'block';
            document.getElementById('results').style.display = 'none';
            
            try {
                const response = await fetch('/api/check', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        text: text,
                        language: 'id',
                        check_types: ['grammar', 'style']
                    })
                });
                
                const result = await response.json();
                displayResults(result.data);
                
            } catch (error) {
                console.error('Error:', error);
                alert('Error checking text. Please try again.');
            } finally {
                document.getElementById('loading').style.display = 'none';
            }
        }
        
        function displayResults(data) {
            const statsDiv = document.getElementById('stats');
            const issuesDiv = document.getElementById('issues');
            const resultsDiv = document.getElementById('results');
            
            // Display statistics
            statsDiv.innerHTML = `
                <div class="stat-card">
                    <div class="stat-value">${data.statistics.total_words}</div>
                    <div class="stat-label">Words</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">${data.statistics.total_issues}</div>
                    <div class="stat-label">Issues Found</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">${data.statistics.grammar_issues}</div>
                    <div class="stat-label">Grammar Issues</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">${data.statistics.style_issues}</div>
                    <div class="stat-label">Style Issues</div>
                </div>
            `;
            
            // Display issues
            if (data.issues.length === 0) {
                issuesDiv.innerHTML = '<p style="color: green;">✓ No issues found! Great job!</p>';
            } else {
                issuesDiv.innerHTML = data.issues.map(issue => `
                    <div class="issue ${issue.severity === 'error' ? 'error' : ''}">
                        <strong>${issue.type}:</strong> ${issue.message}
                        ${issue.suggestion ? `<br><em>Suggestion: ${issue.suggestion}</em>` : ''}
                    </div>
                `).join('');
            }
            
            resultsDiv.style.display = 'block';
        }
        
        function clearText() {
            document.getElementById('textInput').value = '';
            document.getElementById('results').style.display = 'none';
        }
        
        // WebSocket version (optional, for real-time checking)
        let ws = null;
        
        function connectWebSocket() {
            ws = new WebSocket('ws://localhost:8000/ws/check');
            
            ws.onmessage = function(event) {
                const data = JSON.parse(event.data);
                if (data.type === 'result') {
                    displayResults(data.data);
                    document.getElementById('loading').style.display = 'none';
                }
            };
        }
        
        // Uncomment to use WebSocket
        // connectWebSocket();
    </script>
</body>
</html>
"""

@app.get("/demo", response_class=HTMLResponse)
async def demo_page():
    """Serve demo HTML page"""
    return HTML_TEMPLATE


# ============================================================================
# 6. DOCKER CONFIGURATION (Dockerfile)
# ============================================================================

DOCKERFILE = """
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txtc

# Copy application
COPY . .

# Expose port
EXPOSE 8000

# Run application
CMD ["uvicorn", "src.web_main:app", "--host", "0.0.0.0", "--port", "8000"]
"""

# ============================================================================
# 7. REQUIREMENTS (requirements.txt untuk web)
# ============================================================================

REQUIREMENTS = """
# Existing dependencies
# ... (your current dependencies)

# Web framework
fastapi==0.104.1
uvicorn[standard]==0.24.0
websockets==12.0
python-multipart==0.0.6

# CORS
python-cors==1.0.0
"""