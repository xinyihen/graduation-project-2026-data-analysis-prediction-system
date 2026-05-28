@echo on
cd /d "%~dp0"
call uv run manage.py makemigrations users
if exist "dataset\" (
    echo Dataset folder exists, executing makemigrations...
    call uv run manage.py makemigrations dataset
) else (
    echo Warning: Dataset folder does not exist, skipping dataset makemigrations
)
if exist "history\" (
    echo History folder exists, executing makemigrations...
    call uv run manage.py makemigrations history
) else (
    echo Warning: History folder does not exist, skipping history makemigrations
)
if exist "functions\" (
    echo Functions folder exists, executing makemigrations...
    call uv run manage.py makemigrations functions
) else (
    echo Warning: Functions folder does not exist, skipping functions makemigrations
)
call uv run manage.py migrate
if exist "dataset\" (
    echo Dataset folder exists, executing import_dataset...
    call uv run python manage.py import_dataset --skip-if-exists
) else (
    echo Warning: Dataset folder does not exist, skipping dataset import
)
if exist "functions\" (
    echo Functions folder exists, executing import_functions...
    call uv run python manage.py import_functions --skip-if-exists
) else (
    echo Warning: Functions folder does not exist, skipping functions import
)
call uv run manage.py shell -c "from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.create_superuser('admin', 'admin@admin.com', 'admin') if not User.objects.filter(username='admin').exists() else print('Admin user already exists')"
