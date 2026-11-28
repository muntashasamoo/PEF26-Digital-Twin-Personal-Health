"""
Creates the final course project submission ZIP archive.
Course: Software Engineering Course Project (PEF26)
Group: Muntasha Samoo (S24CSC011) & Zuhaib Rasool (S24CSC018)
"""
import os
import zipfile

def create_zip():
    zip_filename = "PEF26_Digital_Twin_Personal_Health_Submission.zip"
    if os.path.exists(zip_filename):
        os.remove(zip_filename)

    exclude_dirs = {'.pytest_cache', '__pycache__', '.git', '.idea', '.vscode'}
    exclude_extensions = {'.pyc', '.pyo', '.pyd', '.tmp'}

    count = 0
    with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk("."):
            # Exclude unwanted directories in-place
            dirs[:] = [d for d in dirs if d not in exclude_dirs and not d.startswith('.pytest')]

            for file in files:
                ext = os.path.splitext(file)[1].lower()
                if ext in exclude_extensions or file == zip_filename:
                    continue
                # Also exclude sqlite temp files
                if file.endswith(('-wal', '-shm')) or file == 'test_digital_twin.db':
                    continue

                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, ".")
                zipf.write(full_path, rel_path)
                count += 1

    file_size_mb = os.path.getsize(zip_filename) / (1024 * 1024)
    print(f"Submission ZIP created: {zip_filename}")
    print(f"Total files packaged: {count}")
    print(f"Archive size: {file_size_mb:.2f} MB")

if __name__ == '__main__':
    create_zip()
