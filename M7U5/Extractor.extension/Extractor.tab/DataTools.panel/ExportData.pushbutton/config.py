# -*- coding: utf-8 -*-
"""Executed via Shift+Click on the Export button to configure extension settings."""
import os
from pyrevit import script, forms

# Initialize configuration provider for BIM Data Extractor
config = script.get_config()

def configure_settings():
    # 1. Fetch current settings with defaults
    default_dir = os.path.join(os.path.expanduser("~"), "Desktop", "BIM_Export")
    current_dir = config.get_option("export_dir", default_dir)
    current_cats = config.get_option("export_categories", "Wall,Door,Window,Room")
    current_llm = config.get_option("enable_llm", False)
    current_key = config.get_option("openai_key", "")

    # Welcome & Action Selection
    actions = [
        "Change Export Directory",
        "Select Categories to Export",
        "Configure OpenAI LLM QA Auditor",
        "Reset to Defaults"
    ]
    
    selected_action = forms.SelectFromList.show(
        actions,
        multiselect=False,
        title="BIM Data Extractor Options",
        button_name="Select"
    )
    
    if not selected_action:
        return

    if selected_action == "Change Export Directory":
        # Let user browse for a folder
        selected_folder = forms.select_folder(
            title="Select BIM Export Destination Folder"
        )
        if selected_folder:
            config.set_option("export_dir", selected_folder)
            script.save_config()
            forms.toast(
                message="Export path set to:\n{}".format(selected_folder),
                title="Settings Updated"
            )
        else:
            forms.toast(message="Path update cancelled.", title="Cancelled")

    elif selected_action == "Select Categories to Export":
        # Let user check categories they want to export
        all_categories = ["Wall", "Door", "Window", "Room"]
        active_list = current_cats.split(",")
        
        # We need a custom class or direct strings
        # In pyRevit, SelectFromList.show with a list of dictionaries containing 'name' and 'checked' works perfectly
        category_options = [
            {"name": cat, "checked": cat in active_list}
            for cat in all_categories
        ]
        
        selected_options = forms.SelectFromList.show(
            category_options,
            multiselect=True,
            title="Select Categories to Extract",
            button_name="Save Selection"
        )
        
        if selected_options is not None:
            # Join names and save
            new_cats = ",".join(selected_options)
            config.set_option("export_categories", new_cats)
            script.save_config()
            forms.toast(
                message="Exporting: {}".format(new_cats.replace(",", ", ")),
                title="Settings Updated"
            )

    elif selected_action == "Configure OpenAI LLM QA Auditor":
        # Toggle LLM Analysis
        enable_llm = forms.alert(
            "Would you like to enable the AI BIM QA Auditor to inspect model metrics?",
            yes_no=True,
            title="Toggle LLM Audit"
        )
        
        config.set_option("enable_llm", enable_llm)
        
        if enable_llm:
            api_key = forms.ask_for_string(
                default=current_key,
                prompt="Provide your OpenAI API key for gpt-4o-mini request:",
                title="OpenAI API Key Credentials"
            )
            if api_key:
                config.set_option("openai_key", api_key)
                forms.toast(
                    message="LLM Auditor successfully configured and enabled.",
                    title="Settings Updated"
                )
            else:
                config.set_option("enable_llm", False)
                forms.toast(
                    message="LLM Auditor disabled because no key was provided.",
                    title="Settings Updated"
                )
        else:
            forms.toast(
                message="LLM Auditor disabled.",
                title="Settings Updated"
            )
        script.save_config()

    elif selected_action == "Reset to Defaults":
        confirm = forms.alert(
            "Are you sure you want to reset settings to factory defaults?",
            yes_no=True,
            title="Reset Settings"
        )
        if confirm:
            config.set_option("export_dir", default_dir)
            config.set_option("export_categories", "Wall,Door,Window,Room")
            config.set_option("enable_llm", False)
            config.set_option("openai_key", "")
            script.save_config()
            forms.toast(
                message="All settings reset to default values.",
                title="Settings Reset"
            )

if __name__ == "__main__":
    configure_settings()
