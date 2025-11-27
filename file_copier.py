import os
import shutil
import logging
from typing import Set, Dict, List
from tqdm import tqdm
from enum import Enum

logging.basicConfig(
    level=logging.INFO, 
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class CopyResult(Enum):
    COPIED = 1
    MATCHED_BUT_FAILED_COPY = 2
    NO_MATCH = 3
    TOO_SHORT = 4

def read_suffixes_from_file(list_file: str) -> Set[str]:
    suffixes_to_copy: Set[str] = set()
    try:
        with open(list_file, 'r') as f:
            for line in f:
                parts = line.strip().split()
                for suffix in parts:
                    if suffix.isdigit() and len(suffix) >= 3:
                        suffixes_to_copy.add(suffix[-3:]) 
    except FileNotFoundError:
        logger.error(f"Error: The list file '{list_file}' was not found.")
        raise
    return suffixes_to_copy

def build_suffix_map(source_folder: str, extension: str) -> Dict[str, List[str]]:
    suffix_map: Dict[str, List[str]] = {}
    
    logger.info(f"Building suffix map for '{source_folder}'...")

    for entry in os.scandir(source_folder):
        if entry.is_file() and entry.name.endswith(extension):
            filename = entry.name
            base_name = os.path.splitext(filename)[0]
            
            if len(base_name) >= 3:
                file_suffix = base_name[-3:]
                
                if file_suffix not in suffix_map:
                    suffix_map[file_suffix] = []
                suffix_map[file_suffix].append(filename)
                
    logger.info(f"Map built. Found {len(suffix_map)} unique suffixes in the source folder.")
    return suffix_map

def process_file_copy(
    filename: str, 
    source_folder: str, 
    destination_folder: str, 
) -> CopyResult:
    full_path = os.path.join(source_folder, filename)
    destination_path = os.path.join(destination_folder, filename)
    
    try:
        shutil.copy2(full_path, destination_path)
        logger.debug(f"Copied: {filename}") 
        return CopyResult.COPIED
    except Exception as e:
        logger.warning(f"Copy failed for {filename}: {e}")
        return CopyResult.MATCHED_BUT_FAILED_COPY

def copy_matching_files_suffix_first(
    suffixes: Set[str], 
    source_folder: str, 
    destination_folder: str, 
    extension: str = ".jpg"
) -> Dict[str, int]:
    stats = {
        "found": 0,  
        "copied": 0,
        "failed": 0
    }
    
    if not os.path.exists(source_folder):
        logger.error(f"Error: The source folder '{source_folder}' was not found.")
        raise FileNotFoundError(f"Source folder not found: {source_folder}")

    if not os.path.exists(destination_folder):
        os.makedirs(destination_folder)
        logger.info(f"Destination folder created: {destination_folder}")

    suffix_map = build_suffix_map(source_folder, extension)
    
    suffixes_to_process = [s for s in suffixes if s in suffix_map]
    
    if not suffixes_to_process:
        logger.warning("No files matched any of the provided suffixes in the source folder.")
        return stats

    logger.info(f"Starting copy based on {len(suffixes_to_process)} matched suffixes...")
    
    total_files_to_copy = sum(len(suffix_map.get(s, [])) for s in suffixes_to_process)
    pbar = tqdm(total=total_files_to_copy, desc="Processing Suffixes and Files")
    
    for target_suffix in suffixes:
        
        if target_suffix in suffix_map:
            
            matching_files = suffix_map[target_suffix]
            
            for filename in matching_files:
                result = process_file_copy(filename, source_folder, destination_folder)
                
                stats["found"] += 1
                if result == CopyResult.COPIED:
                    stats["copied"] += 1
                elif result == CopyResult.MATCHED_BUT_FAILED_COPY:
                    stats["failed"] += 1
                    
                pbar.update(1)

    pbar.close()
    return stats

def main():
    LIST_FILE = "file.txt"
    SOURCE_FOLDER = "folder1"
    DESTINATION_FOLDER = "folder2"
    FILE_EXTENSION = "NEF"
    
    logger.info("--- Starting File Copy Utility ---")
    
    suffixes_list: Set[str] = set()

    try:
        suffixes_list = read_suffixes_from_file(LIST_FILE)
        if not suffixes_list:
            logger.critical("Process aborted. No suffixes to search for.")
            return
    except (FileNotFoundError, Exception):
        return

    try:
        copy_stats = copy_matching_files_suffix_first(suffixes_list, SOURCE_FOLDER, DESTINATION_FOLDER, FILE_EXTENSION)
        
    except FileNotFoundError:
        return
    except Exception as e:
        logger.error(f"An unexpected error occurred during the copying process: {e}")
        return
    
    logger.info("\n--- Final Summary ---")
    logger.info(f"Total Suffixes Loaded: {len(suffixes_list)}")
    logger.info(f"Files Matched and Found: {copy_stats['found']}")
    logger.info(f"Files Successfully Copied: {copy_stats['copied']}")
    if copy_stats['failed'] > 0:
        logger.warning(f"Files Failed to Copy: {copy_stats['failed']}")
    logger.info("---------------------")
    logger.info("Process finished.")

if __name__ == "__main__":
    main()