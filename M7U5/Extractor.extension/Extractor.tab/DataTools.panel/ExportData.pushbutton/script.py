# -*- coding: utf-8 -*-
__title__ = "Export\nModel Data"
__author__ = "Osama Ata"
__doc__ = """BIM Metadata Extractor v2.0
Extracts selected model elements, converts values to metric units,
and exports results to JSON & CSV files.
Shift-Click to customize output folder, active categories, and LLM audit setup.
"""

import os
import datetime
from pyrevit import revit, script, forms

# Import shared modules from the extension's lib/ folder
import extractor_utils

# ── Revit objects & Output configuration ──────────────────────────
doc = revit.doc
output = script.get_output()
logger = script.get_logger()

# Configure the output window layout to match the premium aesthetics
output.set_width(700)
output.set_height(600)

def calculate_stats(walls, doors, windows, rooms):
    """Calculate aggregate stats for AI model context analysis."""
    stats = {
        "wall_count": len(walls),
        "door_count": len(doors),
        "window_count": len(windows),
        "room_count": len(rooms),
        "total_room_area": 0.0,
        "avg_room_area": 0.0,
        "avg_wall_length": 0.0,
    }
    
    # Calculate wall averages
    if walls:
        valid_lengths = [w["length_m"] for w in walls if w.get("length_m") is not None]
        if valid_lengths:
            stats["avg_wall_length"] = round(sum(valid_lengths) / len(valid_lengths), 2)
            
    # Calculate room metrics
    if rooms:
        valid_areas = [r["area_m2"] for r in rooms if r.get("area_m2") is not None]
        if valid_areas:
            stats["total_room_area"] = round(sum(valid_areas), 2)
            stats["avg_room_area"] = round(sum(valid_areas) / len(valid_areas), 2)
            
    return stats

def main():
    output.print_md("# 🏗 BIM Metadata Extractor & Auditor")
    output.print_md("---")
    
    # 1. Fetch persistent configuration settings
    config = script.get_config()
    default_dir = os.path.join(os.path.expanduser("~"), "Desktop", "BIM_Export")
    
    export_dir = config.get_option("export_dir", default_dir)
    categories_str = config.get_option("export_categories", "Wall,Door,Window,Room")
    enable_llm = config.get_option("enable_llm", False)
    openai_key = config.get_option("openai_key", "")
    
    active_cats = [c.strip() for c in categories_str.split(",") if c.strip()]
    
    # Ensure export output directory exists
    if not os.path.exists(export_dir):
        try:
            os.makedirs(export_dir)
        except Exception as e:
            output.print_md("❌ **Error creating directory:** {}".format(e))
            return

    # 2. Run collectors selectively
    walls, doors, windows, rooms = [], [], [], []
    
    output.print_md("### 📊 Scanning BIM Model Categories...")
    
    if "Wall" in active_cats:
        walls = extractor_utils.collect_walls(doc, logger)
        output.print_md("- Collected **{}** Walls".format(len(walls)))
        
    if "Door" in active_cats:
        doors = extractor_utils.collect_doors(doc, logger)
        output.print_md("- Collected **{}** Doors".format(len(doors)))
        
    if "Window" in active_cats:
        windows = extractor_utils.collect_windows(doc, logger)
        output.print_md("- Collected **{}** Windows".format(len(windows)))
        
    if "Room" in active_cats:
        rooms = extractor_utils.collect_rooms(doc, logger)
        output.print_md("- Collected **{}** Rooms".format(len(rooms)))

    # Prevent empty export runs
    total_elements = len(walls) + len(doors) + len(windows) + len(rooms)
    if total_elements == 0:
        forms.alert(
            "No elements were selected or found in the model.\n"
            "Shift+Click the tool to enable categories in options.",
            title="Extraction Cancelled"
        )
        return

    # 3. Compile metadata header
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    model_name = doc.Title or "Model"
    
    payload = {
        "metadata": {
            "project": model_name,
            "exported": ts,
            "tool": "BIMDataExtractor v2.0",
            "counts": {
                "walls": len(walls),
                "doors": len(doors),
                "windows": len(windows),
                "rooms": len(rooms),
            },
        },
        "elements": {
            "walls": walls,
            "doors": doors,
            "windows": windows,
            "rooms": rooms,
        },
    }

    # 4. Optional: Run LLM Audit observation analysis
    llm_analysis_text = None
    if enable_llm and openai_key:
        stats = calculate_stats(walls, doors, windows, rooms)
        summary_prompt = (
            "- Total Walls: {wall_count} (Avg Length: {avg_wall_length}m)\n"
            "- Total Doors: {door_count}\n"
            "- Total Windows: {window_count}\n"
            "- Total Rooms: {room_count} (Total Area: {total_room_area}m², Avg Area: {avg_room_area}m²)\n"
        ).format(**stats)
        
        output.print_md("🤖 **AI QA Auditor checking model metrics...**")
        llm_analysis_text = extractor_utils.call_llm_audit(openai_key, summary_prompt)
        payload["llm_analysis"] = llm_analysis_text
        
        # Display AI observations in the output window
        output.print_md("### 🧠 AI BIM Quality Observations")
        output.print_md(llm_analysis_text)
        output.print_md("---")

    # 5. Serialize and export data to files
    json_filename = "{}_{}.json".format(model_name, ts)
    json_path = os.path.join(export_dir, json_filename)
    extractor_utils.to_json(payload, json_path)
    
    # Save CSV files for selected categories
    csv_exports = []
    if "Wall" in active_cats and walls:
        path = os.path.join(export_dir, "{}_walls_{}.csv".format(model_name, ts))
        extractor_utils.to_csv(walls, path)
        csv_exports.append("Walls CSV")
        
    if "Door" in active_cats and doors:
        path = os.path.join(export_dir, "{}_doors_{}.csv".format(model_name, ts))
        extractor_utils.to_csv(doors, path)
        csv_exports.append("Doors CSV")
        
    if "Window" in active_cats and windows:
        path = os.path.join(export_dir, "{}_windows_{}.csv".format(model_name, ts))
        extractor_utils.to_csv(windows, path)
        csv_exports.append("Windows CSV")
        
    if "Room" in active_cats and rooms:
        path = os.path.join(export_dir, "{}_rooms_{}.csv".format(model_name, ts))
        extractor_utils.to_csv(rooms, path)
        csv_exports.append("Rooms CSV")

    # 6. Success notification
    output.print_md("### 📁 Export Directory Details")
    output.print_md("Files written to: `{}`".format(export_dir))
    output.print_md("- Combined JSON payload: `{}`".format(json_filename))
    for csv_file in csv_exports:
        output.print_md("- Exported: `{}`".format(csv_file))
        
    output.print_md("✨ **Export and Analysis completed successfully!**")
    
    forms.toast(
        message="Export finished! Check: {}".format(export_dir),
        title="BIM Data Extractor"
    )

if __name__ == "__main__":
    main()