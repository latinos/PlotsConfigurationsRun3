import os
import argparse

def main():
    parser = argparse.ArgumentParser(
        description="Replace electron and muon working points in files inside a folder"
    )
    parser.add_argument("folder_path", help="Path to the folder containing the files")
    parser.add_argument("ele_wp_initial", help="Initial electron WP")
    parser.add_argument("ele_wp_final", help="Final electron WP")
    parser.add_argument("mu_wp_initial", help="Initial muon WP")
    parser.add_argument("mu_wp_final", help="Final muon WP")

    args = parser.parse_args()

    folder_path = args.folder_path

    replacements = {
        args.ele_wp_initial: args.ele_wp_final,
        args.mu_wp_initial: args.mu_wp_final,
    }

    # Iterate over files in the folder
    for filename in os.listdir(folder_path):
        file_path = os.path.join(folder_path, filename)

        # Only modify text files
        if os.path.isfile(file_path) and (filename.endswith(".py") or filename.endswith(".sh")):
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            # Apply replacements
            for old_str, new_str in replacements.items():
                content = content.replace(old_str, new_str)

            # Write back the file
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content)

    print("Sostituzioni completate!")

if __name__ == "__main__":
    main()
