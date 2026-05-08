import os

# ignore list (folders + extensions)
IGNORE_DIRS = {".venv", "__pycache__", ".git", ".idea"}
IGNORE_EXTENSIONS = {".pyc", ".pyo", ".pyd", ".log", ".db-shm", ".db-wal"}

def generate_tree(startpath, output_file):
    with open(output_file, "w", encoding="utf-8") as f:
        for root, dirs, files in os.walk(startpath):
            # skip ignored directories
            dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]

            level = root.replace(startpath, "").count(os.sep)
            indent = "│   " * (level - 1) + ("├── " if level > 0 else "")
            f.write(f"{indent}{os.path.basename(root)}/\n")

            subindent = "│   " * level + "├── "
            for i, file in enumerate(files):
                # skip ignored files
                if any(file.endswith(ext) for ext in IGNORE_EXTENSIONS):
                    continue

                connector = "└── " if i == len(files) - 1 else "├── "
                f.write(f"{subindent[:-4]}{connector}{file}\n")


if __name__ == "__main__":
    project_root = os.path.abspath(os.path.dirname(__file__))  # current folder
    output_file = os.path.join(project_root, "project_structure.txt")

    print(f"📂 Generating CLEAN project structure for: {project_root}")
    generate_tree(project_root, output_file)
    print(f"✅ Clean project structure saved to: {output_file}")