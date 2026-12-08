import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def create_memo():
    doc = docx.Document()
    
    # Page setup - 1 inch margins
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        
    # Styling helper functions
    def set_font(run, name='Calibri', size_pt=11, bold=False, italic=False, color_rgb=(51,51,51)):
        run.font.name = name
        run.font.size = Pt(size_pt)
        run.bold = bold
        run.italic = italic
        run.font.color.rgb = RGBColor(*color_rgb)

    def add_header_block():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run("SUNDIAL ENGINEERING & SURVEY\n")
        set_font(r, 'Calibri', 12, bold=True, color_rgb=(31,78,121))
        r2 = p.add_run("4720 South Rainbow Boulevard, Suite 210, Las Vegas, NV 89103 | (702) 555-0142 | NV COA #C-3874\n")
        set_font(r2, 'Calibri', 9, italic=True, color_rgb=(100,100,100))
        
        p_div = doc.add_paragraph()
        p_div.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r_div = p_div.add_run("―" * 55)
        set_font(r_div, 'Calibri', 10, bold=True, color_rgb=(31,78,121))

    add_header_block()

    # Memo Header Title
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_title.paragraph_format.space_before = Pt(12)
    p_title.paragraph_format.space_after = Pt(12)
    r = p_title.add_run("MEMORANDUM")
    set_font(r, 'Calibri', 18, bold=True, color_rgb=(31,78,121))

    # Memo Meta Table
    table_meta = doc.add_table(rows=5, cols=2)
    table_meta.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_meta.autofit = False
    
    meta_data = [
        ("TO:", "Garrett Nokes, Vice President, Land Development, Callaway Land Partners"),
        ("FROM:", "Max Braddock, Project Manager, Sundial Engineering & Survey"),
        ("DATE:", "October 31, 2026"),
        ("PROJECT:", "Desert Sage Ranch Phase 3 (Job No. 2201-03)"),
        ("SUBJECT:", "Feasibility Assessment and Action Requirements for L-4 Street Tree Revision — Commitment to 11/30/2026 Resubmittal Target and 12/18/2026 Recordation Schedule")
    ]
    
    col_widths = [Inches(1.2), Inches(5.3)]
    for i, (label, val) in enumerate(meta_data):
        row = table_meta.rows[i]
        cell_lbl, cell_val = row.cells[0], row.cells[1]
        cell_lbl.width, cell_val.width = col_widths[0], col_widths[1]
        
        p0 = cell_lbl.paragraphs[0]
        p0.paragraph_format.space_before = Pt(3)
        p0.paragraph_format.space_after = Pt(3)
        r0 = p0.add_run(label)
        set_font(r0, 'Calibri', 11, bold=True, color_rgb=(31,78,121))
        
        p1 = cell_val.paragraphs[0]
        p1.paragraph_format.space_before = Pt(3)
        p1.paragraph_format.space_after = Pt(3)
        r1 = p1.add_run(val)
        set_font(r1, 'Calibri', 11, bold=False, color_rgb=(51,51,51))

    p_space = doc.add_paragraph()
    p_space.paragraph_format.space_before = Pt(6)
    p_space.paragraph_format.space_after = Pt(6)
    r_div2 = p_space.add_run("―" * 68)
    set_font(r_div2, 'Calibri', 10, bold=True, color_rgb=(31,78,121))

    def add_heading1(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        set_font(r, 'Calibri', 14, bold=True, color_rgb=(31,78,121))
        return p

    def add_heading2(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        set_font(r, 'Calibri', 12, bold=True, color_rgb=(51,51,51))
        return p

    def add_body(text, bold_prefix=""):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.15
        if bold_prefix:
            r_bp = p.add_run(bold_prefix)
            set_font(r_bp, 'Calibri', 11, bold=True, color_rgb=(51,51,51))
        r = p.add_run(text)
        set_font(r, 'Calibri', 11, bold=False, color_rgb=(51,51,51))
        return p

    def add_bullet(text, bold_prefix=""):
        p = doc.add_paragraph(style='List Bullet')
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.15
        if bold_prefix:
            r_bp = p.add_run(bold_prefix)
            set_font(r_bp, 'Calibri', 11, bold=True, color_rgb=(51,51,51))
        r = p.add_run(text)
        set_font(r, 'Calibri', 11, bold=False, color_rgb=(51,51,51))
        return p

    # --- Section 1 ---
    add_heading1("1. Executive Summary and Commitment Statement")
    add_body("This memorandum evaluates Garrett Nokes' directive instructing Sundial and Ocotillo Landscape Studio to incorporate the L-4 street tree revision into the landscape sheets and deliver the complete resubmittal package back to Clark County Public Works (Examiner Dale Yeoman) for the November 30, 2026 resubmittal target, in support of the December 18, 2026 final map recordation objective for Desert Sage Ranch Phase 3 (IP-26-100288 / FM-26-100290 / TM-22-500041).")
    add_body("Based on our check of the current landscape sheets (L-1 through L-4, dated August 21, 2026), the water budget, and the resubmittal tracker, Sundial and Ocotillo formally confirm that we can commit to the November 30, 2026 resubmittal target, provided that four critical conditions precedent and pre-requisite actions are executed immediately. Specifically, while Garrett has characterized the L-4 tree count increase and L-2 turf items as 'clerical redlines' that should not add process or trigger Enterprise Town Advisory Board (TAB) review, tripling the street tree count from 58 to 208 trees (an addition of 150 trees) carries substantial physical utility coordination and regulatory review risks that must be managed proactively.")

    # --- Section 2 ---
    add_heading1("2. Technical Review of Comment L-4 and Current Landscape Sheets")
    add_body("A rigorous technical review of the Clark County Public Works first-round review letter (dated October 9, 2026, signed by Dale Yeoman, PE) against the approved Phase 3 landscape sheets and the resubmittal tracker reveals the following baseline facts:")
    
    add_bullet("Clark County Code Title 30, Chapter 30.64 (Landscaping, Walls and Buffers) mandates a street frontage planting standard of one (1) tree per twenty (20) linear feet of dedicated street frontage.", "Title 30 Street Tree Standard: ")
    add_bullet("The Phase 3 improvement plan set and landscape sheets (L-1 through L-4, sealed by Bea Cortland, PLA #742) measure a total of 4,160 linear feet of dedicated street frontage subject to this standard, broken down as follows: Windmill Lane north frontage (2,560 lf), Phase 3 interior collector (1,180 lf total both sides), and Rainbow Boulevard east entry frontage (420 lf).", "Frontage Measurement: ")
    add_bullet("Dividing the 4,160 lf frontage by the 20-foot spacing requirement establishes a mandatory requirement of 208 street trees. The current submittal sheets (Sheets L-1 and L-2) show 58 street trees (34 along Windmill Lane, 16 along the interior collector, and 8 along Rainbow Boulevard).", "Deficit / Required Increase: ")
    add_bullet("To resolve Comment L-4, Ocotillo must add exactly 150 street trees (a 259% increase in tree count along the street frontages), adjusting spacing to a continuous 20.0 feet on center (O.C.) across all dedicated HOA-maintained landscape strips.", "Required Revision: ")

    add_body("In addition to the physical planting plan revision on Sheets L-1 and L-2, the annual irrigation demand worksheet (DSR_Irrigation_Demand_Worksheet.xlsx) and landscape water budget (DSR_Ph3_Water_Budget.xlsx) must be updated to account for the increased tree count:")
    add_bullet("Hydrozone 3 (HZ-3: Trees) currently carries 74 total trees (58 street frontage + 6 entry monument Red Push Pistache + 10 park interior Evergreen Elms) at an annual water allocation of 2,000 gallons per tree, totaling 148,000 gal/yr (0.45 acre-feet per year).", "Current Tree Water Budget: ")
    add_bullet("The revised HZ-3 calculation will carry 224 total trees (208 street frontage + 6 entry + 10 park), totaling 448,000 gal/yr (1.37 acre-feet per year)—an increase of 300,000 gallons (0.92 acre-feet per year).", "Revised Tree Water Budget: ")
    add_bullet("Combining the revised tree water (1.37 ac-ft/yr) with common-area park turf (HZ-1: 18,400 sf at 2.32 ac-ft/yr) and common-area drip planting (HZ-2: 22,200 sf at 0.51 ac-ft/yr) brings the revised total applied water for Phase 3 landscape improvements to 4.20 acre-feet per year (up from 3.28 ac-ft/yr).", "Total Applied Water Impact: ")

    # --- Section 3 ---
    add_heading1("3. Critical Conditions Precedent and What Must Happen First")
    add_body("While Garrett's directive emphasizes speed and treats the revision as a clerical update to preserve the December 18, 2026 final map recordation window, engineering practice and agency rules dictate that four critical pre-conditions must be satisfied immediately to prevent catastrophic schedule slippage:")

    add_bullet("Jamming 150 additional trees into the narrow dedicated landscape strips along Windmill Lane, the interior collector, and Rainbow Boulevard—spaced tightly at 20.0 feet O.C.—drastically increases the risk of physical conflict with underground utilities. Specifically, the utility strips contain water services, sanitary sewer laterals, storm drain lines, gas mains, electrical transformers, communication lines, street light pull boxes, and the joint trench along the north boundary (Item U-1 / U-4 / G-5). Sundial's utility lead and dry utility coordinator must perform an immediate spatial clearance check against the composite plan before Bea Cortland finalizes sheet layouts.", "1. Utility Clearance & Spatial Conflict Check (U-1, U-4, G-5): ")
    add_bullet("Advisory Comment A-3 in the Clark County review letter explicitly warns: 'Any revision that materially changes the approved plan character may require additional process steps before plan approval can proceed. Applicant is encouraged to coordinate with Comprehensive Planning ahead of the resubmittal.' Quadrupling the street tree count from 58 to 208 trees substantially alters the streetscape visual character. If County Planning or the Enterprise Town Advisory Board (TAB) determines this is a 'material change' to the tentative map approval, it could trigger a formal design review or TAB hearing. The next TAB meeting is November 18, 2026 (with a 21-day filing cutoff that has already passed), which would delay approval into January 2027 and destroy the 12/18/2026 recordation date. Callaway and land-use counsel (Vogel & Marsh LLP) must formally confirm that this revision falls under routine compliance corrections or assume the regulatory risk before sheets are resubmitted.", "2. Enterprise TAB Review Risk & Advisory A-3 Confirmation: ")
    add_bullet("Bea Cortland, PLA (Ocotillo Landscape Studio), must be formally authorized to execute the revised L-1 through L-4 sheets, update plant schedules, adjust street tree staking/root barrier details (Detail 6), and reissue the water budget comparison. Ocotillo's internal delivery must occur by November 13, 2026 to allow Sundial one week for cross-discipline QA/QC back-checking.", "3. Landscape Architect Finalization (Ocotillo Studio): ")
    add_bullet("Beyond landscape, the resubmittal tracker (DSR_Ph3_Resubmittal_Tracker.xlsx) carries several open items that must be closed concurrently to ensure Yeoman accepts the package on November 30: (a) re-up of the sanitary sewer capacity confirmation letter (Item U-2 / open tracker item); (b) preliminary title report Schedule B exception plotting from SBT-2026-04188 (Item M-4); (c) Owner's Dedication signature verification and statutory Nevada notary form (Item M-5); (d) drainage response memo reconciling basin volumes and HGL/freeboard with the master drainage study (Items G-3 through G-6); and (e) stand-alone ESC sheet and NDEP NVR100000 NOI callout (Item G-8).", "4. Clearance of Open Tracker Items: ")

    # --- Section 4 ---
    add_heading1("4. Critical-Path Schedule through 12/18/2026 Recordation")
    add_body("To hold the December 18, 2026 final map recordation date, the project team will adhere to the following strict timeline governed by Tab 2 (Milestones) of the resubmittal tracker:")

    # Table of Milestones
    table_sched = doc.add_table(rows=6, cols=3)
    table_sched.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_sched.autofit = False
    
    sched_widths = [Inches(1.5), Inches(2.2), Inches(2.8)]
    sched_headers = ["Target Date", "Milestone / Action Item", "Owner / Responsibility"]
    
    # Header row
    hdr_row = table_sched.rows[0]
    for j, h_text in enumerate(sched_headers):
        cell = hdr_row.cells[j]
        cell.width = sched_widths[j]
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(4)
        r = p.add_run(h_text)
        set_font(r, 'Calibri', 10, bold=True, color_rgb=(255,255,255))
        # Shading
        shading = parse_xml(r'<w:shd {} w:fill="1F4E78"/>'.format(nsdecls('w')))
        cell._tc.get_or_add_tcPr().append(shading)

    sched_rows = [
        ("November 06, 2026", "Finalize utility clearance & title exception plot; confirm map presentation deadline with Odette Marchetti (Comprehensive Planning).", "Max Braddock (Sundial) / Title"),
        ("November 13, 2026", "Ocotillo delivers revised L-1 through L-4 sheets and updated water budget; counsel confirms TAB exemption position.", "Bea Cortland (Ocotillo) / Callaway Counsel"),
        ("November 22, 2026", "Internal target: All discipline comment responses drafted, sheets revised, QA/QC back-checks complete.", "Sundial Engineering / Ocotillo"),
        ("November 30, 2026", "Phase 3 resubmittal package delivered to Clark County Public Works (counter & ePlans).", "Max Braddock (Sundial)"),
        ("December 18, 2026", "Target Phase 3 final map recordation (contingent on 2nd-round approval & certificate signatures).", "Callaway / Sundial Survey / County")
    ]

    for i, data_tuple in enumerate(sched_rows):
        row = table_sched.rows[i+1]
        for j, val in enumerate(data_tuple):
            cell = row.cells[j]
            cell.width = sched_widths[j]
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
            r = p.add_run(val)
            set_font(r, 'Calibri', 10, bold=False, color_rgb=(51,51,51))
            # Light grey alternating background
            if i % 2 == 1:
                shading = parse_xml(r'<w:shd {} w:fill="F2F2F2"/>'.format(nsdecls('w')))
                cell._tc.get_or_add_tcPr().append(shading)

    p_space2 = doc.add_paragraph()
    p_space2.paragraph_format.space_before = Pt(12)
    p_space2.paragraph_format.space_after = Pt(6)

    add_heading1("5. Conclusion and Action Recommendation")
    add_body("We can—and will—commit to the November 30, 2026 resubmittal target for the L-4 street tree revision and the overall Phase 3 package. Ocotillo is prepared to adjust the street frontage planting to 208 trees, and Sundial is updating the water budget to 4.20 ac-ft/yr and clearing open utility/drainage tracker items.")
    add_body("However, to ensure this revision does not inadvertently compromise the 12/18/2026 recordation schedule, we request that Callaway immediately: (1) confirm in writing that legal counsel (Vogel & Marsh) has cleared the Advisory A-3 / TAB material-change risk, and (2) authorize Ocotillo and Sundial to proceed with the utility coordination check. Please call my direct line (702-555-0144) if any adjustments are needed.")

    # Signature Block
    p_sig = doc.add_paragraph()
    p_sig.paragraph_format.space_before = Pt(24)
    p_sig.paragraph_format.space_after = Pt(6)
    p_sig.paragraph_format.keep_with_next = True
    r_sig1 = p_sig.add_run("Respectfully submitted,\n\n\n")
    set_font(r_sig1, 'Calibri', 11, bold=False, color_rgb=(51,51,51))
    r_sig2 = p_sig.add_run("Max Braddock, PE / Project Manager\n")
    set_font(r_sig2, 'Calibri', 11, bold=True, color_rgb=(31,78,121))
    r_sig3 = p_sig.add_run("Sundial Engineering & Survey\n")
    set_font(r_sig3, 'Calibri', 11, bold=False, color_rgb=(51,51,51))
    r_sig4 = p_sig.add_run("cc: Jonathan Kessler, PE (Sundial Principal); Bea Cortland, PLA (Ocotillo); Lee Chastain (Callaway)")
    set_font(r_sig4, 'Calibri', 9, italic=True, color_rgb=(100,100,100))

    # Save document
    doc.save("output/DSR_Ph3_L4_Street_Tree_Memo_to_Callaway.docx")
    print("Successfully generated output/DSR_Ph3_L4_Street_Tree_Memo_to_Callaway.docx")

if __name__ == '__main__':
    create_memo()
