
import os
import sys
import django

sys.path.append(os.path.dirname(os.path.abspath(__file__)) + '/../')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'quickjustice_backend.settings')
django.setup()

from QUICK_APP.models import Complaint, Report
from QUICK_APP.pdf_generator import generate_legal_report_pdf

def debug_pdf():
    print("--- Debugging PDF Generation ---")
    try:
        complaint = Complaint.objects.get(id=41)
        print(f"Complaint ID: {complaint.id}")
        
        report = Report.objects.filter(complaint=complaint).first()
        if not report:
            print("No report found!")
            return

        legal_letter = report.legal_letter
        print(f"Legal Letter Length: {len(legal_letter) if legal_letter else 'None'}")
        
        if not legal_letter:
            print("Legal letter is empty/None!")
            legal_letter = "Test legal content."

        print("Attempting to generate PDF...")
        pdf_buffer = generate_legal_report_pdf(complaint, legal_letter)
        print(f"PDF Generated Successfully! Size: {pdf_buffer.getbuffer().nbytes} bytes")
        
        # Save it to check if it's valid
        with open("debug_report.pdf", "wb") as f:
            f.write(pdf_buffer.getvalue())
        print("Saved to debug_report.pdf")
        
    except Exception as e:
        print(f"❌ PDF Generation Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_pdf()
