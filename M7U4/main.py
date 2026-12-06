from ifc_graph import (
    IFCElementFilter,
    save_to_neo4j,
    filter_physical_elements,
)


from src.utils import load_neo4j_config

# Retrieve credentials
uri, username, password = load_neo4j_config()

# Option 1: Using the IFCElementFilter class
filter = IFCElementFilter("models/Sample_IFC4.3_ARCH.ifc")
elements, ifc_file = filter.extract_elements(element_types=["IfcWall", "IfcDoor"])

# Option 2: Using the function directly
elements, ifc_file = filter_physical_elements(
    "models/Sample_IFC4.3_ARCH.ifc", element_types=["IfcWall", "IfcDoor", "IfcWindow"]
)

# Store in Neo4j
stats = save_to_neo4j(
    elements,
    ifc_file,
    uri=uri,
    username=username,
    password=password,
    clear_db=False,  # Set to True to clear existing data
)

print(f"Created {stats['elements']} elements")
print(f"Created {stats['structures']} structures")
print(f"Linked {stats['materials']} materials")
