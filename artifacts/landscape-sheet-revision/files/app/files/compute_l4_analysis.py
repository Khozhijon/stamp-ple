# Script: compute_l4_analysis.py
# Author: Max Braddock, Project Manager, Sundial Engineering & Survey
# Purpose: Calculate L-4 street tree counts, water budget adjustments, and schedule check for Desert Sage Ranch Phase 3.

# Street Frontage Data (Source: Sheet L-2 Streetscape Frontage Summary / Tab 2 & Tab 4 Resubmittal Tracker)
windmill_lf = 2560.0 # feet
collector_lf = 1180.0 # feet
rainbow_lf = 420.0 # feet
total_frontage_lf = windmill_lf + collector_lf + rainbow_lf
print(f"Total Street Frontage: {total_frontage_lf} lf")

# Tree requirement per Title 30 ch. 30.64 (1 tree per 20 lf)
tree_interval_lf = 20.0
required_street_trees = total_frontage_lf / tree_interval_lf
current_street_trees = 58.0
additional_trees_needed = required_street_trees - current_street_trees

print(f"Required Street Trees (L-4): {required_street_trees}")
print(f"Currently Shown Street Trees: {current_street_trees}")
print(f"Additional Trees Needed: {additional_trees_needed}")

# Water Budget Impact (Source: DSR_Ph3_Water_Budget.xlsx)
gallons_per_tree_yr = 2000.0
current_total_trees = 74.0 # 58 street + 6 entry (PIE) + 10 park (ULP)
revised_total_trees = required_street_trees + 6.0 + 10.0 # 208 + 6 + 10 = 224

current_tree_water_gal = current_total_trees * gallons_per_tree_yr
revised_tree_water_gal = revised_total_trees * gallons_per_tree_yr

gallons_per_acre_ft = 325851.4
current_tree_water_acft = current_tree_water_gal / gallons_per_acre_ft
revised_tree_water_acft = revised_tree_water_gal / gallons_per_acre_ft

hz1_turf_acft = 2.32 # Common-area park turf (18,400 sf)
hz2_drip_acft = 0.51 # Common-area drip planting

current_total_water_acft = hz1_turf_acft + hz2_drip_acft + current_tree_water_acft
revised_total_water_acft = hz1_turf_acft + hz2_drip_acft + revised_tree_water_acft

print(f"Current Tree Water: {current_tree_water_acft:.2f} ac-ft/yr ({current_tree_water_gal:,.0f} gal/yr)")
print(f"Revised Tree Water: {revised_tree_water_acft:.2f} ac-ft/yr ({revised_tree_water_gal:,.0f} gal/yr)")
print(f"Current Total Applied Water: {current_total_water_acft:.2f} ac-ft/yr")
print(f"Revised Total Applied Water: {revised_total_water_acft:.2f} ac-ft/yr")
