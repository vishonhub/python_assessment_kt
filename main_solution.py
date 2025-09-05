from file_processor import FileProcessor
from compliance_agent import ComplianceAgent
import sys
import os

def demonstrate_system():
    processor = FileProcessor()
    agent = ComplianceAgent()
    
    print("AI Document Compliance System Demo")
    print("=" * 40)
    
    sample_text = """This are a sample document that contains several grammar mistakes and issues. The sentence structure might not be optimal for readability, and there could be various problems with the writing style that needs to be addressed for better compliance with English guidelines."""
    
    print("Original text:")
    print(sample_text)
    print("\n" + "=" * 40)
    
    print("Analyzing document...")
    report = agent.analyze_document(sample_text)
    
    print(f"Compliance Report:")
    print(f"Total Issues: {report['total_issues']}")
    print(f"Grammar Issues: {report['grammar_issues']}")
    print(f"Structure Issues: {report['structure_issues']}")
    print(f"Compliance Score: {report['compliance_score']}/100")
    
    print("\nDetailed Issues:")
    for i, issue in enumerate(report['issues'][:5]):
        print(f"{i+1}. {issue['type']}: {issue['message']}")
    
    print("\n" + "=" * 40)
    print("Fixing document...")
    fixed_text = agent.fix_document(sample_text)
    
    print("Fixed text:")
    print(fixed_text)
    
    print("\n" + "=" * 40)
    print("Re-analyzing fixed document...")
    fixed_report = agent.analyze_document(fixed_text)
    print(f"New Compliance Score: {fixed_report['compliance_score']}/100")
    print(f"Remaining Issues: {fixed_report['total_issues']}")

def run_api_server():
    print("Starting API server...")
    print("Visit http://localhost:8000/docs for API documentation")
    os.system("python api_server.py")

def run_tests():
    print("Running system tests...")
    os.system("python -m pytest test_system.py -v")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] == "demo":
            demonstrate_system()
        elif sys.argv[1] == "server":
            run_api_server()
        elif sys.argv[1] == "test":
            run_tests()
        else:
            print("Usage: python main.py [demo|server|test]")
    else:
        print("Choose an option:")
        print("1. Demo system functionality")
        print("2. Start API server")
        print("3. Run tests")
        choice = input("Enter choice (1-3): ")
        
        if choice == "1":
            demonstrate_system()
        elif choice == "2":
            run_api_server()
        elif choice == "3":
            run_tests()
        else:
            print("Invalid choice")
