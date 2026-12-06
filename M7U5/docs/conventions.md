
# Conventions:
The following are all the conventions used across the [pyRevit extensions folder](https://github.com/pyrevitlabs/pyRevit/tree/develop/extensions), compiled into a well-structured reference.

***

## pyRevit Extensions Folder — Conventions Reference

The `extensions/` folder in pyRevit follows a strict **directory-as-bundle** convention: everything from the extension itself down to individual buttons is expressed purely through folder naming, sub-folder nesting, and a small set of well-known files. The file system structure **is** the UI definition.

***

## 1. Top-Level Structure

The `extensions/` folder contains two types of items :

- **Extension folders** — named `<ExtensionName>.extension` (e.g. `pyRevitTools.extension`, `pyRevitCore.extension`)
- **`extensions.json`** — a registry file listing all known extensions (community + built-in)

Every `.extension` folder found on disk is automatically loaded by pyRevit at startup.

***

## 2. Extension Folder Layout

Inside each `.extension` folder, the recognized sub-items are :


| Item | Purpose |
| :-- | :-- |
| `extension.json` | Extension manifest (metadata, author, type) |
| `startup.py` / `startup.cs` | Runs once at Revit startup for that extension |
| `<Name>.tab` | Defines a Ribbon tab |
| `lib/` | Shared Python library modules for that extension |
| `hooks/` | Event hook scripts (fired by Revit events) |
| `checks/` | Pre-flight check scripts |
| `commands/` | Standalone command scripts (not tied to a button, e.g. `_command.py` suffix) |

### `extension.json` Fields

```json
{
  "builtin": "True",
  "default_enabled": "True",
  "type": "extension",
  "rocket_mode_compatible": "True",
  "name": "pyRevitTools",
  "description": "...",
  "author": "Osama Ata",
  "author_profile": "https://github.com/Osama-Ata",
  "url": "...",
  "website": "...",
  "image": "",
  "templates": { "author": "...", "docpath": "..." },
  "dependencies": []
}
```


***

## 3. Bundle Hierarchy (The Folder-Name Suffix System)

The entire UI tree is built from **suffixed folder names**. The suffix after the last `.` tells pyRevit what kind of UI element the folder represents. The hierarchy from top to bottom is:

```
.extension
  └── .tab
        └── .panel
              └── .stack  /  .pulldown  /  .splitpushbutton
                    └── .pushbutton  /  .smartbutton  /  .urlbutton
```


### All Recognized Suffixes

| Suffix | Ribbon Element | Notes |
| :-- | :-- | :-- |
| `.tab` | Ribbon Tab | Top-level UI container |
| `.panel` | Ribbon Panel | Inside a tab; can contain stacks/buttons |
| `.stack` | Stack of 2–3 buttons | Groups buttons vertically in a panel |
| `.pulldown` | Pulldown (dropdown) button | Contains child `.pushbutton` folders |
| `.splitpushbutton` | Split button | First child is the default action; rest appear in the dropdown |
| `.pushbutton` | Standard push button | The most common leaf bundle; contains `script.py` |
| `.smartbutton` | Smart/toggle button | Like pushbutton but with state logic; can contain XAML |
| `.urlbutton` | URL hyperlink button | Opens a URL; uses `hyperlink:` in `bundle.yaml` instead of a script |

**Naming rule:** The part before the `.` is the display name (used to match against the `layout:` list in `bundle.yaml`). Spaces are allowed in folder names (e.g. `Drawing Set.panel`, `Set Workset.pushbutton`).

***

## 4. Files Inside a Bundle Folder

Each bundle folder contains some combination of these well-known files :


| File | Required | Description |
| :-- | :-- | :-- |
| `script.py` | Yes (for push/smart) | Main IronPython script executed on click |
| `bundle.yaml` | Recommended | Metadata: title, tooltip, layout, context, hyperlink |
| `icon.png` | Optional | Light-theme icon (32×32 or 16×16 PNG) |
| `icon.dark.png` | Optional | Dark-theme variant of the icon |
| `<Name>_config.py` | Optional | Config/settings script (Shift+Click behavior), e.g. `pick_config.py` |
| `*.xaml` | Optional | WPF UI window definition for complex dialogs |
| `*.ResourceDictionary.<lang>.xaml` | Optional | Localized string resources for XAML windows |


***

## 5. `bundle.yaml` Conventions

This is the metadata file for any bundle (tab, panel, stack, button). All fields are optional but widely used :

```yaml
# Localized display name (shown in the ribbon)
title:
  en_us: Pick
  fr_fr: Sélectionner
  ru: Выбрать
  chinese_s: 选择
  es_es: Elegir
  de_de: El.n.Kat.ausw.
  pt_br: Selecionar

# Localized tooltip text (supports multi-line with YAML >-)
tooltip:
  en_us: >-
    Activates selection tool...
    Shift-Click: ...
  fr_fr: ...

# For urlbutton only — the URL to open
hyperlink: "https://icons8.com/icon/set/revit/windows"

# Context rule — when should the button be enabled?
context: zero-doc        # enabled even with no document open
# context: doc           # requires an open document
# context: selection     # requires a selection

# Ordered list of child bundle names (controls UI order)
layout:
  - Pick
  - Pick Detail Elements
  - Pick Model Elements
  - Pick Elements by Parametervalue
```

**Supported locale keys:** `en_us`, `fr_fr`, `ru`, `chinese_s`, `es_es`, `de_de`, `pt_br`

The `layout:` list references child bundle names (the part before the `.` suffix) and controls the order they appear. Bundles not listed in `layout:` are hidden from the UI .

***

## 6. Hooks Convention

Hooks live in the `hooks/` folder at the extension root (not in any tab) . Each hook is a **flat file** named after the Revit event it subscribes to:

**Naming pattern:** `<event-name>.py` or `<event-name>.cs` / `.vb`

**Examples of hook event names observed:**


| Category | Hook Files |
| :-- | :-- |
| App | `app-idling.py`, `app-init.py` |
| Document | `doc-opened.py`, `doc-opening.py`, `doc-changed.py`, `doc-closing.py`, `doc-created.py`, `doc-creating.py`, `doc-saved.py`, `doc-saving-as.py`, `doc-saved-as.py`, `doc-synced.py`, `doc-syncing.py`, `doc-printed.py`, `doc-printing.py`, `doc-updater.py` |
| View | `view-activated.py`, `view-activating.py`, `view-printed.py`, `view-printing.py`, `view-exported.py`, `view-exporting.py` |
| Command | `command-before-exec[ID_...].py`, `command-can-exec[ID_...].py`, `command-exec[ID_...].py` |
| Family/Type | `family-loaded.py`, `family-loading.py`, `type-duplicated.py`, `type-duplicating.py` |
| File | `file-exported.py`, `file-exporting.py`, `file-imported.py`, `file-importing.py` |
| Other | `link-opened.py`, `link-opening.py`, `failure-processing.py`, `progress-changed.py`, `formula-editing.py`, `options-showing.py`, `dock-focus-changed.py`, `dock-visibility-changed.py`, `fabparts-browser-changed.py`, `journal-command-exec.py`, `journal-updated.py`, `transferred-project-standards.py`, `transferring-project-standards.py`, `worksharing-ops-progress-changed.py` |

Command hooks use bracket notation to scope to a specific Revit command ID: `command-exec[ID_INPLACE_COMPONENT].py` . Hooks support Python (`.py`), C\# (`.cs`), and VB.NET (`.vb`) simultaneously for the same event .

***

## 7. Stack Naming Convention

Stacks have no meaningful display name — their folder name (before `.stack`) is purely internal. The convention is descriptive lowercase names to avoid collisions within a panel, often suffixed with a number: `edit1.stack`, `edit2.stack`, `edit3.stack`, `toggles1.stack`, `mema.stack`, `memo.stack` .

***

## 8. `lib/` Directory Convention

Each extension (and sometimes each tab or panel) can have a `lib/` folder. It acts as a local Python path — modules placed here are importable from any script in that extension using regular `import` statements . This is the conventional location for shared utility modules, data classes, and helper functions scoped to that extension.

***

## 9. Complete Example Hierarchy

```
extensions/
├── extensions.json
└── MyExtension.extension/
    ├── extension.json
    ├── startup.py
    ├── lib/
    │   └── myutils.py
    ├── hooks/
    │   └── doc-opened.py
    └── MyTab.tab/
        ├── bundle.yaml
        └── MyPanel.panel/
            ├── bundle.yaml
            ├── tools.stack/
            │   ├── bundle.yaml
            │   ├── MyButton.pushbutton/
            │   │   ├── script.py
            │   │   ├── MyButton_config.py
            │   │   ├── icon.png
            │   │   ├── icon.dark.png
            │   │   └── bundle.yaml
            │   └── Docs.urlbutton/
            │       ├── icon.png
            │       └── bundle.yaml   # contains: hyperlink: "https://..."
            └── MyDropdown.pulldown/
                ├── icon.png
                ├── bundle.yaml       # contains: layout: [...]
                └── Sub Action.pushbutton/
                    ├── script.py
                    └── bundle.yaml
```


***

## Key Design Principles

- **Convention over configuration** — the folder suffix alone is enough to create a UI element; `bundle.yaml` only adds metadata
- **Localization-first** — every `title` and `tooltip` in `bundle.yaml` is a locale map, not a flat string
- **Dark mode support** — `icon.dark.png` alongside `icon.png` enables automatic theme switching
- **Mixed-language hooks** — the same event can have `.py`, `.cs`, and `.vb` implementations simultaneously
- **Layout explicit ordering** — child items are unordered by default; `layout:` in `bundle.yaml` controls the visual sequence

