import time
import shutil
import os
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

SOURCE_FOLDER = "MyFiles"
BACKUP_FOLDER = "Backup"

os.makedirs(SOURCE_FOLDER, exist_ok=True)
os.makedirs(BACKUP_FOLDER, exist_ok=True)

class BackupHandler(FileSystemEventHandler):

    def is_ignored(self, filename):
        return filename.startswith("~$") or filename in ["desktop.ini", "Thumbs.db"]

    def safe_copy(self, src, dest):
        for i in range(5):
            try:
                time.sleep(1)  
                shutil.copy2(src, dest)
                return True
            except PermissionError:
                time.sleep(1)
        return False

    def on_created(self, event):
        if not event.is_directory:
            filename = os.path.basename(event.src_path)

            if self.is_ignored(filename):
                return

            dest = os.path.join(BACKUP_FOLDER, filename)

            if self.safe_copy(event.src_path, dest):
                print(f"Backup created: {filename}")
            else:
                print(f"Failed to backup: {filename}")

    def on_modified(self, event):
        if not event.is_directory:
            filename = os.path.basename(event.src_path)

            if self.is_ignored(filename):
                return

            dest = os.path.join(BACKUP_FOLDER, filename)

            if self.safe_copy(event.src_path, dest):
                print(f"Backup updated: {filename}")

    def on_deleted(self, event):
        if not event.is_directory:
            filename = os.path.basename(event.src_path)

            if self.is_ignored(filename):
                return

            backup_file = os.path.join(BACKUP_FOLDER, filename)
            restore_path = os.path.join(SOURCE_FOLDER, filename)

            if os.path.exists(backup_file):
                shutil.copy2(backup_file, restore_path)
                print(f"File restored: {filename}")
            else:
                print(f"No backup found for: {filename}")

event_handler = BackupHandler()
observer = Observer()
observer.schedule(event_handler, SOURCE_FOLDER, recursive=False)

observer.start()

print("Monitoring started...")

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    observer.stop()

observer.join()