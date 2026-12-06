# Skills & Architecture Reference Guide: pyRevit Extension Repositories

Building and maintaining a professional pyRevit extension repository requires a firm understanding of structural conventions, metadata management, lifecycle hooks, and code reusability.

This document serves as a complete technical blueprint of the required folder hierarchy and supporting files necessary to deploy robust BIM automation toolsets.

## 1. Core Structural Hierarchy (Folder-driven UI Architecture)

pyRevit utilizes a strict folder-suffix naming convention to dynamically parse, load, and render elements into the Autodesk Revit Ribbon user interface.

### The Standard Deployment Directory

When configuring custom extension deployments within pyRevit Settings, you must register the `parent directory` containing the extension bundle, rather than the extension bundle folder itself.

📁 Custom_Extensions_Parent/                 <-- Path added to pyRevit Custom Extension Settings  
 └── 📁 CompanyTools.extension/              <-- Core Extension Package Bundle  
      └── 📁 Architecture.tab/               <-- Top-level Ribbon Tab  
           └── 📁 Modify.panel/              <-- Section Panel within the Tab  
                ├── 📁 SmartAlign.pushbutton/ <-- Clickable Ribbon Command  
                │    ├── script.py           <-- Core Python script execution entry point  
                │    └── icon.png            <-- 32x32 pixel PNG visual command asset  
                │  
                └── 📁 BatchTools.pulldown/  <-- Dropdown multi-command menu bundle  
                     ├── icon.png            <-- Menu group visual asset  
                     └── 📁 ExportPDF.pushbutton/  
                          └── script.py      <-- Nested Python script execution target

### Folder Suffix Specifications

| Suffix / Extension | Target Level | UI / Environment Behavior |
| :---- | :---- | :---- |
| .extension | Package Root | Registers the main bundle assembly with pyRevit's engine. |
| .tab | Ribbon Tab | Generates a distinct top-level horizontal tab in Revit. Use pyRevit.tab to instead embed tools into the native pyRevit tab. |
| .panel | Ribbon Panel | Generates a grouped vertical section within the assigned Ribbon Tab. |
| .pushbutton | Command Button | Creates a single executable button on the interface. |
| .pulldown | Command Dropdown | Creates a menu button that stacks multiple commands vertically when clicked. |

## 2. Infrastructure, Metadata, & Lifecycle Files

Beyond UI layouts, a production-grade repository incorporates specific system files to manage execution properties, initialization workflows, and tool behavior.

### Extension-Level Configuration

#### extension.yaml

Located at the root of the .extension/ folder. This file replaces legacy JSON manifests and provides mandatory runtime definitions, dependency maps, and publisher tracking.

# Extension Metadata Definition  
type: extension  
name: "BIM Squad Tools"  
description: "Automation, QA validations, and custom modeling enhancements for enterprise workflows."  
author: "BIM Engineering Dept"  
author_profile: "https://github.com/yourorganization"  
url: "https://github.com/yourorganization/your-repo"

# Execution Optimization  
rocket_mode_compatible: true

# Dependency Resolution  
dependencies:  
  - CorporateCore.lib

#### startup.py

Located at the root of the .extension/ folder. This script acts as an initialization lifecycle hook. pyRevit executes this script silently in the background exactly once when Autodesk Revit completes its application startup sequence.

# -*- coding: utf-8 -*-  
"""Executed automatically on Revit Application Startup."""  
from pyrevit import DB, UI  
from pyrevit import script

logger = script.get_logger()

try:  
    # Example Initialization Workflows:  
    # 1. Register application event handlers (e.g., DocumentOpened)  
    # 2. Establish telemetry database pipelines  
    # 3. Synchronize corporate shared parameter files from network paths  
    logger.info("CompanyTools Extension successfully initialized.")  
except Exception as err:  
    logger.error("Initialization failure: {}".format(err))

## 3. UI Flow & Filtering Configurations

### Group-Level Logic (.tab or .panel)

#### bundle.yaml (Group Filter Context)

Placed directly within a .tab or .panel directory to apply structural boundaries, constraints, or localized parameters across all children objects.

title: "Production Tools"  
tooltip: "Core architectural production tools optimized for enterprise deployments."  
min_revit_version: "2023"  
max_revit_version: "2027"

#### _layout (Ribbon Sequencing Engine)

Placed inside .panel or .pulldown directories. By default, pyRevit parses file paths alphabetically. The _layout file overrides this behavior to enforce exact visual pacing, alignment formatting, and command stacking.

# Visual Layout Map - Read left to right  
SmartAlign  
AutoDimension  
---                # Renders a vertical divider line on the ribbon panel  
[                  # Opens a vertical 3-button stack container  
BatchPrint  
ExportIFC  
SyncModel  
]                  # Closes the vertical stack container

### Command-Level Logic (.pushbutton)

#### bundle.yaml (Command Context)

Placed within individual .pushbutton folders to manage visual line breaks, advanced localized help documentation, and clean tooltips without cluttering execution source files.

title: "Align\nViews"         # Uses standard escape strings (\n) to force button title wrapping  
tooltip: "Aligns chosen view crop regions cleanly across selected target sheets using a master view baseline layout."  
help_url: "https://wiki.internal.company.com/bim/align-views-tool"

#### config.py (Alternate Execution / Context Hook)

Placed inside a .pushbutton folder alongside the primary script.py. pyRevit intercepts standard mouse click behaviors; if a user holds `Shift + Clicks` the command, config.py runs instead of script.py. This is the standard pattern for exposing user preference options.

# -*- coding: utf-8 -*-  
"""Executed via Shift + Click to configure button behavior settings."""  
from pyrevit import script  
from pyrevit import forms

# Initialize pyRevit local INI storage provider context  
config_provider = script.get_config()

# Render UI dialogue prompt to record user preferences  
enable_telemetry = forms.alert(  
    "Would you like to participate in anonymous performance logging?",   
    yes_no=True  
)

# Commit state mutations directly to user profile configurations  
config_provider.set_option("telemetry_logging", enable_telemetry)  
script.save_config()

forms.toast(  
    message="Preferences updated successfully.",  
    title="Configuration"  
)

## 4. Shared Architectures & Compilation Targets

To prevent duplicate logic across standalone commands, share business logic via dedicated environment injection modules.

### Shared Libraries (lib/)

The lib/ directory can reside at the .extension, .tab, or .panel level. pyRevit automatically tracks this directory name and injects its path explicitly into the Python environment search path (sys.path).

📁 CompanyTools.extension/  
     ├── 📁 lib/  
     │    └── 📄 bim_geometry.py       <-- Shared utility helper module  
     └── 📁 Architecture.tab/  
          └── 📁 Modify.panel/  
               └── 📁 SmartAlign.pushbutton/  
                    └── 📄 script.py   <-- Consumes shared module logic

#### lib/bim_geometry.py (The Shared Asset)

# -*- coding: utf-8 -*-  
from Autodesk.Revit.DB import Element

def get_bounding_center(element):  
    """Calculates center coordinates for any valid database element bounding box."""  
    if not isinstance(element, Element):  
        raise TypeError("Expected Revit Element type.")  
    bbox = element.get_BoundingBox(None)  
    if bbox:  
        return (bbox.Min + bbox.Max) / 2.0  
    return None

#### script.py (The Executable Implementation)

# -*- coding: utf-8 -*-  
import bim_geometry # Transparent environmental import via lib/ parsing engine  
from pyrevit import revit, selection

uidoc = revit.uidoc  
selected_elements = selection.get_selection()

for el in selected_elements:  
    center_point = bim_geometry.get_bounding_center(el)  
    print("Element ID: {} | Geometric Center: {}".format(el.Id, center_point))

### Binary Storage Container (bin/)