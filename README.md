# File copier
This project contains a Python script designed to copy specific files from a source directory to a destination directory based on a list of required three-digit numeric suffixes.

## Prerequisites
- Python 3
- tqdm library: Used to display a progress bar during the copying process.

You can install the required library using pip:
``` bash
pip install tqdm
```

## How to run script 
### 1. Configuration
Before running, ensure you have the following setup in your project directory:

suffix_list.txt (LIST_FILE): A text file containing the 3-digit suffixes you want to find. Suffixes can be separated by spaces or placed on new lines.

Example content of suffix_list.txt:
```
001 042 
188
```
folder_a (SOURCE_FOLDER): The directory containing the original files.

folder_b (DESTINATION_FOLDER): The directory where the matched files will be copied. This folder will be created if it does not exist.
### 2. Execution
Run the script directly from your terminal:

``` bash
python file_copier.py
```