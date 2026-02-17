import os
import subprocess
import time

def run_test(txn_id, description):
    print(f"\n{'='*60}")
    print(f"TEST CASE: {description}")
    print(f"Transaction ID: {txn_id}")
    print(f"{'='*60}")
    
    # Run the trace processor
    subprocess.run(["python", "trace_processor.py", txn_id], check=True)
    
    # Rename the output to save previous runs
    if os.path.exists("output_map.png"):
        new_name = f"output_map_{txn_id}.png"
        if os.path.exists(new_name):
            os.remove(new_name)
        os.rename("output_map.png", new_name)
        print(f"✅ Generated Visualization: {new_name}")
    elif os.path.exists("output_map.dot"):
        new_name = f"output_map_{txn_id}.dot"
        if os.path.exists(new_name):
            os.remove(new_name)
        os.rename("output_map.dot", new_name)
        print(f"✅ Generated DOT File: {new_name}")

if __name__ == "__main__":
    print("🚦 STARTING TRAFFIC LIGHT VISUALIZATION TESTS 🚦")
    
    # 1. GREEN LIGHT SCENARIO
    run_test("TXN-HAPPY-001", "Full Success Path (All Green)")
    
    # 2. YELLOW LIGHT SCENARIO
    run_test("TXN-WARN-002", "Pending/Warning State (Yellow)")
    
    # 3. RED LIGHT SCENARIO
    run_test("TXN-FAIL-003", "Critical Failure Block (Red & Gray)")
    
    print("\n✅ All tests completed.")
