from pathlib import Path
import time
import shutil
import os
from datetime import datetime, timedelta

# Configuration
ROOT_DIR = Path.home() / "Downloads"
NEW_FOLDER = ROOT_DIR / "NEW"
OLD_FOLDER = ROOT_DIR / "OLD"
ARCHIVE_FOLDER = ROOT_DIR / "ARCHIVE"

# Time thresholds in seconds
NEW_TO_OLD = 1 * 24 * 60 * 60      # 1 day
OLD_TO_ROOT = 2 * 24 * 60 * 60     # 2 days
ROOT_TO_ARCHIVE = 30 * 24 * 60 * 60  # 30 days

def setup_folders():
    """Create the necessary folder structure."""
    for folder in [NEW_FOLDER, OLD_FOLDER, ARCHIVE_FOLDER]:
        folder.mkdir(exist_ok=True)
        # Add hidden file to mark folder creation time
        marker = folder / ".folder_created"
        if not marker.exists():
            marker.touch()

def categorize_new_files():
    """Move any files in root Downloads to NEW folder and organize them."""
    now = time.time()
    
    for item in ROOT_DIR.iterdir():
        # Skip our special folders
        if item.name in ["NEW", "OLD", "ARCHIVE"]:
            continue
            
        if item.is_file():
            try:
                # Get file age (based on modification time)
                file_age = now - item.stat().st_mtime
                
                # If file is very new (less than 1 hour old), move to NEW folder
                if file_age < 3600:  # 1 hour grace period
                    # Create a folder for the file based on its type
                    file_ext = item.suffix.lower().lstrip('.')
                    file_ext = file_ext if file_ext else "other"
                    
                    # Create category folder in NEW
                    category_folder = NEW_FOLDER / file_ext
                    category_folder.mkdir(exist_ok=True)
                    
                    # Move file to category folder
                    dest = category_folder / item.name
                    # Handle duplicate names
                    counter = 1
                    while dest.exists():
                        name_stem = item.stem
                        dest = category_folder / f"{name_stem}_{counter}{item.suffix}"
                        counter += 1
                    
                    shutil.move(str(item), str(dest))
                    print(f"Moved new file to NEW/{file_ext}/: {item.name}")
                    
            except Exception as e:
                print(f"Error processing {item.name}: {e}")

def manage_new_folder():
    """Move items from NEW to OLD after 1 day."""
    now = time.time()
    
    if NEW_FOLDER.exists():
        for category in NEW_FOLDER.iterdir():
            if category.is_dir():
                for item in category.iterdir():
                    try:
                        item_age = now - item.stat().st_mtime
                        
                        if item_age > NEW_TO_OLD:
                            # Create corresponding category in OLD
                            old_category = OLD_FOLDER / category.name
                            old_category.mkdir(exist_ok=True)
                            
                            # Move item
                            dest = old_category / item.name
                            counter = 1
                            while dest.exists():
                                name_stem = item.stem
                                dest = old_category / f"{name_stem}_{counter}{item.suffix}"
                                counter += 1
                            
                            shutil.move(str(item), str(dest))
                            print(f"Moved from NEW to OLD: {item.name}")
                            
                    except Exception as e:
                        print(f"Error moving from NEW: {e}")
        
        # Remove empty category folders in NEW
        for category in NEW_FOLDER.iterdir():
            if category.is_dir() and not any(category.iterdir()):
                category.rmdir()

def manage_old_folder():
    """Move items from OLD to root Downloads after 2 days."""
    now = time.time()
    
    if OLD_FOLDER.exists():
        for category in OLD_FOLDER.iterdir():
            if category.is_dir():
                for item in category.iterdir():
                    try:
                        item_age = now - item.stat().st_mtime
                        
                        if item_age > OLD_TO_ROOT:
                            # Move to root Downloads
                            dest = ROOT_DIR / item.name
                            counter = 1
                            while dest.exists():
                                name_stem = item.stem
                                dest = ROOT_DIR / f"{name_stem}_{counter}{item.suffix}"
                                counter += 1
                            
                            shutil.move(str(item), str(dest))
                            print(f"Moved from OLD to root: {item.name}")
                            
                    except Exception as e:
                        print(f"Error moving from OLD: {e}")
        
        # Remove empty category folders in OLD
        for category in OLD_FOLDER.iterdir():
            if category.is_dir() and not any(category.iterdir()):
                category.rmdir()

def manage_root_folder():
    """Move items from root Downloads to ARCHIVE after 30 days."""
    now = time.time()
    
    for item in ROOT_DIR.iterdir():
        # Skip our special folders
        if item.name in ["NEW", "OLD", "ARCHIVE"]:
            continue
            
        try:
            if item.is_file():
                item_age = now - item.stat().st_mtime
                
                if item_age > ROOT_TO_ARCHIVE:
                    # Organize by file type in ARCHIVE
                    file_ext = item.suffix.lower().lstrip('.')
                    file_ext = file_ext if file_ext else "other"
                    
                    # Create year-month folder structure in ARCHIVE
                    file_time = datetime.fromtimestamp(item.stat().st_mtime)
                    year_month = file_time.strftime("%Y-%m")
                    
                    archive_category = ARCHIVE_FOLDER / file_ext / year_month
                    archive_category.mkdir(parents=True, exist_ok=True)
                    
                    # Move file
                    dest = archive_category / item.name
                    counter = 1
                    while dest.exists():
                        name_stem = item.stem
                        dest = archive_category / f"{name_stem}_{counter}{item.suffix}"
                        counter += 1
                    
                    shutil.move(str(item), str(dest))
                    print(f"Archived: {item.name}")
                    
        except Exception as e:
            print(f"Error archiving {item.name}: {e}")

def cleanup_empty_folders():
    """Remove empty folders from the system."""
    for folder in [NEW_FOLDER, OLD_FOLDER]:
        if folder.exists():
            for subfolder in folder.iterdir():
                if subfolder.is_dir() and not any(subfolder.iterdir()):
                    subfolder.rmdir()
            # Don't remove the main folders even if empty

def main():
    """Main workflow manager."""
    print("=" * 50)
    print(f"Starting automated file organization: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)
    
    # Setup folder structure
    setup_folders()
    
    # Step 1: Categorize new files into NEW folder
    print("\n[Step 1] Categorizing new files...")
    categorize_new_files()
    
    # Step 2: Move files from NEW to OLD after 1 day
    print("\n[Step 2] Managing NEW folder (1+ day old)...")
    manage_new_folder()
    
    # Step 3: Move files from OLD to root after 2 days
    print("\n[Step 3] Managing OLD folder (2+ days old)...")
    manage_old_folder()
    
    # Step 4: Archive files from root after 30 days
    print("\n[Step 4] Archiving old files (30+ days old)...")
    manage_root_folder()
    
    # Cleanup empty folders
    cleanup_empty_folders()
    
    print("\n" + "=" * 50)
    print("Organization complete!")
    print("=" * 50)
    
    # Show summary
    print(f"\nCurrent Status:")
    print(f"NEW folder: {sum(1 for _ in NEW_FOLDER.rglob('*') if _.is_file())} files")
    print(f"OLD folder: {sum(1 for _ in OLD_FOLDER.rglob('*') if _.is_file())} files")
    print(f"Root folder: {sum(1 for f in ROOT_DIR.iterdir() if f.is_file() and f.name not in ['NEW', 'OLD', 'ARCHIVE'])} files")
    print(f"ARCHIVE folder: {sum(1 for _ in ARCHIVE_FOLDER.rglob('*') if _.is_file())} files")

def schedule_organization():
    """Schedule this script to run periodically."""
    print("To run this automatically, you can:")
    print("1. Set up a Windows Task Scheduler task")
    print("2. Use cron job on Linux/Mac")
    print("3. Run it manually when needed")
    print("\nFor Windows Task Scheduler:")
    print(f"   Command: {sys.executable}")
    print(f"   Arguments: \"{__file__}\"")
    print("   Trigger: Daily or hourly")

if __name__ == "__main__":
    import sys
    main()
    
    # If run with --schedule flag, show scheduling info
    if len(sys.argv) > 1 and sys.argv[1] == "--schedule":
        schedule_organization()