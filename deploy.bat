@echo off
echo ========================================
echo  AdvanceCut - GitHub Deployment Helper
echo ========================================
echo.

REM Check if git is installed
git --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Git is not installed!
    echo.
    echo Please install Git from: https://git-scm.com/download/win
    echo.
    pause
    exit /b 1
)

echo [Step 1] Checking current directory...
echo Current folder: %CD%
echo.

REM Check if already initialized
if exist ".git" (
    echo Git repository already exists!
    echo.

    choice /C YN /M "Do you want to push changes to GitHub"
    if errorlevel 2 goto end
    if errorlevel 1 goto push_changes
) else (
    echo [Step 2] Initializing Git repository...
    git init
    echo.

    echo [Step 3] Adding all files...
    git add .
    echo.

    echo [Step 4] Creating first commit...
    git commit -m "Initial commit: AdvanceCut cloth cutting optimizer"
    echo.

    echo [Step 5] Setup GitHub remote...
    echo.
    echo IMPORTANT: You need to create a repository on GitHub first!
    echo Go to: https://github.com/new
    echo Create a PUBLIC repository named: cloth-cutting-optimizer
    echo.
    pause
    echo.

    set /p github_username="Enter your GitHub username: "
    set /p repo_name="Enter repository name (default: cloth-cutting-optimizer): "

    if "%repo_name%"=="" set repo_name=cloth-cutting-optimizer

    echo.
    echo Connecting to: https://github.com/%github_username%/%repo_name%.git
    echo.

    git remote add origin https://github.com/%github_username%/%repo_name%.git
    git branch -M main

    echo.
    echo [Step 6] Pushing to GitHub...
    echo You may be asked to login to GitHub...
    echo.

    git push -u origin main

    echo.
    echo ========================================
    echo SUCCESS! Code pushed to GitHub!
    echo ========================================
    echo.
    echo Next steps:
    echo 1. Go to: https://streamlit.io/cloud
    echo 2. Sign up with GitHub
    echo 3. Click "New app"
    echo 4. Select your repository: %github_username%/%repo_name%
    echo 5. Set Main file: app.py
    echo 6. Click Deploy!
    echo.
    goto end
)

:push_changes
echo [Pushing Changes]
echo.

set /p commit_msg="Enter commit message (e.g., 'Updated features'): "
if "%commit_msg%"=="" set commit_msg=Updated application

echo.
echo Adding changes...
git add .

echo Creating commit...
git commit -m "%commit_msg%"

echo Pushing to GitHub...
git push

echo.
echo ========================================
echo Changes pushed to GitHub!
echo ========================================
echo.
echo Streamlit will automatically redeploy your app!
echo Check: https://streamlit.io/cloud
echo.

:end
pause
