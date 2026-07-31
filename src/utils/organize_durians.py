import os
import shutil

def organize_durian_data(source_dir):
    # Set up destination directories
    base_target = os.path.join(source_dir, 'data', 'raw')
    folders = {
        'unripe': os.path.join(base_target, 'unripe'),
        'ripe': os.path.join(base_target, 'ripe'),
        'mid_ripe': os.path.join(base_target, 'mid_ripe')
    }
    
    # Create the directories if they don't exist
    for path in folders.values():
        os.makedirs(path, exist_ok=True)
        
    counts = {
        'unripe': 0, 
        'ripe': 0, 
        'mid_ripe': 0, 
        'Uncategorized': 0
    }
    
    print(f"Scanning directory: {source_dir} ...\n")
    
    # Check if there are any files to move before proceeding
    csv_files = [f for f in os.listdir(source_dir) if f.lower().endswith('.csv')]
    
    for filename in csv_files:
        file_path = os.path.join(source_dir, filename)
        
        # Skip if it is accidentally a directory
        if not os.path.isfile(file_path):
            continue
            
        name_lower = filename.lower()
        
        # Determine the category based on filename rules
        category = None
        if 'un_ripe' in name_lower or 'xanh' in name_lower or 'unripe' in name_lower:
            category = 'unripe'
        elif 'mid' in name_lower or 'vua' in name_lower:
            category = 'mid_ripe'
        elif ('ripe' in name_lower and 'un' not in name_lower) or 'chin' in name_lower:
            category = 'ripe'
            
        # Move the file and update the counter
        if category:
            target_path = os.path.join(folders[category], filename)
            
            # Use shutil.move to move the file
            shutil.move(file_path, target_path)
            counts[category] += 1
        else:
            counts['Uncategorized'] += 1

    # Print a clean, readable summary in the terminal
    print("=" * 45)
    print("📂 DURIAN DATA ORGANIZATION SUMMARY")
    print("=" * 45)
    print(f"✅ Moved to 'unripe'   : {counts['unripe']} files")
    print(f"✅ Moved to 'ripe'     : {counts['ripe']} files")
    print(f"✅ Moved to 'mid_ripe' : {counts['mid_ripe']} files")
    print("-" * 45)
    print(f"⚠️ Uncategorized .csv files : {counts['Uncategorized']} files left")
    print("=" * 45)
    print(f"Your files are now stored in: {base_target}\n")

if __name__ == "__main__":
    current_directory = os.getcwd()
    
    print("This script will organize durian .csv files into Data/Raw/[Xanh, Chin, Vua].")
    folder_path = input(f"Enter the directory to scan (Press Enter for current: {current_directory}): ").strip()
    
    scan_dir = folder_path if folder_path else current_directory
    scan_dir = scan_dir.strip('"\'')
    
    if os.path.isdir(scan_dir):
        organize_durian_data(scan_dir)
    else:
        print("❌ Invalid directory path.")
