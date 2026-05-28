# 大数据模式开关
bigdata_use = False

# Hive 数据库配置
HIVE_CONFIG = {
    "host": "localhost",
    "port": 10000,
    "username": "hive",
    "password": "",
    "database": "default",
    "auth": "NONE",  # 认证方式: NONE, LDAP, KERBEROS
    "table": "dataset",  # 对应的Hive表名
}


def get_hive_connection():
    """
    获取 Hive 连接
    需要安装: pip install pyhive thrift
    """
    from pyhive import hive

    conn = hive.Connection(
        host=HIVE_CONFIG["host"],
        port=HIVE_CONFIG["port"],
        username=HIVE_CONFIG["username"],
        password=HIVE_CONFIG["password"],
        database=HIVE_CONFIG["database"],
        auth=HIVE_CONFIG["auth"],
    )
    return conn


def execute_hive_query(sql, params=None):
    """
    执行 Hive 查询并返回结果

    Args:
        sql: SQL 查询语句
        params: 查询参数（可选）

    Returns:
        查询结果列表
    """
    conn = get_hive_connection()
    cursor = conn.cursor()
    try:
        if params:
            cursor.execute(sql, params)
        else:
            cursor.execute(sql)
        columns = [desc[0] for desc in cursor.description] if cursor.description else []
        results = cursor.fetchall()
        # 转换为字典列表
        return [dict(zip(columns, row)) for row in results]
    finally:
        cursor.close()
        conn.close()


def get_hive_table():
    """获取配置的 Hive 表名"""
    return HIVE_CONFIG["table"]


# ============ Hive 数据查询方法 ============


def hive_get_all_data(fields=None):
    """
    从 Hive 获取所有数据

    Args:
        fields: 要查询的字段列表，None 表示查询所有字段

    Returns:
        数据列表
    """
    table = get_hive_table()
    if fields:
        field_str = ", ".join(fields)
    else:
        field_str = "*"
    sql = f"SELECT {field_str} FROM {table}"
    return execute_hive_query(sql)


def hive_get_data_by_fields(name_field, value_field, order_by=None):
    """
    从 Hive 获取指定字段的数据

    Args:
        name_field: 名称字段
        value_field: 值字段
        order_by: 排序字段

    Returns:
        数据列表
    """
    table = get_hive_table()
    sql = f"SELECT {name_field}, {value_field} FROM {table}"
    if order_by:
        sql += f" ORDER BY {order_by}"
    return execute_hive_query(sql)


def hive_get_grouped_data(
    name_field, value_field, group_field=None, group_value=None, order_by=None
):
    """
    从 Hive 获取分组数据

    Args:
        name_field: 名称字段
        value_field: 值字段
        group_field: 分组字段
        group_value: 分组值（用于过滤）
        order_by: 排序字段

    Returns:
        数据列表
    """
    table = get_hive_table()
    sql = f"SELECT {name_field}, {value_field} FROM {table}"
    if group_field and group_value is not None:
        sql += f" WHERE {group_field} = '{group_value}'"
    if order_by:
        sql += f" ORDER BY {order_by}"
    return execute_hive_query(sql)


def hive_get_aggregated_data(name_field, value_field, agg_func="SUM"):
    """
    从 Hive 获取聚合数据

    Args:
        name_field: 分组字段
        value_field: 聚合字段
        agg_func: 聚合函数 (SUM, AVG, COUNT, MAX, MIN)

    Returns:
        聚合结果列表
    """
    table = get_hive_table()
    sql = f"SELECT {name_field}, {agg_func}({value_field}) as total_value FROM {table} GROUP BY {name_field} ORDER BY {name_field}"
    return execute_hive_query(sql)


def hive_get_distinct_values(field):
    """
    从 Hive 获取字段的唯一值

    Args:
        field: 字段名

    Returns:
        唯一值列表
    """
    table = get_hive_table()
    sql = f"SELECT DISTINCT {field} FROM {table}"
    results = execute_hive_query(sql)
    return [row[field] for row in results if row.get(field)]


def hive_get_field_values_list(field, group_field=None, group_value=None):
    """
    从 Hive 获取字段值列表

    Args:
        field: 字段名
        group_field: 分组字段（可选）
        group_value: 分组值（可选）

    Returns:
        字段值列表
    """
    table = get_hive_table()
    sql = f"SELECT {field} FROM {table}"
    if group_field and group_value is not None:
        sql += f" WHERE {group_field} = '{group_value}'"
    results = execute_hive_query(sql)
    return [row[field] for row in results if row.get(field)]
