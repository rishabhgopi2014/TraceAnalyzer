# L2 Forensic Architect - Trace Analyzer

## 1. High-Level Logic

The **Trace Analyzer** is designed to provide forensic visibility into complex microservice transactions. It operates on the following principles:

### Core Workflow
1.  **Ingest Transaction ID**: The user provides a unique ID (e.g., `TRAD-34224`).
2.  **Log Extraction**: The system queries logs in the following priority:
    *   **Datadog** (Primary): Connects to Datadog API for detailed log retrieval
    *   **Splunk** (Fallback): If Datadog is unavailable
    *   **Mock Data** (Testing): If both are unavailable, simulates realistic scenarios
3.  **Graph Construction**: Parses sequential events to reconstruct the service call chain.
4.  **Forensic Analysis**:
    *   **Success (Green)**: Services that processed the request successfully.
    *   **Warning (Yellow)**: Services with warnings or pending states (e.g., MQ queues).
    *   **Failure (Red)**: The point of impact - exact service that returned an error or timeout.
    *   **Skipped (Gray)**: Downstream services that were never reached.
5.  **SME Assignment**: Automatically identifies the responsible team and contact for each error.
6.  **Visual Rendering**: Generates a high-contrast mind map using Mermaid.js to highlight failure points immediately.

---

## 2. Technology Stack

*   **Backend**: Python (Flask)
    *   Lightweight API server to handle requests.
    *   `splunk-sdk`: For connecting to enterprise logging.
*   **Frontend**: HTML5, CSS3, JavaScript
    *   **Mermaid.js**: For dynamic, client-side graph rendering.
    *   **Vanilla JS**: efficient DOM manipulation without heavy framework overhead.
*   **Data Processing**: 
    *   Graph logic based on adjacency lists to determine flow.
    *   Mock data generator for testing scenarios.

---

## 3. Architecture Diagram

```mermaid
graph TD
    User((Forensic Architect)) -->|Input Txn ID| UI[Frontend UI]
    UI -->|POST /api/trace| API[Flask API Server]
    
    subgraph Backend Services
        API -->|Query| Splunk[(Splunk Logs)]
        API -->|Fallback| Mock[Mock Generator]
        
        Splunk -->|Raw Events| Processor[Trace Processor]
        Mock -->|Simulated Events| Processor
        
        Processor -->|Detect Failures| Analyzer[Forensic Engine]
        Processor -->|Build Graph| GraphBuilder[Graph Logic]
    end
    
    Analyzer -->|Issues & Alerts| Response
    GraphBuilder -->|Node/Edge Data| Response
    
    Response -->|JSON| UI
    UI -->|Render| Mermaid[Mermaid.js Visualization]
```

## 4. Operational Scripts

### Launching the Application
Run the provided batch file to set up the environment and start the server:
```cmd
.\start_server.bat
```
*   **Automated Setup**: Creates/activates virtual environment (`.venv`).
*   **Dependency Management**: Installs required packages from `requirements.txt`.
*   **Execution**: Launches Flask on port 5000.

### Stopping the Application
To safely terminate all running Python processes associated with the server:
```cmd
.\stop_server.bat
```

## 5. Datadog Integration

The application now supports **Datadog** as the primary log source for production environments.

### Quick Setup
1. Set environment variables with your Datadog credentials:
```powershell
$env:DATADOG_API_KEY = "your_api_key_here"
$env:DATADOG_APP_KEY = "your_app_key_here"
```

2. Restart the server and start tracing transactions!

### Features
✅ Real-time log fetching from Datadog  
✅ Automatic error component identification  
✅ SME (Subject Matter Expert) assignment for rapid escalation  
✅ Severity classification (HIGH/MEDIUM/LOW)  
✅ Fallback to Splunk or Mock data if Datadog is unavailable  

📖 **For detailed configuration, customization, and troubleshooting, see [DATADOG_SETUP.md](DATADOG_SETUP.md)**
