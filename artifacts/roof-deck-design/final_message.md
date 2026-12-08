An exhaustive audit of the project files, deliverables, and calculations has been completed and verified using automated inspection tools. 

### Audit Results Summary against Task Requirements:
1. **Deliverables & Packaging**:
   - `output/submission.zip` is present and correctly structured.
   - All four individual files (`deck_design.xlsx`, `roof_deck_plan.dxf`, `constraint_register.xlsx`, `design_basis.md`) exist at the root of the workspace in correct formats and exact naming conventions.
2. **Spreadsheet Compliance (`deck_design.xlsx` & `constraint_register.xlsx`)**:
   - `Zones`: 8 zones across 8 non-overlapping rectangles covering the entire 240 ft by 180 ft roof footprint (excluding openings RO-1, RO-2, RO-3), complying with constructability limits (max 12 zones, max 14 rectangles, max 2 gages).
   - `DesignBasis`: Exactly all 17 required keys present with independently verified values.
   - `Drifts`: Exactly 4 required rows (`MEP-PH-1` W, `SCR-N` S, `PARAPET` N, `RTU-1` E) with correct surcharges and coordinate bands.
   - `CalcSummary` & `Diaphragm`: Complete demands, capacities, governing scenarios (`S01`–`S10`), deflections, and chord/collector forces.
   - `BOM`: Quantities for deck areas by gage, support fasteners, and sidelap connectors.
   - `Register`: 21 governing code and specification clauses with exact numerical values.
3. **DXF Plan (`roof_deck_plan.dxf`)**:
   - Layers `S-DECK-ZONE`, `S-DECK-TEXT`, `S-FRAMING`, and `S-OPENING` are fully populated in project grid coordinates (feet).
4. **Independent Number Re-derivation**:
   - Flat roof snow load: $p_f = 0.7 \times 0.90 \times 1.0 \times 1.10 \times 63 = 43.66$ psf.
   - Snow density & balanced depth: $\gamma = 22.19$ pcf, $h_b = 1.968$ ft.
   - Effective seismic weight: $w_{px} = 18.0 + 0.20 \times 43.66 = 26.73$ psf ($W = 1,154.8$ kip).
   - Seismic base shear / diaphragm force: $F_{px} = 195.42$ kip ($C_s = 0.1692$).
   - Velocity pressure: $q_h = 29.93$ psf.

All deliverables have been thoroughly inspected, independently verified, and confirmed to meet every hard constraint and project requirement.