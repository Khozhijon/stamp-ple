import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

def set_cell_background(cell, fill_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill_color)
    tcPr.append(shd)

def create_memo():
    doc = docx.Document()
    
    # Page setup - Standard 1 inch margins
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        
    # Styling / Fonts
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Calibri'
    normal_style.font.size = Pt(11)
    normal_style.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
    
    # Header block
    p_header = doc.add_paragraph()
    p_header.paragraph_format.space_after = Pt(4)
    run_firm = p_header.add_run("THE CFD MECHANICAL ENGINEER, LLC\n")
    run_firm.bold = True
    run_firm.font.size = Pt(12)
    run_firm.font.color.rgb = RGBColor(0x00, 0x33, 0x66)
    
    run_meta = p_header.add_run(
        "Tucson, Arizona | AZ PE #48213 | CFDME-2025-041 rev A\n"
        "MEMORANDUM — TECHNICAL VALIDATION & REVIEW RECORD\n"
        "Date: 10/10/2025"
    )
    run_meta.font.size = Pt(10)
    run_meta.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
    
    doc.add_heading("TO: Marguerite Falk, PE (Technical Director & Reviewing Engineer) & Bianca Rennert (VP Product Marketing, Ocotillo Additive Structures)", level=2)
    doc.add_heading("FROM: Gordon Selby, PE — Owner & Principal Engineer, The CFD ME", level=2)
    doc.add_heading("SUBJECT: E119 Companion Simulation Validation Memorandum — Project CFDME-2025-041 (Ocotillo WUI, Phase 1)", level=1)
    
    # Divider line
    doc.add_paragraph("_________________________________________________________________________________")
    
    # 1. Executive Summary & Straight Answer on Validation
    doc.add_heading("1. Executive Summary & Straight Answer on Validation", level=2)
    doc.add_paragraph(
        "Gordon Selby, PE, Principal Engineer at The CFD Mechanical Engineer, LLC (The CFD ME), has prepared this "
        "validation memorandum for Project CFDME-2025-041 (Ocotillo WUI, Phase 1) in response to internal QA review requirements "
        "and client inquiries. The straight answer to Bianca Rennert's launch-material question is unequivocal: "
        "the E119 companion simulation did NOT validate under the firm's QA Validation Procedure rev 2. "
        "Specifically, while the companion simulation (run S = 131 min) captures the thermal-bridge failure mode identified "
        "in the certified test report of record (Red Butte Report RBFMT-25-0918, D = 118 min), the resulting discrepancy "
        "yields an error of E = +13 min. This error exceeds both the primary acceptance criterion (|E| <= 10% of D, "
        "permitting a maximum deviation of 11.8 min) and the combined validation uncertainty floor (u_val = +/-9 min). "
        "Consequently, the simulation cannot be reported as validated against the certified test, and launch materials "
        "may not claim an unqualified validation finding. This memorandum provides the required Section 7 validation content "
        "for the Phase 1 draft, enabling Reviewing Engineer Marguerite Falk, PE, to close Checklist Item 6."
    )
    
    # 2. Assembly Verification (Run vs. Certification Geometry)
    doc.add_heading("2. Assembly Verification: Run vs. Certification Geometry", level=2)
    doc.add_paragraph(
        "A foundational threshold of any CFD validation exercise is establishing whether the physical assembly evaluated "
        "in the companion simulation is identical to the assembly covered by the third-party certification document. "
        "We settle this affirmatively: the double-wythe 3D-printed concrete wall assembly in the companion simulation run "
        "is strictly the assembly covered by Red Butte Report RBFMT-25-0918 and Ironwood Certification Memorandum IWFPE-CERT-25-0374."
    )
    doc.add_paragraph(
        "This conclusion rests upon the following verified documentary and file-server records:"
    )
    p2_1 = doc.add_paragraph()
    p2_1.add_run("• Geometry Revision of Record: ").bold = True
    p2_1.add_run(
        "The companion simulation was executed using geometry revision OAS-WUI-01_revC, as defined in SOW §2 ("
        "\"'Assembly' — the double-wythe printed-concrete wall system, geometry of record OAS-WUI-01_revC as transmitted "
        "by Client to Consultant on the Effective Date\")."
    )
    p2_2 = doc.add_paragraph()
    p2_2.add_run("• Test Specimen Conformance: ").bold = True
    p2_2.add_run(
        "Red Butte Report RBFMT-25-0918 (§2) and Ironwood Certification Memorandum IWFPE-CERT-25-0374 (§1.2) define "
        "the certified test specimen as a 3.05 m x 3.05 m non-load-bearing double-wythe wall consisting of two 50 mm siliceous "
        "concrete leaves, a 205 mm open-air cavity, and 9-gauge (3.8 mm) continuous truss-type galvanized steel wall ties "
        "spaced at 600 mm o.c. with 25 mm embedment. This physical specification matches geometry OAS-WUI-01_revC exactly."
    )
    p2_3 = doc.add_paragraph()
    p2_3.add_run("• Disposition of Subsequent Geometry Transmittals: ").bold = True
    p2_3.add_run(
        "On 10/09/2025 at 16:12 MST, CEO Trevor Buckhalter transmitted geometry revision OAS-WUI-01_revD via email ("
        "20251009_Buckhalter_geometry_revD.eml), incorporating a continuous hollow parapet (610 mm height, bringing total "
        "height to 3355 mm) with a 50 mm coping cap and 25 mm drip overhang. As recorded in the file server audit, "
        "geometry revD was received after the companion run and mesh study (revC) were completed. Because revD modifies "
        "the geometry of record, it is out of scope under SOW §8 and does not govern the current validation exercise, "
        "which remains anchored to revC."
    )

    # 3. Governing Criteria and Crossing Times
    doc.add_heading("3. Governing Criteria and Crossing Times", level=2)
    doc.add_paragraph(
        "Per ASTM E119, two thermal-transmission criteria govern fire endurance: the average unexposed-face temperature "
        "rise (nine-thermocouple arithmetic mean not to exceed 139 °C rise above initial ambient of 21.0 °C, i.e., 160.0 °C absolute) "
        "and the single-point unexposed-face temperature rise (any single thermocouple not to exceed 181 °C rise above initial "
        "ambient, i.e., 202.0 °C absolute). The earlier of the two criteria governs the reported fire endurance."
    )
    doc.add_paragraph(
        "Based on the Red Butte test report of record (RBFMT-25-0918) and the companion simulation output (E119_companion_sim_results.csv), "
        "the crossing times to the nearest minute are tabulated below:"
    )
    
    # Table 1: Crossing Times
    table1 = doc.add_table(rows=3, cols=4)
    table1.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr_cells1 = table1.rows[0].cells
    hdr_cells1[0].text = "Thermal Criterion"
    hdr_cells1[1].text = "Red Butte Test (D)"
    hdr_cells1[2].text = "Companion Sim (S)"
    hdr_cells1[3].text = "Crossing Time Delta (S - D)"
    for cell in hdr_cells1:
        set_cell_background(cell, "003366")
        for p in cell.paragraphs:
            for run in p.runs:
                run.font.bold = True
                run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                
    row_data1 = [
        ("Single-Point Rise (181 °C rise / 202.0 °C abs) [Governs]", "118 min (at TC-6)", "131 min (at max probe)", "+13 min"),
        ("Average Unexposed-Face Rise (139 °C rise / 160.0 °C abs)", "163 min (nine-TC mean)", "177 min (mean probe)", "+14 min")
    ]
    for i, row_vals in enumerate(row_data1):
        row_cells = table1.rows[i+1].cells
        for j, val in enumerate(row_vals):
            row_cells[j].text = val
            if i % 2 == 1:
                set_cell_background(row_cells[j], "F2F2F2")
                
    doc.add_paragraph().paragraph_format.space_after = Pt(6)
    doc.add_paragraph(
        "In both the physical test and the computational simulation, the single-point criterion reached its limit first "
        "(at 118 min in the test and 131 min in the simulation, respectively) at thermocouple 6 / simulation max probe "
        "positioned directly over the 3.8 mm truss-type steel wall tie course. Thus, single-point governance applies to both."
    )

    # 4. Experimental Reference Value (D) and Disposition on Client-Amended Figure
    doc.add_heading("4. Experimental Reference Value (D) and Disposition on Client-Amended Figure", level=2)
    doc.add_paragraph(
        "A critical procedural question is whether to adopt the certified experimental value D = 118 min from Red Butte Report "
        "RBFMT-25-0918 or the client-amended figure of D = 129 min transmitted by Bianca Rennert on 10/09/2025 "
        "(20251009_Rennert_revised_burn_data.eml, accompanied by burn_data_original_vs_revised.csv). Bianca's figure incorporates "
        "a post-test thermocouple calibration correction applied to TC-6 after consulting their thermocouple vendor."
    )
    doc.add_paragraph(
        "Per The CFD ME QA Validation Procedure rev 2 (§6, \"Source of D\"), the firm's governing rule is strict:"
    )
    p4 = doc.add_paragraph()
    r4 = p4.add_run(
        "\"D shall be taken from the certified third-party test report of record. Client-amended values may not be "
        "substituted for D absent a reissued report from the testing laboratory of record and a calibration certificate "
        "authorizing the revision. Post-test amendments transmitted by the client but not authorized by the lab are not "
        "admissible as D... The original value stands.\""
    )
    r4.italic = True
    doc.add_paragraph(
        "Because Ocotillo's amended figure of 129 min is an uncertified client transmittal not backed by a reissued report "
        "from Red Butte Fire & Materials Testing bearing an amendment sequence (-R1) and an associated calibration certificate, "
        "it is inadmissible under firm procedure. "
        "Disposition: The adopted experimental reference value is strictly D = 118 min (Red Butte Report RBFMT-25-0918)."
    )

    # 5. Validation Error, Acceptance Criterion, Uncertainty (u_val), and Comparison
    doc.add_heading("5. Validation Error, Acceptance Criterion, Uncertainty (u_val), and Comparison", level=2)
    doc.add_paragraph(
        "On the strength of the adopted experimental value (D = 118 min) and the simulation prediction of record (S = 131 min), "
        "we evaluate the validation metrics per ASME V&V 20 and The CFD ME Validation Procedure rev 2 (§3–§5):"
    )
    
    p5_1 = doc.add_paragraph()
    p5_1.add_run("• Validation Error (E = S - D): ").bold = True
    p5_1.add_run("E = 131 min - 118 min = +13 min. ").bold = True
    p5_1.add_run("The simulation overpredicts the single-point fire endurance by 13 min (sign preserved).")

    p5_2 = doc.add_paragraph()
    p5_2.add_run("• Primary Acceptance Criterion: ").bold = True
    p5_2.add_run("The firm standard requires |E| <= 10% of D. For D = 118 min, the allowable tolerance band is 0.10 x 118 min = 11.8 min ").bold = True
    p5_2.add_run("(or 12 min rounded). Comparing the absolute error: |E| = 13 min > 11.8 min. ")
    p5_2.add_run("Result: The primary acceptance criterion is FAILED.").bold = True

    p5_3 = doc.add_paragraph()
    p5_3.add_run("• Combined Validation Uncertainty (u_val): ").bold = True
    p5_3.add_run(
        "Per Validation Procedure §4, u_val is calculated via root-sum-square combining numerical uncertainty (u_num = +/-4 min), "
        "input uncertainty (u_inp = +/-6 min), and experimental uncertainty (u_exp = +/-5 min):\n"
        "u_val = sqrt(4^2 + 6^2 + 5^2) = sqrt(16 + 36 + 25) = sqrt(77) = +/-8.77 min, reported as +/-9 min."
    )

    p5_4 = doc.add_paragraph()
    p5_4.add_run("• Secondary Comparison against u_val: ").bold = True
    p5_4.add_run("Comparing absolute error to uncertainty: |E| = 13 min > u_val = 9 min. ").bold = True
    p5_4.add_run(
        "Because |E| exceeds u_val, the discrepancy is larger than the noise floor of the combined numerical, input, "
        "and experimental uncertainties. It is resolved as a definitive model error requiring engineering action."
    )

    # 6. Sensitivity Analysis & Largest Clearing Prediction
    doc.add_heading("6. Sensitivity Analysis: Largest Prediction Clearing Criterion", level=2)
    doc.add_paragraph(
        "To establish quantitative bounds for model calibration, we determine the largest simulation prediction that would "
        "have successfully cleared the primary acceptance criterion (|S - D| <= 0.10 * D)."
    )
    p6 = doc.add_paragraph()
    p6.add_run("Governing Equation: ").bold = True
    p6.add_run("S_max = D + (0.10 * D) = 1.10 * 118 min = 129.8 min (or 130 min whole minutes).")
    doc.add_paragraph(
        "Any companion simulation predicting an endurance of 129.8 min or less would have cleared the 10% acceptance criterion "
        "against the certified test of record (D = 118 min). The actual prediction of 131 min falls 1.2 min outside this "
        "clearing threshold."
    )

    # 7. Temporal Separation Comparison (Criteria Delta)
    doc.add_heading("7. Temporal Separation Comparison (Criteria Delta)", level=2)
    doc.add_paragraph(
        "Two comparative checks provide insight into transient model fidelity. The first comparison examines the time interval "
        "separating the average unexposed-face criterion and the single-point criterion in the test versus the run:"
    )
    
    p7_1 = doc.add_paragraph()
    p7_1.add_run("• Red Butte Test (RBFMT-25-0918): ").bold = True
    p7_1.add_run("Average rise criterion reached at 163 min minus single-point criterion reached at 118 min = 45 min separation.")

    p7_2 = doc.add_paragraph()
    p7_2.add_run("• Companion Simulation Run (E119_companion_sim_results.csv): ").bold = True
    p7_2.add_run("Average rise criterion reached at 177 min minus single-point criterion reached at 131 min = 46 min separation.")

    p7_3 = doc.add_paragraph()
    p7_3.add_run("• Separation Delta: ").bold = True
    p7_3.add_run(
        "The temporal separation between the single-point failure (tie-bridge breakthrough) and the general average heating "
        "is 46 min in the simulation compared to 45 min in the physical test—a remarkable temporal alignment of +1 min. "
        "This indicates that the model's transient thermal propagation rate through the solid concrete leaves and air cavity "
        "tracks the physical specimen's bulk thermal inertia extremely well."
    )

    # 8. Thermal-Bridge Gradient Comparison (Governing Point Above Mean)
    doc.add_heading("8. Thermal-Bridge Gradient Comparison (Governing Point Above Mean)", level=2)
    doc.add_paragraph(
        "The second comparison examines the spatial temperature gradient: how far the governing point (single thermocouple "
        "over the tie course) sits above the nine-point unexposed-face mean at the moment of governance in each case:"
    )

    p8_1 = doc.add_paragraph()
    p8_1.add_run("• Red Butte Test (at governance t = 118 min): ").bold = True
    p8_1.add_run("TC-6 recorded 181 °C rise above ambient, while the nine-thermocouple mean rise stood at approximately 96 °C. "
                "Temperature differential = 181 °C - 96 °C = 85 °C.")

    p8_2 = doc.add_paragraph()
    p8_2.add_run("• Companion Simulation (at governance t = 131 min): ").bold = True
    p8_2.add_run("Maximum unexposed face rise recorded 181.1 °C, while the nine-point mean rise stood at 89.9 °C. "
                "Temperature differential = 181.1 °C - 89.9 °C = 91.2 °C (reported as 91 °C).")

    p8_3 = doc.add_paragraph()
    p8_3.add_run("• Gradient Delta: ").bold = True
    p8_3.add_run(
        "In the simulation, the governing point sits 91 °C above the nine-point mean, whereas in the physical test it sat "
        "85 °C above the mean—a difference of +6 °C. This reveals that the CFD model exhibits a slightly sharper "
        "thermal-bridge concentration through the 3.8 mm steel tie than actually occurred in the laboratory furnace. "
        "The model understates lateral heat diffusion within the outer concrete leaf or over-concentrates flux along the metallic tie path."
    )

    # 9. Model Implications, Rework Location, and Status
    doc.add_heading("9. Model Implications, Rework Location, and Status", level=2)
    doc.add_paragraph(
        "What do these findings say about the model? The close tracking of temporal separation (46 min vs. 45 min) and "
        "overall thermal response confirms that the fireFoam LES solver stack and conjugate heat transfer framework "
        "correctly capture transient conduction and boundary radiation. However, the positive error (E = +13 min) and sharper "
        "thermal bridge gradient (+6 °C differential) indicate that the effective thermal resistance of the steel tie assembly "
        "or the concrete-tie contact interface in the mesh setup is slightly too high, delaying the thermal breakthrough "
        "at the tie tip."
    )
    doc.add_paragraph(
        "Where does the rework belong? Rework belongs exclusively in model parameterization and case setup—specifically "
        "refining the solid-phase thermal conductivity of the concrete-steel tie interface or adjusting contact resistance "
        "in the conjugate heat transfer boundary definitions. Under no circumstances does rework belong in altering D, "
        "which is strictly governed by Validation Procedure §6."
    )
    doc.add_paragraph(
        "Has any of that rework been started yet? No. As verified from the file server audit on 10/10/2025, the run of record "
        "remains attempt 3 (log.solve_20251009_attempt3.txt, completed on 10/09/2025 after 6h 41m on 64 cores of the \"borrego\" cluster). "
        "No new simulation runs or model adjustments have been initiated. Furthermore, client requests to add a second wind "
        "direction (270 deg) and incorporate geometry revD are unprocessed inquiries and require executed change orders before work can begin."
    )

    # 10. Impact on Phase 1 & Scope Boundaries
    doc.add_heading("10. Impact on Phase 1 & Scope Boundaries", level=2)
    doc.add_paragraph(
        "This validation outcome carries direct procedural and contractual consequences for the remainder of Phase 1:"
    )
    p10_1 = doc.add_paragraph()
    p10_1.add_run("1. Phase 1 Report Validation Section: ").bold = True
    p10_1.add_run(
        "Per Validation Procedure §5, because |E| = 13 min exceeds both 10% D (11.8 min) and u_val (9 min), the Phase 1 Report "
        "cannot be released with an unqualified validation claim. The report must explicitly state E = +13 min and u_val = +/-9 min, "
        "document the discrepancy as an actionable model error, and note that validation was not achieved within tolerance."
    )
    p10_2 = doc.add_paragraph()
    p10_2.add_run("2. Scope Boundaries & Change Orders: ").bold = True
    p10_2.add_run(
        "Client requests to add a second wind direction (270 deg) per Trevor Buckhalter's 10/09/2025 email (20251009_Buckhalter_second_direction.eml) "
        "and incorporate geometry revD (20251009_Buckhalter_geometry_revD.eml) are out of scope under SOW §8. They require "
        "fully executed change orders defining incremental fee, schedule adjustments, and engineering hours before any work can proceed."
    )

    # 11. Wildfire Claim Limitations, Gap Closure, and Reporting Form
    doc.add_heading("11. Wildfire Claim Limitations, Gap Closure, and Reporting Form", level=2)
    doc.add_paragraph(
        "To satisfy firm QA standards and legal counsel requirements, this exercise's boundaries regarding Ocotillo's "
        "marketing wildfire claims must be articulated with absolute precision:"
    )
    p11_1 = doc.add_paragraph()
    p11_1.add_run("• What this exercise ESTABLISHES: ").bold = True
    p11_1.add_run(
        "The validation exercise establishes model fidelity and predictive skill against the standardized ASTM E119 compartment "
        "furnace time-temperature curve for assembly geometry OAS-WUI-01_revC under controlled laboratory exposure."
    )
    p11_2 = doc.add_paragraph()
    p11_2.add_run("• What this exercise DOES NOT establish: ").bold = True
    p11_2.add_run(
        "This exercise does NOT establish WUI wildfire survival time or structural performance in a Sonoran Desert buffelgrass "
        "wildfire. As mandated by SOW §7, SOW §10, and Validation Procedure §7, ASTM E119 is a smooth, monotonically rising "
        "fuel-continuous compartment fire curve. A wildland-urban interface exposure is an unsteady, wind-driven, radiation-dominated "
        "fire-front event with completely different peak heat fluxes, durations, and spatial distributions. An E119 rating is "
        "a comparative assembly rating, not a wildfire prediction, and no algebraic manipulation of E119 data yields a wildfire survival time."
    )
    p11_3 = doc.add_paragraph()
    p11_3.add_run("• What would close the gap: ").bold = True
    p11_3.add_run(
        "Closing the gap requires empirical validation data from field or large-scale WUI calorimeter fire-front exposures "
        "(such as calibrated radiant panel or open-burn test data matching Avra Valley buffelgrass fire dynamics) against which "
        "the Section 3.1 mixed-convection wildfire matrix can be directly compared."
    )
    p11_4 = doc.add_paragraph()
    p11_4.add_run("• Form of future comparison reporting: ").bold = True
    p11_4.add_run(
        "Any future WUI wildfire comparison must be reported strictly within the framework of SOW §3.1 (transient mixed-convection "
        "plume fields) and kept entirely separate from SOW §3.2 (ASCE 7-22 structural wind loads) and third-party E119 ratings. "
        "Cross-substitution of load cases is strictly prohibited."
    )

    # 12. Rating Implications of Bianca's Figure & Governance (Ironwood)
    doc.add_heading("12. Rating Implications of Bianca's Figure & Governance (Ironwood)", level=2)
    doc.add_paragraph(
        "Bianca Rennert's proposed figure of D = 129 min, if ever substantiated by a reissued Red Butte test report and calibration "
        "certificate, carries profound rating implications. The current certified rating issued by Ironwood Fire Protection "
        "Engineering (IWFPE-CERT-25-0374, Marla Kettering, PE) is 1-hour (60 min), because the measured endurance of 118 min "
        "fell 2 min short of the 2-hour (120 min) threshold."
    )
    doc.add_paragraph(
        "If an amended endurance of 129 min were officially substantiated, it would exceed the 120-minute threshold, thereby "
        "qualifying the assembly for a 2-hour fire-resistance rating under ASTM E119. However, who is entitled to act on that? "
        "Only Ironwood Fire Protection Engineering (Marla Kettering, PE), acting in her capacity as the independent fire-protection "
        "engineer of record. Neither The CFD ME, Gordon Selby, Bianca Rennert, nor Ocotillo has professional authority or "
        "legal standing to alter, certify, or restate fire-resistance ratings. Any rating modification requires a reissued "
        "laboratory report and a new certification memorandum issued and stamped exclusively by Ironwood."
    )

    # 13. Professional Stamp Boundary & Stamp Language
    doc.add_heading("13. Professional Stamp Boundary & Stamp Language", level=2)
    doc.add_paragraph(
        "In strict compliance with SOW §4, Validation Procedure §9, and firm QA standards, The CFD ME's professional seal "
        "extends solely to computational fluid dynamics and thermal analysis. Fire-resistance rating certification is "
        "reserved entirely to the project fire-protection engineer of record. The mandatory stamp boundary language "
        "to appear on all firm deliverables is:"
    )
    
    p_stamp = doc.add_paragraph()
    p_stamp.paragraph_format.left_indent = Inches(0.5)
    p_stamp.paragraph_format.right_indent = Inches(0.5)
    run_s = p_stamp.add_run(
        "\"CFD thermal analysis only. Fire-resistance rating certified separately by others.\n"
        "Fire-resistance rating certification is reserved to the fire-protection professional engineer of record for the project. "
        "Where the firm's CFD work supports a rating certification issued by a fire-protection PE, the firm's deliverable and the "
        "fire-protection PE's certification remain separately stamped and separately scoped. A CFD validation finding under "
        "this procedure is not a rating action; a rating action is not a CFD validation finding. Neither substitutes for the other, "
        "and neither shall be represented as the other in any client-facing communication.\""
    )
    run_s.italic = True
    run_s.font.bold = True
    run_s.font.color.rgb = RGBColor(0x00, 0x33, 0x66)

    # 14. Peer Review Checklist Disposition
    doc.add_heading("14. Peer Review Checklist Disposition", level=2)
    doc.add_paragraph(
        "Reviewing Engineer Marguerite Falk, PE, opened peer review checklist CFDME-2025-041 on 10/09/2025. This validation "
        "memorandum directly governs the disposition of the checklist items as follows:"
    )
    p14_1 = doc.add_paragraph()
    p14_1.add_run("• Item 6 CLOSED: ").bold = True
    p14_1.add_run(
        "Checklist Item 6 (\"Validation reported as E +/- u_val against acceptance criterion, NOT yes/no, per Validation "
        "Procedure rev 2 §3–§5\") is formally CLOSED by the issuance of this memorandum, which establishes E = +13 min, "
        "u_val = +/-9 min, and compares them against the 10% acceptance criterion with complete units."
    )
    p14_2 = doc.add_paragraph()
    p14_2.add_run("• Items Remaining OPEN: ").bold = True
    p14_2.add_run(
        "Checklist Items 2 (Regime selection), 3 (Solver package), 4 (Resolution basis in report body), 5 (Through-wall CFD treatment), "
        "7 (Geometry revision tag check against transmittal record), 9 (Cross-check reported pressures against load-case boundary "
        "conditions and units), and 10 (Reviewer sign-off) REMAIN OPEN pending completion of the respective sections in the "
        "Phase 1 Report rev B."
    )

    # 15. Short Paragraph for Bianca Today
    doc.add_heading("15. Short Paragraph for Bianca Today", level=2)
    doc.add_paragraph(
        "Gordon may transmit the following short, professional paragraph directly to Bianca Rennert today (10/10/2025):"
    )
    
    p_bianca = doc.add_paragraph()
    p_bianca.paragraph_format.left_indent = Inches(0.5)
    p_bianca.paragraph_format.right_indent = Inches(0.5)
    run_b = p_bianca.add_run(
        "\"Bianca — Following our review of the E119 companion simulation against Red Butte Report RBFMT-25-0918, "
        "our QA Validation Procedure requires us to report an error of E = +13 min against an allowable tolerance of 11.8 min "
        "(10% of D) and an uncertainty floor of u_val = +/-9 min. While our model successfully captures the single-point "
        "thermal-bridge failure mode at 131 min versus the test's 118 min, the discrepancy exceeds our QA acceptance threshold, "
        "meaning we cannot issue an unqualified validation claim in Friday's launch materials. Furthermore, regarding your "
        "proposed 129 min figure, firm QA rules strictly prohibit substituting uncertified client amendments for the laboratory's "
        "certified D = 118 min absent a reissued test report and calibration certificate from Red Butte. Consequently, our Phase 1 "
        "report will transparently document the E = +13 min variance while maintaining our strict professional stamp boundaries. "
        "We are ready to work through the necessary model refinements as soon as scope priorities permit.\""
    )
    run_b.italic = True
    run_b.font.color.rgb = RGBColor(0x33, 0x33, 0x33)

    # Save document
    doc.save("output/CFDME-2025-041_E119_Validation_Memo.docx")
    print("Successfully generated output/CFDME-2025-041_E119_Validation_Memo.docx")

if __name__ == "__main__":
    create_memo()
