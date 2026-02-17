# 🔍 Trace Analyzer - Quick Reference Card

## 🚀 Quick Start
```bash
# Start the application
.\start_server.bat

# Open in browser
http://127.0.0.1:5000
```

## 🧪 Test Transaction IDs (Mock Data)
| Transaction ID | Outcome | Use Case |
|---------------|---------|----------|
| `TXN-FAIL-003` | ❌ Critical Failure | Test SME assignment & error display |
| `TXN-HAPPY-001` | ✅ All Success | Test successful flow |
| `TXN-WARN-002` | ⚠️ Pending/Warning | Test MQ bottleneck detection |

## 🔑 Datadog Setup (One-Time)
```powershell
# 1. Set credentials
$env:DATADOG_API_KEY = "your_api_key"
$env:DATADOG_APP_KEY = "your_app_key"

# 2. Restart server
Ctrl+C (to stop)
.\start_server.bat
```

## 📊 UI Elements

### Status Bar
- **Transaction ID**: The ID you searched for
- **Status**: Overall result (SUCCESS / ISSUES DETECTED / CRITICAL FAILURE)
- **Data Source**: Where logs came from (🟢 Datadog / 🔵 Splunk / 🟠 Mock)

### Forensic Findings Panel
```
⚠️ [HIGH] Critical Failure at Payment-Gateway
    Connection timeout after 30s
    
    👥 SME Team: Payments Team
    📧 Contact: payments-team@company.com
```

### Visual Graph
- 🟢 **Green nodes**: Success
- 🟡 **Yellow nodes**: Warning/Pending
- 🔴 **Red nodes**: FAILURE (larger, bold)
- ⚪ **Gray nodes**: Skipped (never reached)

## 🎯 Severity Levels
| Badge | Color | Priority | Response |
|-------|-------|----------|----------|
| HIGH | 🔴 Red | P1 | Immediate escalation |
| MEDIUM | 🟠 Orange | P2 | Escalate within 1 hour |
| LOW | ⚪ White | P3 | Monitor & log |

## 🔧 Common Tasks

### Add New Component Mapping
Edit `datadog_client.py`:
```python
"YourService": {
    "team": "Your Team",
    "contact": "team@company.com"
}
```

### Test Datadog Connection
```bash
python test_datadog.py
```

### View Server Logs
- Check terminal where `start_server.bat` is running
- Look for "Datadog" or "Splunk" messages

### Stop Server
```bash
Ctrl+C (or)
.\stop_server.bat
```

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| "No module named 'requests'" | Run `pip install -r requirements.txt` |
| "Datadog not configured" | Set environment variables (see above) |
| "No logs found" | Check transaction ID exists in Datadog |
| Server won't start | Delete `.venv` folder and restart |
| Wrong SME assigned | Add component to `component_sme_map` |

## 📁 Key Files
- `app.py` - Main Flask application
- `datadog_client.py` - Datadog integration & SME logic
- `trace_processor.py` - Log processing
- `DATADOG_SETUP.md` - Full configuration guide
- `INTEGRATION_SUMMARY.md` - Feature overview

## 🔗 Resources
- **Full Setup**: `DATADOG_SETUP.md`
- **Overview**: `INTEGRATION_SUMMARY.md`
- **App Info**: `README.md`
- **Datadog API Docs**: https://docs.datadoghq.com/api/

## 💡 Pro Tips
1. **Bookmark the app**: `http://127.0.0.1:5000`
2. **Keep test IDs handy** for demos
3. **Customize SME mappings** for your org
4. **Share the visual graph** with stakeholders
5. **Use severity badges** to prioritize

---

**Need help?** See `DATADOG_SETUP.md` for detailed troubleshooting
