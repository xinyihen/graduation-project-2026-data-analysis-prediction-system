#!/usr/bin/env python
"""
SQLite to MySQL Migration Tool

功能:
    - 读取 SQLite 数据库中的所有数据表
    - 生成 MySQL 兼容的 SQL 文件
    - SQL 文件可直接导入到 MySQL 数据库

使用方法:
    python sqlite2mysql.py
    或
    uv run sqlite2mysql.py
"""

import sys
import sqlite3
from pathlib import Path
from datetime import datetime


class SQLite2MySQL:
    """SQLite to MySQL conversion tool"""

    def __init__(self, sqlite_db_path, output_sql_path):
        """
        Initialize converter

        Args:
            sqlite_db_path: SQLite database file path
            output_sql_path: Output SQL file path
        """
        self.sqlite_db_path = sqlite_db_path
        self.output_sql_path = output_sql_path

    def sqlite_to_mysql_type(self, sqlite_type, column_name=None, sample_value=None):
        """
        Convert SQLite data type to MySQL data type

        Args:
            sqlite_type: SQLite data type
            column_name: Column name (to detect datetime fields)
            sample_value: Sample value to infer type

        Returns:
            MySQL data type
        """
        sqlite_type = sqlite_type.upper()

        # Check for datetime fields by column name patterns
        if column_name:
            col_lower = column_name.lower()
            datetime_patterns = [
                "date",
                "time",
                "applied",
                "created",
                "updated",
                "modified",
            ]
            if any(pattern in col_lower for pattern in datetime_patterns):
                # Check if sample value looks like datetime
                if sample_value and isinstance(sample_value, str):
                    # Django datetime format: 'YYYY-MM-DD HH:MM:SS.ffffff'
                    if (
                        len(sample_value) >= 10
                        and sample_value[4] == "-"
                        and sample_value[7] == "-"
                    ):
                        return "DATETIME(6)"  # Support microseconds

        # Type mapping
        type_map = {
            "INTEGER": "INT",
            "TEXT": "TEXT",
            "REAL": "DOUBLE",
            "BLOB": "BLOB",
            "NUMERIC": "DECIMAL",
            "DATE": "DATE",
            "DATETIME": "DATETIME",
            "TIMESTAMP": "TIMESTAMP",
        }

        # Check for VARCHAR
        if "VARCHAR" in sqlite_type or "CHAR" in sqlite_type:
            return sqlite_type

        # Check base type
        for sqlite_t, mysql_t in type_map.items():
            if sqlite_t in sqlite_type:
                return mysql_t

        # Default to TEXT
        return "TEXT"

    def convert(self):
        """
        Execute conversion

        Returns:
            bool: True if successful, False otherwise
        """
        try:
            print("[INFO] Starting conversion...")

            # Connect to SQLite database
            conn = sqlite3.connect(self.sqlite_db_path)
            cursor = conn.cursor()

            # Get all table names
            cursor.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';"
            )
            tables = cursor.fetchall()

            if not tables:
                print("[WARNING] No tables found in database")
                conn.close()
                return True

            print(f"[INFO] Found {len(tables)} tables")

            # Open output file
            with open(self.output_sql_path, "w", encoding="utf-8") as f:
                # Write header
                f.write("-- SQLite to MySQL Migration\n")
                f.write(
                    f"-- Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                )
                f.write("-- Source: SQLite\n")
                f.write("-- Target: MySQL\n\n")
                f.write("SET NAMES utf8mb4;\n")
                f.write("SET FOREIGN_KEY_CHECKS=0;\n")
                f.write("SET SQL_MODE='NO_AUTO_VALUE_ON_ZERO';\n")
                f.write("SET TIME_ZONE='+00:00';\n\n")

                # Process each table
                for (table_name,) in tables:
                    print(f"   Processing table: {table_name}")

                    # Get table structure
                    cursor.execute(f"PRAGMA table_info({table_name})")
                    columns = cursor.fetchall()

                    # Get sample data to infer types
                    cursor.execute(f"SELECT * FROM {table_name} LIMIT 1")
                    sample_row = cursor.fetchone()

                    # Generate CREATE TABLE statement
                    f.write(f"-- Table structure for {table_name}\n")
                    f.write(f"DROP TABLE IF EXISTS `{table_name}`;\n")
                    f.write(f"CREATE TABLE `{table_name}` (\n")

                    column_defs = []
                    primary_keys = []

                    for idx, col in enumerate(columns):
                        col_id, col_name, col_type, not_null, default_val, is_pk = col

                        # Get sample value for this column
                        sample_val = sample_row[idx] if sample_row else None

                        # Build column definition
                        mysql_type = self.sqlite_to_mysql_type(
                            col_type, col_name, sample_val
                        )
                        col_def = f"  `{col_name}` {mysql_type}"

                        # Add NOT NULL
                        if not_null:
                            col_def += " NOT NULL"

                        # Add DEFAULT
                        if default_val is not None:
                            col_def += f" DEFAULT {default_val}"

                        # Add AUTO_INCREMENT for INTEGER PRIMARY KEY
                        if is_pk and "INT" in col_type.upper():
                            col_def += " AUTO_INCREMENT"
                            primary_keys.append(col_name)
                        elif is_pk:
                            primary_keys.append(col_name)

                        column_defs.append(col_def)

                    # Add PRIMARY KEY constraint
                    if primary_keys:
                        column_defs.append(
                            f"  PRIMARY KEY (`{'`, `'.join(primary_keys)}`)"
                        )

                    f.write(",\n".join(column_defs))
                    f.write(
                        "\n) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;\n\n"
                    )

                    # Get table data
                    cursor.execute(f"SELECT * FROM {table_name}")
                    rows = cursor.fetchall()

                    if rows:
                        # Write INSERT statements
                        f.write(f"-- Table: {table_name}\n")
                        f.write(f"-- Records: {len(rows)}\n")

                        # Get column names
                        column_names = [col[1] for col in columns]
                        column_names_str = ", ".join(
                            f"`{name}`" for name in column_names
                        )

                        # Batch insert for better performance
                        batch_size = 100
                        for i in range(0, len(rows), batch_size):
                            batch = rows[i : i + batch_size]

                            for row in batch:
                                # Build INSERT statement
                                values = []
                                for value in row:
                                    if value is None:
                                        values.append("NULL")
                                    elif isinstance(value, bool):
                                        values.append("1" if value else "0")
                                    elif isinstance(value, (int, float)):
                                        values.append(str(value))
                                    else:
                                        # Escape special characters for MySQL
                                        escaped_value = (
                                            str(value)
                                            .replace("\\", "\\\\")
                                            .replace("'", "''")
                                            .replace("\n", "\\n")
                                            .replace("\r", "\\r")
                                        )
                                        values.append(f"'{escaped_value}'")

                                values_str = ", ".join(values)
                                f.write(
                                    f"INSERT INTO `{table_name}` ({column_names_str}) VALUES ({values_str});\n"
                                )

                        f.write("\n")
                    else:
                        f.write(f"-- Table: {table_name} (empty)\n\n")

                f.write("SET FOREIGN_KEY_CHECKS=1;\n")

            conn.close()
            print(f"[SUCCESS] Conversion completed: {len(tables)} tables processed")
            print(f"[SUCCESS] Output file: {self.output_sql_path}")
            return True

        except Exception as e:
            print(f"[ERROR] Error during conversion: {str(e)}")
            import traceback

            traceback.print_exc()
            return False


def main():
    """Main function"""
    print("\n" + "=" * 70)
    print("  SQLite to MySQL Data Migration Tool")
    print("=" * 70 + "\n")

    # Get project root directory (server directory, parent of tools)
    BASE_DIR = Path(__file__).resolve().parent.parent

    # SQLite database path
    sqlite_db = BASE_DIR / "db.sqlite3"

    # Output SQL file path
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_sql = BASE_DIR / f"migration_{timestamp}.sql"

    # Check if SQLite database exists
    if not sqlite_db.exists():
        print(f"[ERROR] SQLite database does not exist")
        print(f"   Path: {sqlite_db}")
        print(f"\n[TIP] Please ensure db.sqlite3 file exists in project root directory")
        return 1

    print(f"[INFO] Source database: {sqlite_db.name}")
    print(f"[INFO] Target file: {output_sql.name}")
    print()

    # Execute conversion
    converter = SQLite2MySQL(str(sqlite_db), str(output_sql))
    success = converter.convert()

    if success:
        print("\n[SUCCESS] Migration successful!\n")
        print("Next steps:")
        print("   1. Install and start MySQL database")
        print("   2. Create target database:")
        print("      CREATE DATABASE your_database CHARACTER SET utf8mb4;")
        print("   3. Import SQL file:")
        print(f"      mysql -u your_user -p your_database < {output_sql.name}")
        print("   4. Modify Django configuration file server/settings.py")
        print("   5. Run Django server test")
        print()
        return 0
    else:
        print("\n[ERROR] Migration failed!")
        return 1


if __name__ == "__main__":
    sys.exit(main())
