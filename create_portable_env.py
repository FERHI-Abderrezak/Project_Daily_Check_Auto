#!/usr/bin/env python3
"""
Script to create a portable Python environment for VM deployment
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def create_portable_environment():
    """Create a portable Python environment with all dependencies."""
    print("🚀 Creating Portable Python Environment")
    print("=" * 50)
    
    # Get current project directory
    project_dir = Path(__file__).parent
    portable_dir = project_dir / "portable_env"
    
    print(f"📁 Project directory: {project_dir}")
    print(f"📦 Portable environment: {portable_dir}")
    
    # Create portable directory
    if portable_dir.exists():
        print("🗑️  Removing existing portable environment...")
        shutil.rmtree(portable_dir)
    
    portable_dir.mkdir(exist_ok=True)
    
    # Step 1: Create requirements.txt from current environment
    print("\n1️⃣ Creating requirements.txt from current environment...")
    try:
        result = subprocess.run([
            sys.executable, "-m", "pip", "freeze"
        ], capture_output=True, text=True, check=True)
        
        requirements_file = project_dir / "requirements.txt"
        with open(requirements_file, 'w') as f:
            f.write(result.stdout)
        
        print(f"✅ Requirements saved to: {requirements_file}")
        
        # Show key packages
        lines = result.stdout.split('\n')
        key_packages = ['pandas', 'matplotlib', 'reportlab', 'pywin32', 'teradatasql']
        print("📋 Key packages found:")
        for line in lines:
            if any(pkg in line.lower() for pkg in key_packages):
                print(f"   • {line}")
                
    except subprocess.CalledProcessError as e:
        print(f"❌ Error creating requirements: {e}")
        return False
    
    # Step 2: Download packages to portable directory
    print("\n2️⃣ Downloading packages for offline installation...")
    try:
        subprocess.run([
            sys.executable, "-m", "pip", "download",
            "-r", str(requirements_file),
            "-d", str(portable_dir / "packages"),
            "--platform", "win_amd64",
            "--only-binary=:all:",
            "--python-version", "3.11"
        ], check=True)
        
        print("✅ Packages downloaded successfully")
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Error downloading packages: {e}")
        print("🔄 Trying alternative download method...")
        
        # Alternative: download current packages
        try:
            subprocess.run([
                sys.executable, "-m", "pip", "download",
                "-r", str(requirements_file),
                "-d", str(portable_dir / "packages")
            ], check=True)
            print("✅ Packages downloaded with alternative method")
        except subprocess.CalledProcessError as e2:
            print(f"❌ Alternative method also failed: {e2}")
            return False
    
    # Step 3: Copy project files
    print("\n3️⃣ Copying project files...")
    
    project_files = [
        "*.py", "config.py", "requirements.txt"
    ]
    
    import glob
    for pattern in project_files:
        for file_path in glob.glob(str(project_dir / pattern)):
            file_name = Path(file_path).name
            if not file_name.startswith('create_portable') and not file_name.startswith('test_'):
                shutil.copy2(file_path, portable_dir / file_name)
                print(f"   📄 Copied: {file_name}")
    
    # Step 4: Create installation script for VM
    install_script = portable_dir / "install_on_vm.bat"
    with open(install_script, 'w') as f:
        f.write("""@echo off
echo Installing FileWatcher Daily Check on VM...
echo ===============================================

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.11+ first
    pause
    exit /b 1
)

echo Python found, proceeding with installation...

REM Install packages from local directory
echo Installing required packages...
python -m pip install --find-links packages --no-index --force-reinstall -r requirements.txt

if %errorlevel% neq 0 (
    echo ERROR: Failed to install packages
    pause
    exit /b 1
)

echo.
echo ✅ Installation completed successfully!
echo.
echo To run the application:
echo python main.py
echo.
pause
""")
    
    print(f"✅ Installation script created: {install_script}")
    
    # Step 5: Create README for VM deployment
    readme_file = portable_dir / "README_VM_DEPLOYMENT.txt"
    with open(readme_file, 'w') as f:
        f.write("""FileWatcher Daily Check - VM Deployment Guide
=============================================

This portable environment contains all necessary files and packages
to run the FileWatcher Daily Check application on a VM without internet access.

CONTENTS:
---------
📁 packages/        - All Python packages (wheels)
📄 *.py            - Application source code
📄 requirements.txt - Package requirements list
📄 install_on_vm.bat - Automated installation script
📄 README_VM_DEPLOYMENT.txt - This file

INSTALLATION ON VM:
-------------------
1. Copy this entire 'portable_env' folder to the VM
2. Ensure Python 3.11+ is installed on the VM
3. Run 'install_on_vm.bat' as Administrator
4. Wait for installation to complete

MANUAL INSTALLATION (if batch file fails):
-----------------------------------------
1. Open Command Prompt as Administrator
2. Navigate to the portable_env folder
3. Run: python -m pip install --find-links packages --no-index -r requirements.txt

RUNNING THE APPLICATION:
------------------------
1. Open Command Prompt
2. Navigate to the portable_env folder
3. Run: python main.py

REQUIREMENTS ON VM:
-------------------
- Windows 10/11 or Windows Server 2019+
- Python 3.11 or higher
- Microsoft Outlook installed and configured
- Network access to Teradata server (if using DB features)
- Network access to SSH server (if using Informatica features)

TROUBLESHOOTING:
---------------
- If packages fail to install, ensure you're running as Administrator
- If Outlook connection fails, ensure Outlook is installed and configured
- If Teradata connection fails, check network connectivity and credentials in config.py
- For SSH issues, verify the server details in config.py

CONFIGURATION:
--------------
Edit config.py to update:
- Database credentials
- SSH server details
- Outlook folder names
- File paths and settings

FIRST RUN:
----------
Run with: python main.py --test-only
This will test all connections without generating a report.

For support, contact the development team.
""")
    
    print(f"✅ README created: {readme_file}")
    
    # Step 6: Show summary
    print("\n📊 PORTABLE ENVIRONMENT SUMMARY:")
    print("=" * 50)
    
    # Count packages
    packages_dir = portable_dir / "packages"
    if packages_dir.exists():
        package_count = len(list(packages_dir.glob("*.whl"))) + len(list(packages_dir.glob("*.tar.gz")))
        print(f"📦 Packages downloaded: {package_count}")
    
    # Count Python files
    py_files = len(list(portable_dir.glob("*.py")))
    print(f"🐍 Python files: {py_files}")
    
    # Calculate total size
    total_size = sum(f.stat().st_size for f in portable_dir.rglob('*') if f.is_file())
    print(f"💾 Total size: {total_size / (1024*1024):.1f} MB")
    
    print(f"\n✅ Portable environment created at: {portable_dir}")
    print("\n🚀 NEXT STEPS:")
    print("1. Copy the 'portable_env' folder to your VM")
    print("2. Run 'install_on_vm.bat' on the VM")
    print("3. Configure settings in config.py")
    print("4. Test with: python main.py --test-only")
    
    return True

if __name__ == "__main__":
    try:
        success = create_portable_environment()
        if success:
            print("\n🎉 Portable environment creation completed!")
        else:
            print("\n❌ Portable environment creation failed!")
    except KeyboardInterrupt:
        print("\n\n⏹️ Operation cancelled by user")
    except Exception as e:
        print(f"\n💥 Unexpected error: {e}")
        import traceback
        traceback.print_exc()