# Smith's Product Scraper Bridge

This script provides a robust bridge to automate data extraction from Smith's Food and Drug via a running Chrome instance (Remote Debugging).

## Prerequisites

1.  **Chrome** must be running with remote debugging enabled:
    `--remote-debugging-port=9231`
2.  **Python libraries**: `pip install playwright`

## Usage

You can now search for any product by passing the `--query` argument.

**Basic Example:**
`python smiths_bridge.py --query "diapers"`

**Specific Output File:**
`python smiths_bridge.py --query "pampers" --output "pampers_data.json"`

**Help:**
`python smiths_bridge.py --help`
