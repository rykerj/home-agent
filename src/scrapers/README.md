# Smith's Diaper Bridge

This script provides a bridge to extract structured product data from Smith's Food and Drug via a running Chrome instance.

## Prerequisites

1.  **Chrome** must be running with remote debugging enabled:
    `--remote-debugging-port=9231`
2.  **Python libraries**: `pip install playwright`

## Usage

1.  Open Chrome with the debugging flag.
2.  Run the bridge: `python smiths_bridge.py`
3.  The data will be saved to `smiths_data_bridge.json`.
