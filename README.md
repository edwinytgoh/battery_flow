# Battery Flow Optimization Tool

This is a beginner-friendly command-line tool designed to help you compute cross-region trade flows (imports and exports) for battery materials. It works by maximizing a "preference score" that you define, while respecting supply and demand constraints for each year.

The final output is a clean Excel file for direct analysis or for creating Sankey diagrams.

This guide is written with newcomers to Python in mind. We recommend following the steps exactly and copying/pasting the commands directly into your terminal (like Windows PowerShell).

## What This Tool Does

Let's say you have a list of regions that can supply a material and a list of regions that demand it. You also have preferences for which trade routes are best (e.g., domestic trade is better than international).

For each year, this tool automatically calculates the optimal amount of material to ship between each exporter and importer. It makes these decisions to:

1.  **Maximize your preference score**: It prioritizes the trade routes you've marked as most valuable.
2.  **Respect the constraints**:
    - A region cannot export more material than it can supply (accounting for a small processing loss).
    - A region's demand must be met exactly.
    - Trade flows can't be negative.

The best part? You control everything through a simple configuration file (a "YAML" file). No need to edit any Python code to run your own scenarios.

## Getting Started: Installation

You have two common options for setting up the necessary Python libraries.

**Option A: Using `venv` (A lightweight, standard Python tool)**

This is a great choice if you're new to Python environments.

```powershell
# Create a virtual environment folder named .venv
py -m venv .venv

# Activate the environment
.\.venv\Scripts\Activate.ps1

# Install the required packages
pip install -r requirements.txt
```

**Option B: Using `conda` (Popular in data science)**

If you already have Anaconda or Miniconda installed, this is a solid alternative.

```powershell
# Create a new environment named "battery-flow"
conda create -n battery-flow python=3.11 -y

# Activate the environment
conda activate battery-flow

# Install the required packages
pip install -r requirements.txt
```

## How to Run the Tool

We've provided a simple script, `battery_flow_cli.py`, that is the easiest and recommended way to use this tool.

**1. First, Generate an Example Workbook**

Let's start by creating a small, ready-to-use example file.

```powershell
python .\scripts\generate_example_workbook.py
```

This command creates a file at `examples/example_workbook.xlsx` containing sample data for three regions and two years.

**2. Validate Your Configuration**

Before running a big calculation, it's wise to check your setup. The `validate` command does just that—it checks your config file and Excel sheets for common errors.

```powershell
python .\battery_flow_cli.py validate --config .\config\cam_to_cell.yaml
```

If everything is correct, you'll see a success message. If not, it will tell you what's missing.

**3. Run the Optimization**

Once validation passes, you're ready to run the full optimization.

```powershell
python .\battery_flow_cli.py run --config .\config\cam_to_cell.yaml
```

You'll see progress messages as the tool solves for each year. When it's done, you will find the results in `examples/output_cam_to_cell.xlsx`.

### An Alternative Way to Run the Tool (For Developers)

You may also see the command `python -m battery_flow ...` used. This is a standard Python practice for running modules within a package. It's powerful but less direct.

-   **`python .\battery_flow_cli.py` (Recommended)**: This is a simple, direct script. It just works.
-   **`python -m battery_flow` (Advanced)**: This tells Python to run our `battery_flow` folder as a module. It's great for developers because it helps Python handle imports correctly, but it's not necessary for just using the tool.

For simplicity and to avoid headaches, we recommend sticking with `battery_flow_cli.py`.

## Using Your Own Excel Data

Ready to use your own data? It's easy!

1.  **Place your workbook** somewhere you can easily find it (e.g., `C:\Users\YourName\Documents\my_flows.xlsx`).
2.  **Copy an example config file** from the `config/` directory to start.
3.  **Edit your new config file** to point to your data. Here are the key fields:
    -   `paths.input_excel`: The full path to your workbook.
    -   `paths.output_excel`: The full path where you want to save the results.
    -   `sheets`: The names of your sheets if they are different from the defaults (`1 - Supply`, `1 - Demand`, `1 - Output`).
    -   `years`: A list of the year columns you want to solve for (e.g., `[2025, 2026, 2030]`). If you leave this out, the tool will try to find them automatically.
    -   `loss_rate`: The percentage of material lost during processing (e.g., `0.05` for 5%).
    -   `scoring_matrix_file`: The path to a separate YAML file that defines your trade preferences (recommended).
    -   OR `scoring_matrix`: You can also list the scores directly in the main config file.

Then, just run the `validate` and `run` commands with your new config file!

## A Quick Intro to YAML

YAML is just a simple text format for writing down configuration. Think of it like filling out a form.

-   It's made of `key: value` pairs.
-   Indentation is important! It creates structure.
-   Lists of items start with a dash (`-`).

Here’s a quick example of what a YAML file looks like:

```yaml
# This is a comment
paths:
  input_excel: C:\\Users\\YourName\\Documents\\my_data.xlsx
  output_excel: C:\\Users\\YourName\\Documents\\my_output.xlsx

loss_rate: 0.05 # 5% processing loss

years: [2025, 2026, 2027]

# You can define scores in a separate file (recommended)
scoring_matrix_file: config/my_scores.yaml
```

## Expected Excel Structure

For the tool to read your file correctly, it expects a certain structure by default.

-   **Sheet: `1 - Supply`**
    -   `Years`: The name of the exporting region (e.g., "Europe").
    -   Year Columns (`2025`, `2026`, etc.): The amount of supply available in that region for that year.

-   **Sheet: `1 - Demand`**
    -   `Unnamed: 1`: The name of the importing region.
    -   Year Columns (`2025`, `2026`, etc.): The amount of demand required in that region for that year.

-   **Sheet: `1 - Output`** (This is a template of all allowed trade routes)
    -   `Unnamed: 1`: The importer.
    -   `Years`: The exporter.
    -   Year Columns (`2025`, `2026`, etc.): You can leave these as 0. The tool will fill them in.

**Important**: The tool will only create flows for (Importer, Exporter) pairs that are listed in your `1 - Output` sheet. If you want to allow trade between two regions, you must add a row for them here.

## Troubleshooting Tips

-   **"Missing columns" or "Missing sheets" error?** The `validate` command will tell you exactly which sheet or column name it can't find. Make sure they match what's in your config.
-   **"Missing scores" error?** You must provide a score for every single (Importer, Exporter) pair that you've listed in the `1 - Output` sheet.
-   **"Infeasible problem" error?** This usually means that the total demand for a year is greater than the total available supply. You may need to adjust your supply/demand numbers.

When in doubt, always start with the example data and slowly adapt it to match your own.
