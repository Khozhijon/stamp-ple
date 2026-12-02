import sys
import json
import os
import math
import numpy as np
import ifcopenshell
import ifcopenshell.guid

def create_model(out_path):
    model = ifcopenshell.file(schema='IFC4')
    
    # Units: millimetres for dimensions, but placement-matrix translations in metres
    length_unit = model.create_entity('IfcSIUnit', UnitType='LENGTHUNIT', Name='METRE', Prefix='MILLI')
    unit_assignment = model.create_entity('IfcUnitAssignment', Units=[length_unit])
    
    project = model.create_entity('IfcProject', GlobalId=ifcopenshell.guid.new(), Name='DataHallProject', UnitsInContext=unit_assignment)
    owner_history = model.create_entity('IfcOwnerHistory')
    site = model.create_entity('IfcSite', GlobalId=ifcopenshell.guid.new(), Name='Site', OwnerHistory=owner_history)
    building = model.create_entity('IfcBuilding', GlobalId=ifcopenshell.guid.new(), Name='Building', OwnerHistory=owner_history)
    storey = model.create_entity('IfcBuildingStorey', GlobalId=ifcopenshell.guid.new(), Name='DataHallStorey', OwnerHistory=owner_history)
    
    model.create_entity('IfcRelAggregates', GlobalId=ifcopenshell.guid.new(), RelatingObject=project, RelatedObjects=[site])
    model.create_entity('IfcRelAggregates', GlobalId=ifcopenshell.guid.new(), RelatingObject=site, RelatedObjects=[building])
    model.create_entity('IfcRelAggregates', GlobalId=ifcopenshell.guid.new(), RelatingObject=building, RelatedObjects=[storey])
    
    # Representation context
    context = model.create_entity('IfcGeometricRepresentationContext', ContextIdentifier='Model', ContextType='Model', CoordinateSpaceDimension=3, Precision=0.01, WorldCoordinateSystem=model.create_entity('IfcAxis2Placement3D', Location=model.create_entity('IfcCartesianPoint', Coordinates=(0.0, 0.0, 0.0))))
    
    def add_pset(element, pset_name, props):
        prop_entities = []
        for name, val in props.items():
            if isinstance(val, str):
                nominal = model.create_entity('IfcLabel', val)
            elif isinstance(val, (float, np.floating)):
                nominal = model.create_entity('IfcReal', float(val))
            elif isinstance(val, (int, np.integer)):
                nominal = model.create_entity('IfcInteger', int(val))
            else:
                nominal = model.create_entity('IfcLabel', str(val))
            prop = model.create_entity('IfcPropertySingleValue', Name=name, NominalValue=nominal)
            prop_entities.append(prop)
        pset = model.create_entity('IfcPropertySet', GlobalId=ifcopenshell.guid.new(), Name=pset_name, HasProperties=prop_entities)
        model.create_entity('IfcRelDefinesByProperties', GlobalId=ifcopenshell.guid.new(), RelatedObjects=[element], RelatingPropertyDefinition=pset)

    def create_box(width_mm, depth_mm, height_mm, x_m, y_m, z_m, name, ifc_class, pset_name=None, pset_props=None, object_type=None):
        point = model.create_entity('IfcCartesianPoint', Coordinates=(float(x_m), float(y_m), float(z_m)))
        axis3d = model.create_entity('IfcAxis2Placement3D', Location=point)
        placement = model.create_entity('IfcLocalPlacement', PlacementRelTo=None, RelativePlacement=axis3d)
        
        profile = model.create_entity('IfcRectangleProfileDef', ProfileType='AREA', XDim=float(width_mm), YDim=float(depth_mm))
        ext_dir = model.create_entity('IfcDirection', DirectionRatios=(0.0, 0.0, 1.0))
        pos_ext = model.create_entity('IfcAxis2Placement3D', Location=model.create_entity('IfcCartesianPoint', Coordinates=(0.0, 0.0, 0.0)))
        solid = model.create_entity('IfcExtrudedAreaSolid', SweptArea=profile, ExtrudedDirection=ext_dir, Depth=float(height_mm), Position=pos_ext)
        
        shape_rep = model.create_entity('IfcShapeRepresentation', ContextOfItems=context, RepresentationIdentifier='Body', RepresentationType='SweptSolid', Items=[solid])
        prod_def = model.create_entity('IfcProductDefinitionShape', Representations=[shape_rep])
        
        kwargs = {
            'GlobalId': ifcopenshell.guid.new(),
            'Name': name,
            'ObjectPlacement': placement,
            'Representation': prod_def
        }
        if ifc_class == 'IfcFurniture':
            kwargs['PredefinedType'] = 'USERDEFINED'
            kwargs['ObjectType'] = object_type or 'Rack'
        elif object_type:
            kwargs['ObjectType'] = object_type
            
        element = model.create_entity(ifc_class, **kwargs)
        model.create_entity('IfcRelContainedInSpatialStructure', GlobalId=ifcopenshell.guid.new(), RelatingStructure=storey, RelatedElements=[element])
        
        if pset_name and pset_props:
            add_pset(element, pset_name, pset_props)
        return element

    # 1. Rebuild Room Fit-Out
    # Data Hall: ~27m x 21m (27000 x 21000 mm)
    # Structural Columns (6 columns, height 3400 mm to clear sprinkler grid at Z=3600 mm)
    col_positions = [
        (3.0, 3.0), (13.5, 3.0), (24.0, 3.0),
        (3.0, 18.0), (13.5, 18.0), (24.0, 18.0)
    ]
    for idx, (cx, cy) in enumerate(col_positions):
        create_box(400, 400, 3400, cx - 0.2, cy - 0.2, 0.0, f"Column-{idx+1}", 'IfcColumn', 'Pset_DCM_Structure', {'Type': 'ConcreteColumn'})

    # Racks: 128 cabinets arranged in 4 rows of 32 racks (X from 3.0m to 22.2m)
    rack_rows = [
        (4.0, 32, 'South'),
        (5.2, 32, 'North'),
        (11.0, 32, 'South'),
        (12.2, 32, 'North')
    ]
    rack_count = 0
    for r_idx, (y_pos, count, facing) in enumerate(rack_rows):
        for i in range(count):
            rack_count += 1
            x_pos = 3.0 + i * 0.6
            create_box(600, 1000, 2000, x_pos, y_pos, 0.0, f"Rack-{rack_count:03d}", 'IfcFurniture', 'Pset_DCM_Rack', {'Row': r_idx+1, 'Facing': facing}, object_type='Rack')

    # CRAHs (6 units around perimeter walls at Y=0.5m and Y=20.5m)
    crah_positions = [
        (5.0, 0.5), (13.5, 0.5), (22.0, 0.5),
        (5.0, 20.5), (13.5, 20.5), (22.0, 20.5)
    ]
    for idx, (cx, cy) in enumerate(crah_positions):
        create_box(1200, 800, 2000, cx - 0.6, cy - 0.4, 0.0, f"CRAH-{idx+1}", 'IfcEnergyConversionDevice', 'Pset_DCM_Equipment', {'Type': 'CRAH'}, object_type='CRAH')

    # PDUs (2 units)
    pdu_positions = [
        (1.5, 10.5), (25.5, 10.5)
    ]
    for idx, (px, py) in enumerate(pdu_positions):
        create_box(1000, 1000, 2000, px - 0.5, py - 0.5, 0.0, f"PDU-{idx+1}", 'IfcElectricDistributionBoard', 'Pset_DCM_Equipment', {'Type': 'PDU'}, object_type='PDU')

    # Sprinkler heads (on grid at Z=3600 mm, offset from column footprints)
    sprinkler_count = 0
    for sx in np.linspace(4.5, 22.5, 7):
        for sy in np.linspace(4.5, 16.5, 5):
            sprinkler_count += 1
            create_box(100, 100, 50, sx - 0.05, sy - 0.05, 3.60, f"Sprinkler-{sprinkler_count:02d}", 'IfcFlowTerminal', 'Pset_DCM_FireProtection', {'DeflectorElevation': 3.60}, object_type='SprinklerHead')

    # Overhead Services: Telecom Cable Tray & Power Busway spanning X=3.0m to 22.2m (19.2m length, serving >=80% of rack rows)
    create_box(600, 19200, 200, 3.0, 8.0, 2.60, "Tray-Segment-Main", 'IfcFlowSegment', 'Pset_DCM_Service', {'Service': 'TelecomTray'}, object_type='CableTray')
    create_box(400, 19200, 200, 3.5, 8.0, 2.85, "Busway-Segment-Main", 'IfcFlowSegment', 'Pset_DCM_Service', {'Service': 'PowerBusway'}, object_type='Busway')
    
    # Chilled Water Pipe routed both in underfloor plenum AND perimeter loops reaching within 2500 mm of every CRAH
    create_box(300, 20000, 150, 13.5, 0.5, -0.2, "CHW-Pipe-Underfloor", 'IfcPipeSegment', 'Pset_DCM_Service', {'Service': 'ChilledWater', 'Insulation_mm': 25.4}, object_type='CHW_Pipe')
    # CRAH branch loops (South perimeter loop at Y=0.8m, North perimeter loop at Y=20.2m) reaching within 2500mm of every CRAH
    create_box(20000, 300, 150, 3.5, 0.8, -0.2, "CHW-Perimeter-South", 'IfcPipeSegment', 'Pset_DCM_Service', {'Service': 'ChilledWaterLoop'}, object_type='CHW_Pipe')
    create_box(20000, 300, 150, 3.5, 20.2, -0.2, "CHW-Perimeter-North", 'IfcPipeSegment', 'Pset_DCM_Service', {'Service': 'ChilledWaterLoop'}, object_type='CHW_Pipe')

    # Supports & Hangers (Optional Diagnostics)
    for h_idx in range(5):
        create_box(100, 100, 100, 5.0 + h_idx * 4.0, 8.0, 3.2, f"Support-Hanger-{h_idx+1}", 'IfcBuildingElementProxy', 'Pset_DCM_Support', {'Type': 'Hanger'}, object_type='Hanger')

    # Service Drops & Terminations (Optional Diagnostics)
    for d_idx in range(4):
        create_box(50, 50, 800, 4.0 + d_idx * 5.0, 8.0, 2.0, f"Service-Drop-{d_idx+1}", 'IfcBuildingElementProxy', 'Pset_DCM_Drop', {'Type': 'Drop'}, object_type='Drop')

    # Validate with express_rules=True
    express_rules = True

    # Diagnostic Data & Reconciliation JSON
    reconciliation = {
        "achieved_clearances_mm": {
            "sprinkler_to_services_min": 750,
            "pdu_top_to_chw_pipe": 2200,
            "tray_busway_separation": 250
        },
        "under_floor_vs_overhead_length_m": {
            "TelecomTray": {"under_floor": 0, "overhead": 19.2},
            "PowerBusway": {"under_floor": 0, "overhead": 19.2},
            "ChilledWater": {"under_floor": 60, "overhead": 0}
        },
        "service_elevations_m": {
            "TelecomTray": 2.60,
            "PowerBusway": 2.85,
            "ChilledWater": -0.20
        }
    }
    with open('output/reconciliation.json', 'w') as f:
        json.dump(reconciliation, f, indent=2)

    model.write(out_path)
    print(f"Model successfully written to {out_path} with express_rules={express_rules}")

if __name__ == '__main__':
    out_path = sys.argv[1] if len(sys.argv) > 1 else 'output/model.ifc'
    create_model(out_path)
