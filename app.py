from flask import Flask, render_template, request, jsonify
import trace_processor
import os
import json
from datadog_client import DatadogClient

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/trace', methods=['POST'])
def trace_transaction():
    data = request.json
    txn_id = data.get('txn_id', '').strip()
    
    if not txn_id:
        return jsonify({"error": "Transaction ID is required"}), 400

    # Initialize Datadog client
    dd_client = DatadogClient()
    
    # 1. Get Events - Try Datadog first, then Splunk, then Mock
    events = trace_processor.get_datadog_logs(txn_id)
    data_source = "Datadog"
    
    if not events:
        events = trace_processor.get_splunk_logs(txn_id)
        data_source = "Splunk"
        
    if not events:
        events = trace_processor.get_mock_events(txn_id)
        data_source = "Mock"
    
    # 2. Analyze for Issues with SME Assignment
    issues = []
    
    # Use Datadog client for comprehensive error analysis
    if data_source in ["Datadog", "Splunk"]:
        issues = dd_client.analyze_errors(events)
    else:
        # Fallback analysis for mock data
        # Check for failures
        failures = [e for e in events if "FAIL" in e['status'].upper() or "ERROR" in e['status'].upper()]
        for f in failures:
            sme_info = dd_client._get_sme_for_component(f['component'])
            issues.append({
                "type": "Critical Failure",
                "component": f['component'],
                "message": f['message'],
                "severity": "HIGH",
                "sme_team": sme_info['team'],
                "sme_contact": sme_info['contact']
            })
            
        # Check for MQ stuck messages
        mq_stuck = [e for e in events if "Message-Queue" in e['component'] and (("Pending" in e['status']) or ("Unacknowledged" in e.get('status', '')))]
        for m in mq_stuck:
            sme_info = dd_client._get_sme_for_component(m['component'])
            issues.append({
                "type": "MQ Bottleneck",
                "component": m['component'],
                "message": f"Message stuck in '{m['status']}' state.",
                "severity": "MEDIUM",
                "sme_team": sme_info['team'],
                "sme_contact": sme_info['contact']
            })

    # 3. Construct Graph Data for Frontend (Mermaid or similar)
    graph_data = {
        "nodes": [],
        "edges": []
    }
    
    for i, evt in enumerate(events):
        # Determine style class based on status
        status_class = "default"
        status_upper = evt['status'].upper()
        
        if "FAIL" in status_upper or "ERROR" in status_upper or "TIMEOUT" in evt['message'].upper():
            status_class = "failure"
        elif "SKIPPED" in status_upper:
            status_class = "skipped"
        elif "PENDING" in status_upper or "WARN" in status_upper:
            status_class = "warning"
        else:
            # Captures Success, Authorized, In-Progress
            status_class = "success"
            
        graph_data["nodes"].append({
            "id": f"node_{i}",
            "label": evt['component'],
            "status": evt['status'],
            "message": evt['message'],
            "class": status_class
        })
        
        if i > 0:
            graph_data["edges"].append({
                "from": f"node_{i-1}",
                "to": f"node_{i}"
            })

    return jsonify({
        "transaction_id": txn_id,
        "data_source": data_source,
        "events": events,
        "issues": issues,
        "graph": graph_data
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
