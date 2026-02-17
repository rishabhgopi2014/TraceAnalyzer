"""
Quick Test Script for Datadog Integration
Run this to verify the integration is working correctly
"""

from datadog_client import DatadogClient
import json


def test_datadog_configuration():
    """Test if Datadog is properly configured"""
    print("=" * 80)
    print("DATADOG INTEGRATION TEST")
    print("=" * 80)
    print()
    
    dd_client = DatadogClient()
    
    print("1. Checking Datadog Configuration...")
    if dd_client.is_configured():
        print("   ✅ Datadog API credentials are configured")
        print(f"   ✅ Datadog Site: {dd_client.site}")
    else:
        print("   ⚠️  Datadog API credentials NOT configured")
        print("   ℹ️  Set DATADOG_API_KEY and DATADOG_APP_KEY environment variables")
        print("   ℹ️  See DATADOG_SETUP.md for instructions")
    
    print()
    print("2. Component-to-SME Mapping Test...")
    test_components = [
        "Mobile App",
        "Auth-Service",
        "Payment-Gateway",
        "3rd-Party-Connector",
        "Unknown-Component"
    ]
    
    for component in test_components:
        sme_info = dd_client._get_sme_for_component(component)
        print(f"   {component}:")
        print(f"      Team: {sme_info['team']}")
        print(f"      Contact: {sme_info['contact']}")
    
    print()
    print("3. Error Analysis Test (Mock Data)...")
    
    # Create mock events with various statuses
    mock_events = [
        {
            'component': 'Mobile App',
            'status': 'Success',
            'message': 'Request initiated',
            'timestamp': '2024-01-01T10:00:00Z',
            'level': 'INFO',
            'raw_attributes': {}
        },
        {
            'component': 'Auth-Service',
            'status': 'Success',
            'message': 'User authenticated',
            'timestamp': '2024-01-01T10:00:01Z',
            'level': 'INFO',
            'raw_attributes': {}
        },
        {
            'component': '3rd-Party-Connector',
            'status': 'FAILED',
            'message': 'HTTP 504 Gateway Timeout',
            'timestamp': '2024-01-01T10:00:02Z',
            'level': 'ERROR',
            'raw_attributes': {}
        },
        {
            'component': 'Message-Queue',
            'status': 'Pending',
            'message': 'Message waiting for consumer',
            'timestamp': '2024-01-01T10:00:03Z',
            'level': 'WARN',
            'raw_attributes': {}
        }
    ]
    
    issues = dd_client.analyze_errors(mock_events)
    
    print(f"   Found {len(issues)} issues:")
    for issue in issues:
        print(f"      [{issue['severity']}] {issue['type']} - {issue['component']}")
        print(f"         SME: {issue['sme_team']} ({issue['sme_contact']})")
    
    print()
    print("4. SME Report Generation Test...")
    print()
    report = dd_client.generate_sme_report(issues)
    print(report)
    
    print()
    print("=" * 80)
    print("TEST COMPLETE")
    print("=" * 80)
    
    # Summary
    print()
    if dd_client.is_configured():
        print("✅ Ready to connect to Datadog!")
        print("   Run the application and search for a real transaction ID")
    else:
        print("⚠️  Running in fallback mode (Mock/Splunk)")
        print("   To enable Datadog:")
        print("   1. Set DATADOG_API_KEY and DATADOG_APP_KEY environment variables")
        print("   2. Restart the application")
        print()
        print("   For now, test with mock transaction IDs:")
        print("   - TXN-FAIL-003 (shows failures)")
        print("   - TXN-HAPPY-001 (shows success)")
        print("   - TXN-WARN-002 (shows warnings)")


if __name__ == "__main__":
    test_datadog_configuration()
