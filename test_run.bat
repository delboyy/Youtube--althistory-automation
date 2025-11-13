@echo off
REM Quick test runner script
echo Checking environment variables...
python -c "import os; from dotenv import load_dotenv; load_dotenv(); keys = ['OPENAI_API_KEY', 'PEXELS_API_KEY', 'PIXABAY_API_KEY', 'YOUTUBE_CLIENT_ID', 'YOUTUBE_CLIENT_SECRET']; missing = [k for k in keys if not os.getenv(k) or 'your_' in str(os.getenv(k, '')).lower()]; print('All keys present!' if not missing else f'Missing: {missing}')" 2>nul || echo "Note: Run from venv or install python-dotenv"

echo.
echo To run tests:
echo   1. Activate venv: .venv\Scripts\activate
echo   2. Run test: python scripts\test_pipeline.py
echo   3. Test thumbnail: python scripts\test_thumbnail.py
pause

