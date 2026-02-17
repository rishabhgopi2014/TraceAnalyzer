document.addEventListener('DOMContentLoaded', () => {
    mermaid.initialize({ startOnLoad: false, theme: 'dark' });
});

async function traceTransaction() {
    const txnId = document.getElementById('txnIdInput').value;
    const btn = document.getElementById('traceBtn');
    const btnText = btn.querySelector('.btn-text');
    const loader = document.getElementById('btnLoader');
    const results = document.getElementById('resultsSection');

    if (!txnId) return;

    // Loading State
    btn.disabled = true;
    btnText.style.opacity = '0';
    loader.style.display = 'block';
    results.classList.add('hidden');

    try {
        const response = await fetch('/api/trace', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ txn_id: txnId })
        });

        const data = await response.json();

        if (response.ok) {
            renderResults(data);
        } else {
            alert(data.error || 'Trace Failed');
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Network or Server Error');
    } finally {
        // Reset State
        btn.disabled = false;
        btnText.style.opacity = '1';
        loader.style.display = 'none';
    }
}

function renderResults(data) {
    const resultsSection = document.getElementById('resultsSection');
    resultsSection.classList.remove('hidden');

    // 1. Status Bar
    document.getElementById('displayTxnId').textContent = data.transaction_id;
    const statusEl = document.getElementById('overallStatus');

    // Determine overall status from issues
    if (data.issues.length > 0) {
        // Check for high severity issues
        const highSeverity = data.issues.some(i => i.severity === 'HIGH');
        statusEl.textContent = highSeverity ? 'CRITICAL FAILURE' : 'ISSUES DETECTED';
        statusEl.style.color = highSeverity ? '#ff7b72' : '#ffa657';
        statusEl.style.borderColor = highSeverity ? '#ff7b72' : '#ffa657';
    } else {
        statusEl.textContent = 'SUCCESS';
        statusEl.style.color = '#7ee787';
        statusEl.style.borderColor = '#7ee787';
    }

    // Display data source if available
    if (data.data_source) {
        const dataSourceBadge = document.createElement('div');
        dataSourceBadge.className = 'status-item';
        dataSourceBadge.innerHTML = `
            <span class="label">Data Source:</span>
            <span class="value tag" style="color: ${data.data_source === 'Datadog' ? '#7ee787' : (data.data_source === 'Mock' ? '#ffa657' : '#58a6ff')};">${data.data_source}</span>
        `;
        const statusBar = document.querySelector('.status-bar');
        // Remove existing data source badge if any
        const existingBadge = statusBar.querySelector('.data-source-badge');
        if (existingBadge) existingBadge.remove();
        dataSourceBadge.classList.add('data-source-badge');
        statusBar.appendChild(dataSourceBadge);
    }

    // 2. Generate Mermaid Graph
    const graphDiv = document.getElementById('mermaidGraph');
    const graphDef = generateMermaidDefinition(data.graph);

    graphDiv.innerHTML = `<div class="mermaid">${graphDef}</div>`;
    mermaid.run({
        nodes: [graphDiv.querySelector('.mermaid')]
    });

    // 3. Issues List
    const issuesPanel = document.getElementById('issuesPanel');
    const issuesList = document.getElementById('issuesList');
    issuesList.innerHTML = '';

    if (data.issues.length > 0) {
        issuesPanel.classList.remove('hidden');
        data.issues.forEach(issue => {
            const li = document.createElement('li');
            li.className = 'issue-item';

            // Severity badge color
            let severityColor = '#ffa657'; // default orange
            if (issue.severity === 'HIGH') severityColor = '#ff7b72';
            else if (issue.severity === 'MEDIUM') severityColor = '#ffa657';
            else if (issue.severity === 'LOW') severityColor = '#f0f6fc';

            li.innerHTML = `
                <div class="issue-header">
                    <span class="issue-icon">⚠️</span>
                    <span class="severity-badge" style="background-color: ${severityColor};">${issue.severity || 'UNKNOWN'}</span>
                </div>
                <div class="issue-body">
                    <strong>${issue.type}</strong> at <span class="component-name">${issue.component}</span><br>
                    <small class="issue-message">${issue.message}</small>
                    ${issue.sme_team ? `
                    <div class="sme-info">
                        <div class="sme-row">
                            <span class="sme-label">👥 SME Team:</span>
                            <span class="sme-value">${issue.sme_team}</span>
                        </div>
                        <div class="sme-row">
                            <span class="sme-label">📧 Contact:</span>
                            <span class="sme-value">${issue.sme_contact}</span>
                        </div>
                    </div>
                    ` : ''}
                </div>
            `;
            issuesList.appendChild(li);
        });
    } else {
        issuesPanel.classList.add('hidden');
    }

    // 4. Logs
    const logsContainer = document.getElementById('logsContainer');
    logsContainer.innerHTML = '';
    data.events.forEach(evt => {
        const div = document.createElement('div');
        let statusClass = 'default';
        if (evt.status.includes('Success')) statusClass = 'success';
        else if (evt.status.includes('FAIL')) statusClass = 'fail';
        else if (evt.status.includes('Pending')) statusClass = 'warn';
        else if (evt.status.includes('Skipped')) statusClass = 'skip';

        div.className = `log-entry ${statusClass}`;
        div.innerHTML = `
            <span>[${evt.component}]</span>
            <span>${evt.message}</span>
        `;
        logsContainer.appendChild(div);
    });
}

function generateMermaidDefinition(graphData) {
    // 1. Configure Theme for High Contrast
    // - lineColor/arrowheadColor: White (#ffffff) for visibility on dark background
    // - fontSize: Larger for readability
    let def = '%%{init: {"theme": "base", "themeVariables": { "lineColor": "#ffffff", "arrowheadColor": "#ffffff", "fontSize": "20px", "fontFamily": "arial", "primaryColor": "#ffffff", "edgeLabelBackground":"#161b22" }, "flowchart": { "nodeSpacing": 50, "rankSpacing": 100, "curve": "basis" }}}%%\n';
    def += 'graph LR\n';

    // 2. Define Styles
    // Success: Bright Green, White Text
    def += 'classDef success fill:#2da44e,stroke:#ffffff,color:#ffffff,stroke-width:2px,rx:5,ry:5,font-weight:bold;\n';

    // Failure: BRIGHT RED, White Text, Thick White Border (High Alert)
    def += 'classDef failure fill:#ff0000,stroke:#ffffff,color:#ffffff,stroke-width:5px,rx:5,ry:5,font-weight:bold,font-size:22px;\n';

    // Skipped: Dark Gray, Gray Text, Dashed
    def += 'classDef skipped fill:#21262d,stroke:#6e7681,color:#8b949e,stroke-width:2px,stroke-dasharray: 4 4,rx:5,ry:5,font-size:16px;\n';

    def += 'classDef default fill:#161b22,stroke:#30363d,color:#f0f6fc,rx:5,ry:5,font-size:18px;\n';

    // 3. Add Nodes
    graphData.nodes.forEach(node => {
        // Sanitize Label
        const label = node.label.replace(/['"()]/g, '');
        const message = node.message.replace(/['"()]/g, '');

        // Add specific coloring for error codes in the message if possible, 
        // essentially just making the whole node the alert color is best for "highlighting".
        def += `${node.id}["${label}<br/><br/>${message}"]:::${node.class}\n`;
    });

    // 4. Add Edges
    graphData.edges.forEach((edge, index) => {
        const targetNode = graphData.nodes.find(n => n.id === edge.to);

        // Use dotted line for skipped paths
        const isSkipped = (targetNode && targetNode.class === 'skipped');
        const linkStr = isSkipped ? '-.->' : '-->';

        def += `${edge.from} ${linkStr} ${edge.to}\n`;

        // Force styling on this link to ensure visibility
        // Stroke width 3px, White color
        def += `linkStyle ${index} stroke:#ffffff,stroke-width:3px;\n`;
    });

    return def;
}
