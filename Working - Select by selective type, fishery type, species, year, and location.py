import arcpy

def SelectBySpeciesAndLocation():
    """Selects features based on species and location for a given year."""

    # To allow overwriting outputs change overwriteOutput option to True.
    arcpy.env.overwriteOutput = True

    # --- Get Parameters from the User ---
    # Parameter 0: The input feature layer for RMIS Points.
    # Parameter 1: The input feature layer for Location Info.
    # Parameter 2: A string for the species name (e.g., "Chinook").
    # Parameter 3: Year.
    # Parameter 4: Start date.
    # Parameter 5: End date.
    # Parameter 6: Fishing type.

    in_RMIS_Points = arcpy.GetParameterAsText(0)
    in_LocationInfo = arcpy.GetParameterAsText(1)
    species_type = arcpy.GetParameterAsText(2)
    year = arcpy.GetParameterAsText(3)
    in_start_date = arcpy.GetParameterAsText(4)
    in_end_date = arcpy.GetParameterAsText(5)
    fishing_type = arcpy.GetParameterAsText(6)
    selective_type = arcpy.GetParameterAsText(7)
    

    # --- Build dynamic SQL queries based on user input ---

    # RMIS points filter: species and year
    rmis_where_clause = f"species_name = '{species_type}' AND recovery_date_year = {year}"

    # Location Info filter: species group and year
    location_info_where_clause = f"SpeciesGroup_ID = '{species_type} salmon' AND FisheryManagementYear = {year}"

    # Date range filter (make sure the date format matches your database e.g., 'YYYY-MM-DD')
    date_range_clause = (
        f"StartDate >= DATE '{in_start_date}' AND EndDate <= DATE '{in_end_date}'"
    )

    # SQL Query for fishing type
    fishery_type_clause = f"FisheryType_ID = '{fishing_type}'" 
    
    #SQL Query for selective type
    selective_type_clause = f"RegulationType_ID = '{selective_type}'"

    # --- PROCESSING WORKFLOW ---

    # Step 1: Select RMIS Points by attribute
    rmis_result = arcpy.management.SelectLayerByAttribute(
        in_layer_or_view=in_RMIS_Points,
        selection_type="NEW_SELECTION",
        where_clause=rmis_where_clause
    )

    # Step 2: Select Location Info features that intersect selected RMIS points
    loc_spatial_result = arcpy.management.SelectLayerByLocation(
        in_layer=in_LocationInfo,
        overlap_type="INTERSECT",
        select_features=in_RMIS_Points,
        selection_type="NEW_SELECTION"
    )

    # Step 3: Further filter by attribute (subset selection)
    loc_attribute_result = arcpy.management.SelectLayerByAttribute(
        in_layer_or_view=in_LocationInfo,
        selection_type="SUBSET_SELECTION",
        where_clause=location_info_where_clause
    )

    # Step 4: Apply date range filter (subset selection)
    arcpy.management.SelectLayerByAttribute(
        in_layer_or_view=in_LocationInfo,
        selection_type="SUBSET_SELECTION",
        where_clause=date_range_clause
    )

    # Step 5: Further refine selection by fishery type.
    fishery_result = arcpy.management.SelectLayerByAttribute(
        in_layer_or_view=in_LocationInfo,
        selection_type="SUBSET_SELECTION",
        where_clause=fishery_type_clause
    )

    # Step 6: Further refine selection by selective type.
    hatchery_result = arcpy.management.SelectLayerByAttribute(
        in_layer_or_view=in_LocationInfo,
        selection_type="SUBSET_SELECTION",
        where_clause=selective_type_clause
    )

# Run when script is executed directly
if __name__ == '__main__':
    with arcpy.EnvManager(
        scratchWorkspace=r"C:\Users\jmiller\OneDrive - PSMFC\Documents\WORKING PROJECT FILES\PROJECTS WORKING\Python Script Testing\MyProject\MyProject.gdb",
        workspace=r"C:\Users\jmiller\OneDrive - PSMFC\Documents\WORKING PROJECT FILES\PROJECTS WORKING\Python Script Testing\MyProject\MyProject.gdb"
    ):
        SelectBySpeciesAndLocation()
