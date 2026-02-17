# Datadog Integration Configuration Guide

## Overview
The L2 Forensic Architect now integrates with Datadog to fetch detailed logs and automatically identify error components with SME (Subject Matter Expert) assignments for rapid escalation.

## Features
✅ **Automatic Datadog Integration** - Connects to Datadog API to fetch transaction logs  
✅ **Intelligent Error Detection** - Analyzes logs for failures, timeouts, and bottlenecks  
✅ **SME Assignment** - Automatically assigns issues to the right team with contact information  
✅ **Severity Classification** - Categorizes issues as HIGH, MEDIUM, or LOW priority  
✅ **Fallback Support** - Falls back to Splunk or mock data if Datadog is unavailable  

---

## Quick Start

### 1. Get Datadog API Credentials

You need two keys from your Datadog account:

1. **API Key** - For authentication
2. **Application Key** - For application-level access

To get these:
1. Log in to your Datadog account
2. Navigate to **Organization Settings** → **API Keys**
3. Copy your existing API key or create a new one
4. Navigate to **Organization Settings** → **Application Keys**
5. Create a new application key (give it a descriptive name like "Trace Analyzer")

### 2. Set Environment Variables

**Windows (PowerShell):**
```powershell
$env:DATADOG_API_KEY = "your_api_key_here"
$env:DATADOG_APP_KEY = "your_app_key_here"
$env:DATADOG_SITE = "datadoghq.com"  # Optional, default is datadoghq.com
```

**Windows (Command Prompt):**
```cmd
set DATADOG_API_KEY=your_api_key_here
set DATADOG_APP_KEY=your_app_key_here
set DATADOG_SITE=datadoghq.com
```

**Linux/Mac:**
```bash
export DATADOG_API_KEY="your_api_key_here"
export DATADOG_APP_KEY="your_app_key_here"
export DATADOG_SITE="datadoghq.com"
```

**For Permanent Configuration (Windows):**
1. Right-click on "This PC" or "My Computer"
2. Select "Properties"
3. Click "Advanced system settings"
4. Click "Environment Variables"
5. Under "User variables" or "System variables", click "New"
6. Add each variable name and value

### 3. Datadog Site Configuration

The `DATADOG_SITE` variable depends on your Datadog region:
- **US1** (default): `datadoghq.com`
- **US3**: `us3.datadoghq.com`
- **US5**: `us5.datadoghq.com`
- **EU**: `datadoghq.eu`
- **AP1**: `ap1.datadoghq.com`
- **GOV**: `ddog-gov.com`

---

## How It Works

### Log Fetching Priority
1. **Datadog** (Primary) - If credentials are configured
2. **Splunk** (Fallback) - If Datadog is unavailable
3. **Mock Data** (Testing) - If both are unavailable

### Log Query
The system searches for logs containing the transaction ID in the message or using a structured field `@transaction_id`.

**Default Query Format:**
```
@transaction_id:"TRAN-12345" OR "TRAN-12345"
```

### Time Range
- Default: Last 24 hours
- Configurable in code via `hours_back` parameter

---

## Customizing Component-to-SME Mapping

Edit `datadog_client.py` and update the `component_sme_map` dictionary:

```python
self.component_sme_map = {
    "Mobile App": {
        "team": "Mobile Engineering", 
        "contact": "mobile-team@company.com"
    },
    "Auth-Service": {
        "team": "IAM Team", 
        "contact": "iam-team@company.com"
    },
    "Payment-Gateway": {
        "team": "Payments Team", 
        "contact": "payments-team@company.com"
    },
    # Add your custom component mappings here
    "YourComponent": {
        "team": "Your Team Name",
        "contact": "your-team@company.com"
    }
}
```

**Tips:**
- Component names are matched case-insensitively with partial matching
- If no match is found, issues are assigned to "L2 Support Team"
- Use descriptive team names and valid email addresses

---

## Adjusting Log Field Mappings

Datadog logs have varying structures. Update these methods in `datadog_client.py` if your logs use different field names:

### Component/Service Name
```python
def _extract_component(self, attributes: Dict) -> str:
    component = (
        attributes.get('service') or        # Default
        attributes.get('service_name') or   # Common alternative
        attributes.get('component') or      # Another option
        attributes.get('source') or         # Fallback
        attributes.get('host', 'Unknown-Service')  # Last resort
    )
    return str(component)
```

### Status Detection
```python
def _extract_status(self, attributes: Dict) -> str:
    level = attributes.get('status', '').upper()
    message = str(attributes.get('message', '')).upper()
    
    if level in ['ERROR', 'FATAL', 'CRITICAL']:
        return 'FAILED'
    elif 'TIMEOUT' in message or 'FAILED' in message:
        return 'FAILED'
    # ... more conditions
```

---

## Testing the Integration

### 1. Test with Mock Data
Run the application without Datadog credentials configured:
```bash
.\start_server.bat
```

Search for: `TXN-FAIL-003`

You should see mock data with SME assignments.

### 2. Test with Datadog
1. Set your Datadog credentials (see above)
2. Restart the server
3. Search for a real transaction ID from your Datadog logs
4. Verify the "Data Source" shows "Datadog" (green badge)

### 3. Verify SME Assignments
Check that the "FORENSIC FINDINGS" panel shows:
- ✅ Severity badge (HIGH/MEDIUM/LOW)
- ✅ Component name
- ✅ SME Team name
- ✅ Contact email

---

## Troubleshooting

### Issue: "Datadog not configured"
**Solution:** Make sure environment variables are set and the server is restarted after setting them.

### Issue: "Datadog authentication failed (403)"
**Solution:** Verify your API and APP keys are correct and have the necessary permissions.

### Issue: "No logs found in Datadog"
**Solution:** 
- Check that the transaction ID exists in your Datadog logs
- Verify the time range (last 24 hours by default)
- Adjust the search query in `fetch_logs()` method if needed

### Issue: "Wrong component detected"
**Solution:** Update the `_extract_component()` method to match your log field names.

### Issue: "No SME assigned"
**Solution:** Add the component to `component_sme_map` in `datadog_client.py`.

---

## Advanced Configuration

### Custom Log Search Query
Edit `datadog_client.py`, method `fetch_logs()`:

```python
# Example: Search by custom field
query = f'@txn_id:"{transaction_id}"'

# Example: Filter by service
query = f'service:payment-gateway AND "{transaction_id}"'

# Example: Combine multiple conditions
query = f'(@transaction_id:"{transaction_id}") AND (env:production)'
```

### Adjust Error Detection Rules
Edit `analyze_errors()` method to add custom error patterns:

```python
# Example: Detect slow queries
if 'SLOW' in message.upper() and 'ms' in message:
    issue = self._create_issue(
        issue_type="Performance Issue",
        component=component,
        message=message,
        severity="MEDIUM",
        event=event
    )
    issues.append(issue)
```

---

## API Reference

### Environment Variables
| Variable | Required | Description | Default |
|----------|----------|-------------|---------|
| `DATADOG_API_KEY` | Yes | Your Datadog API key | - |
| `DATADOG_APP_KEY` | Yes | Your Datadog Application key | - |
| `DATADOG_SITE` | No | Datadog site URL | `datadoghq.com` |

### DatadogClient Methods

**`fetch_logs(transaction_id, hours_back=24)`**  
Fetches logs from Datadog for the specified transaction ID.

**`analyze_errors(events)`**  
Analyzes events and returns a list of issues with SME assignments.

**`generate_sme_report(issues)`**  
Generates a formatted text report for SME escalation.

---

## Security Best Practices

1. **Never commit credentials** - Don't hardcode API keys in code
2. **Use environment variables** - Always configure via environment
3. **Restrict permissions** - Use Datadog app keys with minimal required permissions
4. **Rotate keys regularly** - Change API keys periodically
5. **Monitor API usage** - Check Datadog for unusual API activity

---

## Next Steps

1. ✅ Configure Datadog credentials
2. ✅ Customize component-to-SME mappings
3. ✅ Test with real transaction IDs
4. ✅ Adjust log field mappings if needed
5. ✅ Train your team on using the tool

For support, contact your L2 team or refer to the Datadog API documentation: https://docs.datadoghq.com/api/
