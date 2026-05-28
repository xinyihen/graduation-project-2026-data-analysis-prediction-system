@echo off
chcp 65001 >nul
echo ========================================
echo Django API Export Tool
echo ========================================

:: Detect Django application
set API_BASE=http://localhost:12340
set SCHEMA_URL=%API_BASE%/swagger/

echo Detecting Django application...
echo Target URL: %SCHEMA_URL%

curl -s --connect-timeout 3 %SCHEMA_URL% >nul 2>&1
if errorlevel 1 (
    echo ERROR: Cannot connect to %SCHEMA_URL%
    echo Please ensure the Django application is running and Swagger is enabled
    pause
    exit /b 1
)

echo Application detected successfully

:start_export
echo.
echo Starting export...
echo Schema URL: %SCHEMA_URL%
echo.

:: Export API Schema JSON
echo [1/2] Exporting API Schema JSON...
curl -s %SCHEMA_URL% -H "Accept: application/json" -o api-schema.json
if errorlevel 1 (
    echo ERROR: Export failed
    pause
    exit /b 1
)

:: Check file size
for %%F in (api-schema.json) do if %%~zF LSS 50 (
    echo ERROR: Schema data is invalid or empty
    echo Trying different Accept header...
    curl -s %SCHEMA_URL% -o api-schema.json
)

echo Successfully exported: api-schema.json

:: Generate API index
echo.
echo [2/2] Generating API index...

:: Create Python script to extract index
echo import json > extract_django_index.py
echo import sys >> extract_django_index.py
echo from datetime import datetime >> extract_django_index.py
echo. >> extract_django_index.py
echo def extract_from_swagger2(data): >> extract_django_index.py
echo     """Handle Swagger 2.0 format""" >> extract_django_index.py
echo     count = 0 >> extract_django_index.py
echo     results = [] >> extract_django_index.py
echo     paths = data.get("paths", {}) >> extract_django_index.py
echo. >> extract_django_index.py
echo     for path, methods in paths.items(): >> extract_django_index.py
echo         for method, info in methods.items(): >> extract_django_index.py
echo             # Skip parameters key >> extract_django_index.py
echo             if method == "parameters": >> extract_django_index.py
echo                 continue >> extract_django_index.py
echo. >> extract_django_index.py
echo             count += 1 >> extract_django_index.py
echo             method_upper = method.upper() >> extract_django_index.py
echo             summary = info.get("summary", info.get("description", "No description")) >> extract_django_index.py
echo             tags = info.get("tags", ["Uncategorized"]) >> extract_django_index.py
echo             tag_str = tags[0] if tags else "Uncategorized" >> extract_django_index.py
echo             json_location = f"paths['{path}']['{method}']" >> extract_django_index.py
echo. >> extract_django_index.py
echo             results.append({ >> extract_django_index.py
echo                 "count": count, >> extract_django_index.py
echo                 "method": method_upper, >> extract_django_index.py
echo                 "path": path, >> extract_django_index.py
echo                 "summary": summary, >> extract_django_index.py
echo                 "tag": tag_str, >> extract_django_index.py
echo                 "json_location": json_location >> extract_django_index.py
echo             }) >> extract_django_index.py
echo. >> extract_django_index.py
echo     return results, count >> extract_django_index.py
echo. >> extract_django_index.py
echo try: >> extract_django_index.py
echo     with open("api-schema.json", "r", encoding="utf-8") as f: >> extract_django_index.py
echo         data = json.load(f) >> extract_django_index.py
echo. >> extract_django_index.py
echo     # Extract API information >> extract_django_index.py
echo     results, count = extract_from_swagger2(data) >> extract_django_index.py
echo. >> extract_django_index.py
echo     if count == 0: >> extract_django_index.py
echo         print("ERROR: Could not extract API information from schema") >> extract_django_index.py
echo         print("Schema data structure:") >> extract_django_index.py
echo         print(f"Type: {type(data)}") >> extract_django_index.py
echo         if isinstance(data, dict): >> extract_django_index.py
echo             print(f"Main keys: {list(data.keys())[:10]}") >> extract_django_index.py
echo         sys.exit(1) >> extract_django_index.py
echo. >> extract_django_index.py
echo     # Generate index file >> extract_django_index.py
echo     with open("api-index.txt", "w", encoding="utf-8") as f: >> extract_django_index.py
echo         f.write("=========================================\n") >> extract_django_index.py
echo         f.write("Django API Index\n") >> extract_django_index.py
echo         f.write(f"Export Time: {datetime.now().strftime('%%Y-%%m-%%d %%H:%%M:%%S')}\n") >> extract_django_index.py
echo         f.write(f"Server: %API_BASE%\n") >> extract_django_index.py
echo         f.write("=========================================\n\n") >> extract_django_index.py
echo. >> extract_django_index.py
echo         for result in results: >> extract_django_index.py
echo             f.write(f"[{result['count']}] {result['method']} {result['path']}\n") >> extract_django_index.py
echo             f.write(f"    Summary: {result['summary']}\n") >> extract_django_index.py
echo             f.write(f"    Tag: {result['tag']}\n") >> extract_django_index.py
echo             f.write(f"    JSON Location: {result['json_location']}\n\n") >> extract_django_index.py
echo. >> extract_django_index.py
echo         f.write("=========================================\n") >> extract_django_index.py
echo         f.write(f"Total: {count} APIs\n") >> extract_django_index.py
echo         f.write("=========================================\n") >> extract_django_index.py
echo. >> extract_django_index.py
echo     print("API index generated successfully") >> extract_django_index.py
echo. >> extract_django_index.py
echo except Exception as e: >> extract_django_index.py
echo     print(f"ERROR: Processing failed - {e}") >> extract_django_index.py
echo     import traceback >> extract_django_index.py
echo     traceback.print_exc() >> extract_django_index.py
echo     sys.exit(1) >> extract_django_index.py

:: Run Python script
python extract_django_index.py
if errorlevel 1 (
    echo ERROR: Index generation failed
    echo But Schema JSON file has been exported successfully
    echo Please check api-schema.json file content
)

:: Clean up temporary files
if exist extract_django_index.py del extract_django_index.py

echo.
echo ========================================
echo Export completed!
echo ========================================
echo Generated files:
if exist api-schema.json (
    for %%F in (api-schema.json) do echo   api-schema.json: %%~zF bytes
)
if exist api-index.txt (
    for %%F in (api-index.txt) do echo   api-index.txt: %%~zF bytes
)
echo.
echo File descriptions:
echo   1. api-schema.json - Django API Schema documentation
echo   2. api-index.txt - API index list
echo.
echo Possible API documentation URLs:
echo   - %API_BASE%/swagger/ (Swagger UI)
echo   - %API_BASE%/redoc/ (ReDoc)
echo   - %API_BASE%/api/schema/ (Raw Schema)
echo.
pause
