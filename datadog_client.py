"""
Datadog Client for Log Aggregation and Analysis
Fetches detailed logs from Datadog and identifies error components for SME assignment
"""

import os
import requests
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import json


class DatadogClient:
    """Client to interact with Datadog Logs API"""
    
    def __init__(self):
        self.api_key = os.getenv('DATADOG_API_KEY', '')
        self.app_key = os.getenv('DATADOG_APP_KEY', '')
        self.site = os.getenv('DATADOG_SITE', 'datadoghq.com')  # e.g., datadoghq.com, datadoghq.eu
        self.base_url = f"https://api.{self.site}/api/v2"
        
        # Component to SME mapping
        self.component_sme_map = {
            "Mobile App": {"team": "Mobile Engineering", "contact": "mobile-team@company.com"},
            "Auth-Service": {"team": "IAM Team", "contact": "iam-team@company.com"},
            "Payment-Gateway": {"team": "Payments Team", "contact": "payments-team@company.com"},
            "Payment-Gateway-Orchestrator": {"team": "Payments Team", "contact": "payments-team@company.com"},
            "Core-Banking": {"team": "Core Banking", "contact": "core-banking@company.com"},
            "Notification-Svc": {"team": "Notifications", "contact": "notifications-team@company.com"},
            "Message-Queue": {"team": "Infrastructure", "contact": "infra-team@company.com"},
            "MQ-Server": {"team": "Infrastructure", "contact": "infra-team@company.com"},
            "3rd-Party-Connector": {"team": "Integrations", "contact": "integrations-team@company.com"},
            "Ledger-Service": {"team": "Accounting", "contact": "accounting-team@company.com"},
            "Consumer-Service": {"team": "Backend Services", "contact": "backend-team@company.com"},
            "Database": {"team": "Database Admin", "contact": "dba-team@company.com"},
            "API-Gateway": {"team": "API Team", "contact": "api-team@company.com"},
        }
        
    def is_configured(self) -> bool:
        """Check if Datadog credentials are configured"""
        return bool(self.api_key and self.app_key)
    
    def fetch_logs(self, transaction_id: str, hours_back: int = 24) -> Optional[List[Dict]]:
        """
        Fetch logs from Datadog for a specific transaction ID
        
        Args:
            transaction_id: The transaction ID to search for
            hours_back: How many hours back to search (default: 24)
            
        Returns:
            List of log events or None if fetch fails
        """
        if not self.is_configured():
            print("⚠️  Datadog credentials not configured. Set DATADOG_API_KEY and DATADOG_APP_KEY environment variables.")
            return None
        
        try:
            # Calculate time range
            now = datetime.utcnow()
            from_time = now - timedelta(hours=hours_back)
            
            # Build the search query
            # Adjust this query based on your Datadog log structure
            query = f'@transaction_id:"{transaction_id}" OR "{transaction_id}"'
            
            # Prepare request
            url = f"{self.base_url}/logs/events/search"
            headers = {
                "DD-API-KEY": self.api_key,
                "DD-APPLICATION-KEY": self.app_key,
                "Content-Type": "application/json"
            }
            
            payload = {
                "filter": {
                    "query": query,
                    "from": from_time.isoformat() + "Z",
                    "to": now.isoformat() + "Z"
                },
                "sort": "timestamp",
                "page": {
                    "limit": 1000  # Adjust based on expected log volume
                }
            }
            
            print(f"📡 Fetching logs from Datadog for transaction: {transaction_id}")
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                logs = data.get('data', [])
                print(f"✅ Retrieved {len(logs)} logs from Datadog")
                return self._parse_logs(logs, transaction_id)
            elif response.status_code == 403:
                print("❌ Datadog authentication failed. Check your API and APP keys.")
                return None
            else:
                print(f"❌ Datadog API returned status {response.status_code}: {response.text}")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Error connecting to Datadog: {e}")
            return None
        except Exception as e:
            print(f"❌ Unexpected error fetching Datadog logs: {e}")
            return None
    
    def _parse_logs(self, logs: List[Dict], transaction_id: str) -> List[Dict]:
        """
        Parse raw Datadog logs into structured events
        
        Args:
            logs: Raw log data from Datadog API
            transaction_id: The transaction ID being traced
            
        Returns:
            List of structured event dictionaries
        """
        events = []
        
        for log in logs:
            try:
                attributes = log.get('attributes', {})
                
                # Extract relevant fields (adjust based on your log structure)
                component = self._extract_component(attributes)
                status = self._extract_status(attributes)
                message = self._extract_message(attributes)
                timestamp = attributes.get('timestamp', '')
                level = attributes.get('status', 'info').upper()
                
                # Construct event
                event = {
                    'component': component,
                    'status': status,
                    'message': message,
                    'timestamp': timestamp,
                    'level': level,
                    'raw_attributes': attributes  # Keep for detailed analysis
                }
                
                events.append(event)
                
            except Exception as e:
                print(f"⚠️  Error parsing log entry: {e}")
                continue
        
        # Sort events by timestamp
        events.sort(key=lambda x: x.get('timestamp', ''))
        
        return events
    
    def _extract_component(self, attributes: Dict) -> str:
        """Extract component/service name from log attributes"""
        # Try common field names for service/component
        component = (
            attributes.get('service') or 
            attributes.get('service_name') or 
            attributes.get('component') or
            attributes.get('source') or
            attributes.get('host', 'Unknown-Service')
        )
        return str(component)
    
    def _extract_status(self, attributes: Dict) -> str:
        """Determine status from log attributes"""
        level = attributes.get('status', '').upper()
        message = str(attributes.get('message', '')).upper()
        
        # Check for error indicators
        if level in ['ERROR', 'FATAL', 'CRITICAL']:
            return 'FAILED'
        elif 'TIMEOUT' in message or 'FAILED' in message or 'ERROR' in message:
            return 'FAILED'
        elif 'PENDING' in message or 'WAITING' in message or 'ENQUEUED' in message:
            return 'Pending'
        elif 'SUCCESS' in message or level == 'INFO':
            return 'Success'
        elif 'WARN' in level:
            return 'Warning'
        else:
            return 'In-Progress'
    
    def _extract_message(self, attributes: Dict) -> str:
        """Extract the main message from log attributes"""
        return str(attributes.get('message', 'No message available'))
    
    def analyze_errors(self, events: List[Dict]) -> List[Dict]:
        """
        Analyze events to identify errors and assign to SMEs
        
        Args:
            events: List of parsed event dictionaries
            
        Returns:
            List of issues with SME assignments
        """
        issues = []
        
        for event in events:
            status = event.get('status', '').upper()
            level = event.get('level', '').upper()
            component = event.get('component', 'Unknown')
            message = event.get('message', '')
            
            # Check for failures
            if 'FAIL' in status or level in ['ERROR', 'FATAL', 'CRITICAL']:
                issue = self._create_issue(
                    issue_type="Critical Failure",
                    component=component,
                    message=message,
                    severity="HIGH",
                    event=event
                )
                issues.append(issue)
            
            # Check for timeouts
            elif 'TIMEOUT' in message.upper():
                issue = self._create_issue(
                    issue_type="Timeout Error",
                    component=component,
                    message=message,
                    severity="HIGH",
                    event=event
                )
                issues.append(issue)
            
            # Check for MQ bottlenecks
            elif 'Message-Queue' in component or 'MQ-Server' in component:
                if 'Pending' in status or 'WAITING' in message.upper():
                    issue = self._create_issue(
                        issue_type="MQ Bottleneck",
                        component=component,
                        message=f"Message stuck in '{status}' state. {message}",
                        severity="MEDIUM",
                        event=event
                    )
                    issues.append(issue)
            
            # Check for warnings
            elif level == 'WARN':
                issue = self._create_issue(
                    issue_type="Warning",
                    component=component,
                    message=message,
                    severity="LOW",
                    event=event
                )
                issues.append(issue)
        
        return issues
    
    def _create_issue(self, issue_type: str, component: str, message: str, 
                      severity: str, event: Dict) -> Dict:
        """
        Create an issue dictionary with SME assignment
        
        Args:
            issue_type: Type of issue (e.g., "Critical Failure")
            component: Component/service name
            message: Error message
            severity: Severity level (HIGH/MEDIUM/LOW)
            event: Original event data
            
        Returns:
            Issue dictionary with SME information
        """
        # Get SME information for the component
        sme_info = self._get_sme_for_component(component)
        
        return {
            "type": issue_type,
            "component": component,
            "message": message,
            "severity": severity,
            "timestamp": event.get('timestamp', ''),
            "sme_team": sme_info['team'],
            "sme_contact": sme_info['contact'],
            "raw_log": event.get('raw_attributes', {})
        }
    
    def _get_sme_for_component(self, component: str) -> Dict:
        """
        Get SME information for a component
        
        Args:
            component: Component/service name
            
        Returns:
            Dictionary with team and contact information
        """
        # Try exact match first
        if component in self.component_sme_map:
            return self.component_sme_map[component]
        
        # Try partial match
        for key, value in self.component_sme_map.items():
            if key.lower() in component.lower() or component.lower() in key.lower():
                return value
        
        # Default fallback
        return {
            "team": "L2 Support Team",
            "contact": "l2-support@company.com"
        }
    
    def generate_sme_report(self, issues: List[Dict]) -> str:
        """
        Generate a formatted SME escalation report
        
        Args:
            issues: List of issues with SME assignments
            
        Returns:
            Formatted report string
        """
        if not issues:
            return "✅ No issues detected. All systems operating normally."
        
        report_lines = [
            "=" * 80,
            "🚨 FORENSIC ANALYSIS - SME ESCALATION REPORT",
            "=" * 80,
            ""
        ]
        
        # Group issues by severity
        high_severity = [i for i in issues if i['severity'] == 'HIGH']
        medium_severity = [i for i in issues if i['severity'] == 'MEDIUM']
        low_severity = [i for i in issues if i['severity'] == 'LOW']
        
        for severity_group, label in [(high_severity, 'HIGH PRIORITY'), 
                                       (medium_severity, 'MEDIUM PRIORITY'), 
                                       (low_severity, 'LOW PRIORITY')]:
            if severity_group:
                report_lines.append(f"\n📍 {label} ISSUES ({len(severity_group)})")
                report_lines.append("-" * 80)
                
                for idx, issue in enumerate(severity_group, 1):
                    report_lines.extend([
                        f"\n{idx}. {issue['type']}: {issue['component']}",
                        f"   Message: {issue['message'][:100]}{'...' if len(issue['message']) > 100 else ''}",
                        f"   👥 SME Team: {issue['sme_team']}",
                        f"   📧 Contact: {issue['sme_contact']}",
                        f"   🕐 Timestamp: {issue['timestamp']}"
                    ])
        
        report_lines.extend([
            "",
            "=" * 80
        ])
        
        return "\n".join(report_lines)
