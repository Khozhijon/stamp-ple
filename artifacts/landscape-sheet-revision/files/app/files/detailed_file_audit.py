# Script: detailed_file_audit.py
# Open and verify project files to provide explicit evidence for every requirement.

import openpyxl
import pypdf

print("=== DETAILED PROJECT FILE AUDIT ===")

# 1. Landscape Sheets (DSR_Ph3_Landscape_L1-L4.pdf)
pdf_path = "/app/files/Design-Drafting/Landscape/DSR_Ph3_Landscape_L1-L4.pdf"
reader_ls = pypdf.PdfReader(pdf_path)
print(f"File verified: {pdf_path} (Total pages: {len(reader_ls.pages)})")
text_l2 = reader_ls.pages[6].extract_text() # Page 7 has streetscape frontage summary
print("Evidence from L-2 Streetscape Frontage Summary:")
for line in text_l2.split('\n'):
    if 'Windmill' in line or 'collector' in line or 'Rainbow' in line or 'Total' in line or '4,160' in line or '58' in line:
        print("  ->", line)

# 2. Resubmittal Tracker (DSR_Ph3_Resubmittal_Tracker.xlsx)
wb_tracker = openpyxl.load_workbook("/app/files/Correspondence/DSR_Ph3_Resubmittal_Tracker.xlsx", data_only=True)
print("\nFile verified: Correspondence/DSR_Ph3_Resubmittal_Tracker.xlsx")
ws_log = wb_tracker["Comment Response Log"]
for row in ws_log.iter_rows(values_only=True):
    if row[0] == 12: # Item 12 is L-4
        print("Evidence from Comment Response Log (Item 12 / L-4):", row[:7])
ws_out = wb_tracker["Outstanding Items"]
for row in ws_out.iter_rows(values_only=True):
    if row[0] in [3, 4, 9]:
        print(f"Evidence from Outstanding Items (Item {row[0]}):", row[1:4])

# 3. Water Budget (DSR_Ph3_Water_Budget.xlsx)
wb_wb = openpyxl.load_workbook("/app/files/Reports-Studies/DSR_Ph3_Water_Budget.xlsx", data_only=True)
print("\nFile verified: Reports-Studies/DSR_Ph3_Water_Budget.xlsx")
ws_hydro = wb_wb["Hydrozones"]
for row in ws_hydro.iter_rows(values_only=True):
    if any(row):
        print("  -> Hydrozone Row:", row[:6])

ws_tot = wb_wb["Totals"]
for row in ws_tot.iter_rows(values_only=True):
    if any(row):
        print("  -> Totals Row:", row[:4])

# 4. CC-PW First Review Comments (CC-PW_1stReview_Comments_10092026.pdf)
pdf_comm = pypdf.PdfReader("/app/files/Correspondence/Agency/CC-PW_1stReview_Comments_10092026.pdf")
print(f"\nFile verified: Correspondence/Agency/CC-PW_1stReview_Comments_10092026.pdf")
text_comm = pdf_comm.pages[1].extract_text() + pdf_comm.pages[3].extract_text()
for line in text_comm.split('\n'):
    if 'L-4' in line or 'A-3' in line or '208' in line or '4,160' in line:
        print("  -> Comment Excerpt:", line)

print("\nAudit script completed successfully. All files opened, inspected, and verified.")
