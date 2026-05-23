import shutil
import os
import sys
from colorama import Fore, Style, init
from mysql_agent import db_ops
import asyncio
import glob
import subprocess
import json
import time

init(autoreset=True)

async def main():
    os.system("cls")
    print(Style.BRIGHT + Fore.LIGHTCYAN_EX + "Scafflux CLI v0.3.1" + Style.RESET_ALL)
    
    current_dir = os.getcwd()
    if getattr(sys, 'frozen', False):
        executable_dir = os.path.dirname(sys.executable)
    else:
        executable_dir = os.path.dirname(os.path.abspath(__file__))

    project_name = input(Fore.LIGHTWHITE_EX + "Enter the name of the project: " + Fore.LIGHTMAGENTA_EX)

    # Define source directories
    base_php_dir = os.path.join(executable_dir, "files", "php")
    utils_dir = os.path.join(executable_dir, "files", "util")

    # Validate PHP source directory existence
    if not os.path.exists(base_php_dir):
        print(Fore.LIGHTRED_EX + "Source PHP directory not found!")
        return

    print(Fore.LIGHTWHITE_EX + "Starting the scaffolding...")
    scaffold_time_start = time.time()
    # --- Frontend Initialization (React + TypeScript) ---
    print(Fore.LIGHTWHITE_EX + "Initializing the frontend (React TSX)...")
    try:
        # Package installing
        subprocess.run(["npm.cmd", "install", "-g", "create-vite@latest"], check=True)
        
        # Create Vite project with TypeScript template
        subprocess.run([
            "npm.cmd", "--yes", "create", "vite@latest", project_name, 
            "--", "--template", "react-ts", "--no-rolldown", "--no-interactive", "--yes"
        ], check=True)
        
        subprocess.run(["npm.cmd", "install"], cwd=project_name, check=True)
        
        # Tailwind & DaisyUI
        subprocess.run(["npm.cmd", "install", "-D", "tailwindcss", "@tailwindcss/vite"], cwd=project_name, check=True)
        subprocess.run(["npm.cmd", "install", "daisyui"], cwd=project_name, check=True)
        
        # Express & Proxy Middleware (for PHP integration)
        subprocess.run(["npm.cmd", "install", "express", "http-proxy-middleware"], cwd=project_name, check=True)

        # React Router
        subprocess.run(["npm.cmd", "install", "react-router-dom"], cwd=project_name, check=True)
        subprocess.run(["npm.cmd", "install", "-D", "@types/react-router-dom"], cwd=project_name, check=True)

        # vite.config.ts scaffolding for Tailwind
        # We inject the tailwindcss import at the top of the config file
        subprocess.run([
            "powershell", "-Command",
            "$lines = Get-Content vite.config.ts; "
            "$newLines = @(); "
            "$newLines += $lines[0]; "
            "$newLines += 'import tailwindcss from ''@tailwindcss/vite'''; "
            "$newLines += $lines[1..($lines.Length - 1)]; "
            "$newLines | Set-Content vite.config.ts"
        ], cwd=project_name, check=True)

        # src/index.css scaffolding for Tailwind + DaisyUI
        index_css_path = os.path.join(project_name, "src", "index.css")
        os.makedirs(os.path.dirname(index_css_path), exist_ok=True)
        with open(index_css_path, "w", encoding="utf-8") as f:
            f.write('@import "tailwindcss";\n')
            f.write('@plugin "daisyui";\n')
            #f.write('@import "tailwindcss";\n@plugin "daisyui";\n')

        # Inserting phpify.js to package.json scripts
        package_json_path = os.path.join(project_name, "package.json")
        with open(package_json_path, "r+", encoding="utf-8") as f:
            data = json.load(f)
            if "scripts" not in data:
                data["scripts"] = {}
            data["scripts"]["phpify"] = "node scripts/phpify.cjs"
            f.seek(0)
            json.dump(data, f, indent=2)
            f.truncate()
            
        print(Fore.LIGHTGREEN_EX + "React frontend successfully initialized!")
    except subprocess.CalledProcessError as e:
        print(Fore.LIGHTRED_EX + "Failed to fully initialize the frontend!\nReason: " + str(e))
        input(Fore.YELLOW + "\nPress Enter to exit...")
        sys.exit(1)

    # --- Backend Initialization (PHP) ---
    target_php_dir = os.path.join(current_dir, project_name, "src", "php")
    os.makedirs(target_php_dir, exist_ok=True)

    print(Fore.LIGHTWHITE_EX + "Initializing the backend (PHP)...")
    try:
        # Copy all contents from files/php directly to target
        for item in os.listdir(base_php_dir):
            src = os.path.join(base_php_dir, item)
            dst = os.path.join(target_php_dir, item)
            if os.path.isdir(src):
                shutil.copytree(src, dst, dirs_exist_ok=True)
            else:
                shutil.copy2(src, dst)

        # Update database name in db.php if it exists
        db_file = os.path.join(target_php_dir, "functions", "db.php")
        if os.path.exists(db_file):
            with open(db_file, "r", encoding="utf-8") as f:
                content = f.read()
            new_content = content.replace(
                "private $database_dev = 'tailmind_deneme';",
                f"private $database_dev = '{project_name}';"
            )
            with open(db_file, "w", encoding="utf-8") as f:
                f.write(new_content)

        # Initializing MySQL database
        print(Fore.LIGHTWHITE_EX + "Initializing the database (MySQL)...")
        db_ops(project_name, target_php_dir)
        
        # Clean up SQL dump files after import
        for db_file in glob.glob(os.path.join(target_php_dir, "*.sql")):
            os.remove(db_file)

        # Installing PHPMailer via Composer
        print(Fore.LIGHTWHITE_EX + "Installing PHPMailer via Composer...")
        try:
            result = subprocess.run(
                ["composer", "require", "phpmailer/phpmailer"], 
                cwd=target_php_dir, 
                check=True, 
                stdout=subprocess.PIPE, 
                stderr=subprocess.PIPE, 
                text=True, 
                shell=True
            )
            if result.returncode == 0:
                print(result.stdout)
            else:
                print(result.stderr)
        except subprocess.CalledProcessError:
            print(Fore.LIGHTRED_EX + "Composer installation failed. Please check your setup.")
            
        print(Fore.LIGHTGREEN_EX + "PHP backend successfully initialized!")
    except Exception as e:
        print(Fore.LIGHTRED_EX + str(e))
        input(Fore.YELLOW + "\nPress Enter to exit...")
        sys.exit(1)

    # --- Repository Initialization ---
    print(Fore.LIGHTWHITE_EX + "Starting the repo...")
    try:
        subprocess.run(["git", "init"], cwd=project_name, check=True)
    except subprocess.CalledProcessError as e:
        print(Fore.LIGHTRED_EX + "Failed to initialize the repo!\nReason: " + str(e))
        input(Fore.YELLOW + "\nPress Enter to exit...")
        sys.exit(1)

    # --- Project Utils Initialization ---
    target_root_dir = os.path.join(current_dir, project_name)
    print(Fore.LIGHTWHITE_EX + "Initializing utils...")
    try:
        if os.path.exists(utils_dir):
            for item in os.listdir(utils_dir):
                src = os.path.join(utils_dir, item)
                dst = os.path.join(target_root_dir, item)
                if os.path.isdir(src):
                    shutil.copytree(src, dst, dirs_exist_ok=True)
                else:
                    shutil.copy2(src, dst)
        else:
            print(Fore.LIGHTYELLOW_EX + "Utils directory not found, skipping.")
            
        print(Fore.LIGHTGREEN_EX + "Project successfully initialized! Happy coding, master :)")
        scaffold_time_end = time.time()
        scaffold_time = scaffold_time_end - scaffold_time_start
        print(f"{Fore.LIGHTGREEN_EX}Oh, and it took {scaffold_time:.2f} seconds :D{Style.RESET_ALL}")
    except Exception as e:
        print(Fore.LIGHTRED_EX + str(e))
        input(Fore.YELLOW + "\nPress Enter to exit...")
        sys.exit(1)

if __name__ == '__main__':
    asyncio.run(main())