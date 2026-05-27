"""Web interface routes for user-friendly access"""
from flask import Blueprint, render_template_string, send_from_directory, render_template
import os

web_bp = Blueprint('web', __name__, template_folder='../templates')

@web_bp.route('/logo.webp')
def serve_logo():
    """Serve the QHW MEDSPA logo"""
    return send_from_directory('/home/ubuntu/qhw_medspa_ai_agent', 'qhw_medspa_logo.webp')

@web_bp.route('/dashboard')
def dashboard():
    """Main dashboard interface with QHW MEDSPA branding"""
    html = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>QHW MEDSPA - AI Agent Dashboard</title>
    <style>
        * { 
            margin: 0; 
            padding: 0; 
            box-sizing: border-box; 
        }
        
        :root {
            --qhw-gold: #D4AF37;
            --qhw-cream: #F5F5DC;
            --qhw-dark: #1a1a1a;
            --qhw-black: #000000;
            --qhw-white: #ffffff;
            --qhw-gray: #333333;
            --qhw-light-gray: #f8f9fa;
        }
        
        body {
            font-family: 'Segoe UI', 'Helvetica Neue', Arial, sans-serif;
            background: linear-gradient(135deg, var(--qhw-black) 0%, var(--qhw-gray) 100%);
            min-height: 100vh;
            color: var(--qhw-white);
        }
        
        .top-bar {
            background: var(--qhw-black);
            border-bottom: 2px solid var(--qhw-gold);
            padding: 15px 40px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 4px 6px rgba(0,0,0,0.3);
        }
        
        .logo-section {
            display: flex;
            align-items: center;
            gap: 20px;
        }
        
        .logo {
            height: 60px;
            width: auto;
        }
        
        .brand-name {
            font-size: 1.8em;
            font-weight: 700;
            color: var(--qhw-white);
            letter-spacing: 2px;
        }
        
        .tagline {
            background: var(--qhw-gold);
            color: var(--qhw-black);
            padding: 8px 20px;
            border-radius: 25px;
            font-weight: 600;
            font-size: 0.9em;
            letter-spacing: 1px;
        }
        
        .container {
            max-width: 1400px;
            margin: 30px auto;
            padding: 0 20px;
        }
        
        .hero-section {
            background: linear-gradient(135deg, rgba(212, 175, 55, 0.1) 0%, rgba(26, 26, 26, 0.8) 100%);
            border: 2px solid var(--qhw-gold);
            border-radius: 15px;
            padding: 40px;
            text-align: center;
            margin-bottom: 30px;
            box-shadow: 0 10px 30px rgba(212, 175, 55, 0.2);
        }
        
        .hero-title {
            font-size: 2.5em;
            margin-bottom: 15px;
            color: var(--qhw-gold);
            text-shadow: 2px 2px 4px rgba(0,0,0,0.5);
        }
        
        .hero-subtitle {
            font-size: 1.3em;
            color: var(--qhw-cream);
            margin-bottom: 10px;
        }
        
        .hero-tagline {
            font-size: 1.5em;
            color: var(--qhw-white);
            font-weight: 300;
            margin-top: 20px;
            font-style: italic;
        }
        
        .tabs {
            display: flex;
            background: var(--qhw-dark);
            border: 2px solid var(--qhw-gold);
            border-radius: 10px 10px 0 0;
            overflow-x: auto;
        }
        
        .tab {
            padding: 18px 30px;
            cursor: pointer;
            border: none;
            background: none;
            font-size: 1.1em;
            font-weight: 600;
            color: var(--qhw-cream);
            transition: all 0.3s;
            white-space: nowrap;
            border-right: 1px solid rgba(212, 175, 55, 0.3);
        }
        
        .tab:last-child {
            border-right: none;
        }
        
        .tab:hover { 
            background: rgba(212, 175, 55, 0.2);
            color: var(--qhw-gold);
        }
        
        .tab.active {
            background: var(--qhw-gold);
            color: var(--qhw-black);
            font-weight: 700;
        }
        
        .tab-content { 
            display: none; 
            background: var(--qhw-dark);
            border: 2px solid var(--qhw-gold);
            border-top: none;
            border-radius: 0 0 10px 10px;
            padding: 40px;
        }
        
        .tab-content.active { 
            display: block; 
        }
        
        .section {
            background: rgba(26, 26, 26, 0.6);
            padding: 30px;
            border-radius: 12px;
            margin-bottom: 25px;
            border: 1px solid var(--qhw-gold);
            box-shadow: 0 4px 15px rgba(212, 175, 55, 0.1);
        }
        
        .section h3 {
            color: var(--qhw-gold);
            margin-bottom: 20px;
            font-size: 1.5em;
            border-bottom: 2px solid var(--qhw-gold);
            padding-bottom: 10px;
        }
        
        .section p {
            color: var(--qhw-cream);
            line-height: 1.6;
            margin-bottom: 15px;
        }
        
        .form-group { 
            margin-bottom: 25px; 
        }
        
        .form-group label {
            display: block;
            margin-bottom: 10px;
            color: var(--qhw-gold);
            font-weight: 600;
            font-size: 1.05em;
        }
        
        .form-group input, 
        .form-group select, 
        .form-group textarea {
            width: 100%;
            padding: 15px;
            background: rgba(255, 255, 255, 0.1);
            border: 2px solid var(--qhw-gold);
            border-radius: 8px;
            font-size: 1em;
            color: var(--qhw-white);
            transition: all 0.3s;
        }
        
        .form-group input:focus, 
        .form-group select:focus, 
        .form-group textarea:focus {
            outline: none;
            border-color: var(--qhw-cream);
            background: rgba(255, 255, 255, 0.15);
            box-shadow: 0 0 15px rgba(212, 175, 55, 0.3);
        }
        
        .form-group textarea { 
            min-height: 120px; 
            resize: vertical;
            font-family: inherit;
        }
        
        .form-group input::placeholder,
        .form-group textarea::placeholder {
            color: rgba(245, 245, 220, 0.5);
        }
        
        .btn {
            padding: 15px 35px;
            border: none;
            border-radius: 8px;
            font-size: 1.1em;
            font-weight: 700;
            cursor: pointer;
            transition: all 0.3s;
            margin-right: 10px;
            margin-bottom: 10px;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        
        .btn-primary {
            background: var(--qhw-gold);
            color: var(--qhw-black);
            box-shadow: 0 4px 15px rgba(212, 175, 55, 0.3);
        }
        
        .btn-primary:hover {
            transform: translateY(-3px);
            box-shadow: 0 8px 25px rgba(212, 175, 55, 0.5);
            background: var(--qhw-cream);
        }
        
        .btn-primary:active {
            transform: translateY(-1px);
        }
        
        .result-box {
            background: rgba(0, 0, 0, 0.5);
            padding: 25px;
            border-radius: 10px;
            margin-top: 25px;
            border: 2px solid var(--qhw-gold);
            max-height: 500px;
            overflow-y: auto;
        }
        
        .result-box h4 {
            color: var(--qhw-gold);
            margin-bottom: 15px;
            font-size: 1.3em;
        }
        
        .result-box pre {
            background: rgba(255, 255, 255, 0.05);
            padding: 20px;
            border-radius: 8px;
            overflow-x: auto;
            font-size: 0.9em;
            line-height: 1.6;
            color: var(--qhw-cream);
            border: 1px solid rgba(212, 175, 55, 0.3);
        }
        
        .chat-container {
            background: rgba(0, 0, 0, 0.4);
            border: 2px solid var(--qhw-gold);
            border-radius: 12px;
            padding: 25px;
            max-height: 600px;
            overflow-y: auto;
            margin-top: 20px;
        }
        
        .chat-container::-webkit-scrollbar {
            width: 10px;
        }
        
        .chat-container::-webkit-scrollbar-track {
            background: rgba(0, 0, 0, 0.3);
            border-radius: 5px;
        }
        
        .chat-container::-webkit-scrollbar-thumb {
            background: var(--qhw-gold);
            border-radius: 5px;
        }
        
        .message {
            padding: 18px 22px;
            margin: 15px 0;
            border-radius: 15px;
            max-width: 80%;
            line-height: 1.6;
            box-shadow: 0 4px 10px rgba(0,0,0,0.3);
        }
        
        .message.user {
            background: linear-gradient(135deg, var(--qhw-gold) 0%, var(--qhw-cream) 100%);
            color: var(--qhw-black);
            margin-left: auto;
            text-align: right;
            font-weight: 500;
        }
        
        .message.assistant {
            background: rgba(255, 255, 255, 0.1);
            color: var(--qhw-white);
            margin-right: auto;
            border: 1px solid var(--qhw-gold);
        }
        
        .footer {
            text-align: center;
            padding: 30px;
            color: var(--qhw-cream);
            margin-top: 40px;
            border-top: 2px solid var(--qhw-gold);
        }
        
        .footer-tagline {
            font-size: 1.2em;
            font-style: italic;
            margin-bottom: 10px;
            color: var(--qhw-gold);
        }
        
        .contact-info {
            margin-top: 15px;
            font-size: 0.95em;
        }
        
        @media (max-width: 768px) {
            .top-bar {
                flex-direction: column;
                gap: 15px;
                padding: 20px;
            }
            
            .hero-title {
                font-size: 1.8em;
            }
            
            .tabs {
                flex-wrap: wrap;
            }
            
            .tab {
                flex: 1 1 auto;
                min-width: 150px;
            }
        }
    </style>
</head>
<body>
    <div class="top-bar">
        <div class="logo-section">
            <img src="/logo.webp" alt="QHW MEDSPA Logo" class="logo">
            <div class="brand-name">QHW MEDSPA</div>
        </div>
        <div class="tagline">INNOVATING REGENERATIVE MEDICINE</div>
    </div>
    
    <div class="container">
        <div class="hero-section">
            <h1 class="hero-title">AI Agent Dashboard</h1>
            <p class="hero-subtitle">Advanced Patient Management & Health Optimization</p>
            <p class="hero-tagline">Look Good • Feel Good • Live Good</p>
        </div>
        
        <div class="tabs">
            <button class="tab active" onclick="showTab('ai')">🤖 AI Assistant</button>
            <button class="tab" onclick="showTab('progress')">📈 Progress Tracker</button>
            <button class="tab" onclick="showTab('library')">📚 Health Library</button>
            <button class="tab" onclick="showTab('api')">🔧 API Documentation</button>
        </div>
        
        <!-- AI Assistant Tab -->
        <div id="ai" class="tab-content active">
            <div class="section">
                <h3>🤖 AI Assistant</h3>
                <p>Ask questions about treatments, appointments, health optimization, or any wellness concerns.</p>
                <div class="form-group">
                    <label>Your Message:</label>
                    <textarea id="aiMessage" placeholder="Ask about Botox, weight loss programs, aesthetic treatments, or schedule an appointment..."></textarea>
                </div>
                <button class="btn btn-primary" onclick="sendAIMessage()">Send Message</button>
                <div id="chatContainer" class="chat-container"></div>
            </div>
        </div>
        
        <!-- Progress Tracker Tab -->
        <div id="progress" class="tab-content">
            <div class="section">
                <h3>📈 Patient Progress Tracker</h3>
                <p>Monitor patient metrics, lab results, workouts, medication adherence, and treatment outcomes.</p>
                <div class="form-group">
                    <label>Patient ID:</label>
                    <input type="number" id="patientId" value="1" placeholder="Enter patient ID">
                </div>
                <button class="btn btn-primary" onclick="viewProgress()">View Progress Data</button>
                <div id="progressResult" class="result-box" style="display:none;"></div>
            </div>
        </div>
        
        <!-- Health Library Tab -->
        <div id="library" class="tab-content">
            <div class="section">
                <h3>📚 QHW Health Library</h3>
                <p>Browse educational resources, treatment information, and wellness guides for your patients.</p>
                <button class="btn btn-primary" onclick="viewLibrary()">View All Resources</button>
                <div id="libraryResult" class="result-box" style="display:none;"></div>
            </div>
        </div>
        
        <!-- API Docs Tab -->
        <div id="api" class="tab-content">
            <div class="section">
                <h3>🔧 API Documentation</h3>
                <p>Technical documentation for developers and system integrators.</p>
                <h4 style="color: var(--qhw-cream); margin-top: 20px; margin-bottom: 15px;">Available API Endpoints:</h4>
                <ul style="line-height: 2.2; color: var(--qhw-cream); margin-left: 20px;">
                    <li><strong style="color: var(--qhw-gold);">AI Assistant:</strong> POST /api/ai/chat</li>
                    <li><strong style="color: var(--qhw-gold);">Progress Tracker:</strong> /api/progress-enhanced/*</li>
                    <li><strong style="color: var(--qhw-gold);">Health Library:</strong> /api/health-library/*</li>
                    <li><strong style="color: var(--qhw-gold);">Charts & Analytics:</strong> /api/charts/*</li>
                    <li><strong style="color: var(--qhw-gold);">Appointments:</strong> /api/appointments/*</li>
                    <li><strong style="color: var(--qhw-gold);">Patients:</strong> /api/patients/*</li>
                    <li><strong style="color: var(--qhw-gold);">Medications:</strong> /api/medications/*</li>
                </ul>
                <button class="btn btn-primary" onclick="viewAllEndpoints()" style="margin-top: 20px;">View Full API Response</button>
                <div id="apiResult" class="result-box" style="display:none;"></div>
            </div>
        </div>
    </div>
    
    <div class="footer">
        <div class="footer-tagline">Look Good • Feel Good • Live Good</div>
        <div class="contact-info">
            <strong>QHW MEDSPA</strong><br>
            Phone: (801) 930-9381<br>
            Email: QUINTESSENCEHW@GMAIL.COM
        </div>
    </div>
    
    <script>
        const API_URL = window.location.origin;
        
        function showTab(tabName) {
            document.querySelectorAll('.tab-content').forEach(tab => tab.classList.remove('active'));
            document.querySelectorAll('.tab').forEach(tab => tab.classList.remove('active'));
            document.getElementById(tabName).classList.add('active');
            event.target.classList.add('active');
        }
        
        async function sendAIMessage() {
            const message = document.getElementById('aiMessage').value;
            if (!message) {
                alert('Please enter a message');
                return;
            }
            
            const chatContainer = document.getElementById('chatContainer');
            chatContainer.innerHTML += `<div class="message user">${message}</div>`;
            chatContainer.scrollTop = chatContainer.scrollHeight;
            
            try {
                const response = await fetch(`${API_URL}/api/ai/chat`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        message: message,
                        location_id: 'sTlvBmkmprvkMvPdOFsT'
                    })
                });
                const data = await response.json();
                const aiResponse = data.ai_response || JSON.stringify(data, null, 2);
                chatContainer.innerHTML += `<div class="message assistant">${aiResponse}</div>`;
                chatContainer.scrollTop = chatContainer.scrollHeight;
                document.getElementById('aiMessage').value = '';
            } catch (error) {
                chatContainer.innerHTML += `<div class="message assistant">Error: ${error.message}</div>`;
            }
        }
        
        // Allow Enter key to send message (Shift+Enter for new line)
        document.addEventListener('DOMContentLoaded', function() {
            const textarea = document.getElementById('aiMessage');
            if (textarea) {
                textarea.addEventListener('keydown', function(e) {
                    if (e.key === 'Enter' && !e.shiftKey) {
                        e.preventDefault();
                        sendAIMessage();
                    }
                });
            }
        });
        
        async function viewProgress() {
            const patientId = document.getElementById('patientId').value;
            const resultDiv = document.getElementById('progressResult');
            resultDiv.style.display = 'block';
            resultDiv.innerHTML = '<h4>Loading...</h4>';
            
            try {
                const response = await fetch(`${API_URL}/api/progress-enhanced/entries/patient/${patientId}`);
                const data = await response.json();
                resultDiv.innerHTML = `<h4>Progress Entries for Patient ${patientId}</h4><pre>${JSON.stringify(data, null, 2)}</pre>`;
            } catch (error) {
                resultDiv.innerHTML = `<h4>Error</h4><pre>${error.message}</pre>`;
            }
        }
        
        async function viewLibrary() {
            const resultDiv = document.getElementById('libraryResult');
            resultDiv.style.display = 'block';
            resultDiv.innerHTML = '<h4>Loading...</h4>';
            
            try {
                const response = await fetch(`${API_URL}/api/health-library/resources`);
                const data = await response.json();
                resultDiv.innerHTML = `<h4>QHW Health Library Resources</h4><pre>${JSON.stringify(data, null, 2)}</pre>`;
            } catch (error) {
                resultDiv.innerHTML = `<h4>Error</h4><pre>${error.message}</pre>`;
            }
        }
        
        async function viewAllEndpoints() {
            const resultDiv = document.getElementById('apiResult');
            resultDiv.style.display = 'block';
            resultDiv.innerHTML = '<h4>Loading...</h4>';
            
            try {
                const response = await fetch(`${API_URL}/`);
                const data = await response.json();
                resultDiv.innerHTML = `<h4>Available API Endpoints</h4><pre>${JSON.stringify(data, null, 2)}</pre>`;
            } catch (error) {
                resultDiv.innerHTML = `<h4>Error</h4><pre>${error.message}</pre>`;
            }
        }
    </script>
</body>
</html>
    """
    return render_template_string(html)

