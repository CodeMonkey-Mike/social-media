"""asset_folders.py: the folder of each kind of asset, inside a project's assets/ folder (comp-build.md section 10).

It is below the stages, because more than one needs it: the assets stage and the vertical cut fill these folders, and the
clips sheet (clips_to_watch.py) lists what one of them holds.
"""

ASSET_FOLDERS = {
    "envato": "vid", "chatgpt": "img", "receipt": "receipts", "clip-insert": "clip-inserts",
    "chart": "charts", "diagram": "diagrams", "title": "title-slides", "card": "card-slides",
    "whiteboard": "whiteboard",
}
