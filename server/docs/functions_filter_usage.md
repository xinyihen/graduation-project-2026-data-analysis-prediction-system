# Functions 模块字段过滤功能使用指南

## 概述

Functions 模块现已支持完整的字段过滤功能，允许您通过 URL 查询参数对数据进行精确筛选、模糊搜索和排序。

## 功能特性

- ✅ 支持所有字段的过滤
- ✅ 根据字段类型自动配置过滤方式
- ✅ 支持排序功能
- ✅ 支持搜索功能（可配置）

## 过滤语法

### 基本过滤格式

```
GET /api/functions/{function_name}/?{field_name}__{lookup}={value}
```

### 字段类型与支持的过滤方式

#### 1. 字符串类型 (string, text)

| 过滤方式 | 说明 | 示例 |
|---------|------|------|
| `exact` | 精确匹配 | `?title__exact=测试文档` |
| `icontains` | 包含（不区分大小写）| `?title__icontains=文档` |
| `istartswith` | 以...开头（不区分大小写）| `?title__istartswith=测试` |
| `iendswith` | 以...结尾（不区分大小写）| `?title__iendswith=文档` |

**简化写法**：不加 `__lookup` 时默认为精确匹配
```
?title=测试文档  # 等同于 ?title__exact=测试文档
```

#### 2. 数字类型 (integer, number, float)

| 过滤方式 | 说明 | 示例 |
|---------|------|------|
| `exact` | 精确匹配 | `?price__exact=100` |
| `gt` | 大于 | `?price__gt=100` |
| `gte` | 大于等于 | `?price__gte=100` |
| `lt` | 小于 | `?price__lt=100` |
| `lte` | 小于等于 | `?price__lte=100` |

#### 3. 日期类型 (date, datetime)

| 过滤方式 | 说明 | 示例 |
|---------|------|------|
| `exact` | 精确匹配 | `?created_at__exact=2024-01-01` |
| `gt` | 晚于 | `?created_at__gt=2024-01-01` |
| `gte` | 晚于等于 | `?created_at__gte=2024-01-01` |
| `lt` | 早于 | `?created_at__lt=2024-01-01` |
| `lte` | 早于等于 | `?created_at__lte=2024-01-01` |
| `year` | 按年份 | `?created_at__year=2024` |
| `month` | 按月份 | `?created_at__month=1` |
| `day` | 按日期 | `?created_at__day=15` |

#### 4. 布尔类型 (boolean)

| 过滤方式 | 说明 | 示例 |
|---------|------|------|
| `exact` | 精确匹配 | `?is_active=true` 或 `?is_active=false` |

#### 5. ID 字段

| 过滤方式 | 说明 | 示例 |
|---------|------|------|
| `exact` | 精确匹配 | `?id=1` |
| `in` | 在列表中 | `?id__in=1,2,3` |

## 使用示例

### 示例 1：基本过滤

获取标题为"测试文档"的记录：
```
GET /api/functions/default_function/?title=测试文档
```

### 示例 2：模糊搜索

获取标题包含"文档"的所有记录：
```
GET /api/functions/default_function/?title__icontains=文档
```

### 示例 3：多条件组合

获取文档类型为"PDF"且标题包含"测试"的记录：
```
GET /api/functions/default_function/?doc_type=PDF&title__icontains=测试
```

### 示例 4：ID 批量查询

获取 ID 为 1、2、3 的记录：
```
GET /api/functions/default_function/?id__in=1,2,3
```

### 示例 5：排序

按 ID 降序排列：
```
GET /api/functions/default_function/?ordering=-id
```

按标题升序排列：
```
GET /api/functions/default_function/?ordering=title
```

多字段排序（先按标题升序，再按 ID 降序）：
```
GET /api/functions/default_function/?ordering=title,-id
```

### 示例 6：组合过滤与排序

获取标题包含"文档"的记录，并按 ID 降序排列：
```
GET /api/functions/default_function/?title__icontains=文档&ordering=-id
```

## 前端集成示例

### JavaScript (Fetch API)

```javascript
// 基本过滤
fetch('/api/functions/default_function/?title__icontains=文档')
  .then(response => response.json())
  .then(data => console.log(data));

// 多条件过滤
const params = new URLSearchParams({
  'doc_type': 'PDF',
  'title__icontains': '测试',
  'ordering': '-id'
});

fetch(`/api/functions/default_function/?${params}`)
  .then(response => response.json())
  .then(data => console.log(data));
```

### JavaScript (Axios)

```javascript
import axios from 'axios';

// 基本过滤
axios.get('/api/functions/default_function/', {
  params: {
    title__icontains: '文档'
  }
}).then(response => {
  console.log(response.data);
});

// 多条件过滤
axios.get('/api/functions/default_function/', {
  params: {
    doc_type: 'PDF',
    title__icontains: '测试',
    ordering: '-id'
  }
}).then(response => {
  console.log(response.data);
});
```

### Python (Requests)

```python
import requests

# 基本过滤
response = requests.get(
    'http://localhost:8000/api/functions/default_function/',
    params={'title__icontains': '文档'}
)
print(response.json())

# 多条件过滤
response = requests.get(
    'http://localhost:8000/api/functions/default_function/',
    params={
        'doc_type': 'PDF',
        'title__icontains': '测试',
        'ordering': '-id'
    }
)
print(response.json())
```

## 注意事项

1. **URL 编码**：如果过滤值包含特殊字符，需要进行 URL 编码
2. **大小写敏感**：
   - 使用 `icontains`、`istartswith`、`iendswith` 不区分大小写
   - 使用 `exact`、`contains`、`startswith`、`endswith` 区分大小写
3. **日期格式**：日期应使用 ISO 8601 格式（YYYY-MM-DD）
4. **布尔值**：使用 `true`/`false` 或 `1`/`0`
5. **文件字段限制**：文件（file）和图片（image）类型字段不支持过滤功能，因为 django-filter 不支持这些类型

## 安装依赖

如果您是新部署项目，请确保安装了 `django-filter` 包：

```bash
# 使用 uv
uv sync

# 或使用 pip
pip install django-filter>=24.0
```

## 配置说明

过滤功能已自动配置，无需额外设置。如需自定义，可在 `functions/api_views.py` 中修改：

- `create_filterset_for_model()`: 配置字段过滤规则
- `create_model_viewset()`: 配置过滤后端和排序选项

## 故障排查

### 过滤不生效

1. 确认 `django_filters` 已添加到 `INSTALLED_APPS`
2. 确认字段名称正确
3. 检查过滤语法是否正确

### 返回空结果

1. 检查过滤条件是否过于严格
2. 确认数据库中存在符合条件的数据
3. 检查字段类型是否匹配

## 更多资源

- [Django Filter 官方文档](https://django-filter.readthedocs.io/)
- [Django REST Framework 过滤文档](https://www.django-rest-framework.org/api-guide/filtering/)
