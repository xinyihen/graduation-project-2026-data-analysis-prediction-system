# History 模块字段过滤功能使用指南

## 概述

History 模块已支持完整的字段过滤、搜索和排序功能，允许您通过 URL 查询参数对历史记录进行精确筛选和检索。

## 可用字段

History 模型包含以下字段：
- `id`: 记录ID（整数）
- `input`: 输入内容（文本）
- `result`: 结果（文本）
- `image`: 图片文件
- `video`: 视频文件
- `comment`: 备注（文本）
- `datatime`: 创建时间（日期时间）

## 过滤功能

### 1. ID 过滤

**精确匹配**
```
GET /api/history/history/?id=1
```

**批量查询**
```
GET /api/history/history/?id__in=1,2,3
```

### 2. 文本字段过滤

文本字段包括：`input`、`result`、`comment`

**精确匹配**
```
GET /api/history/history/?input=测试输入
```

**模糊搜索（包含）**
```
GET /api/history/history/?input__icontains=测试
GET /api/history/history/?result__icontains=成功
GET /api/history/history/?comment__icontains=备注
```

### 3. 日期时间过滤

**精确匹配**
```
GET /api/history/history/?datatime=2024-12-04 15:30:00
```

**日期范围查询**
```
# 晚于指定时间
GET /api/history/history/?datatime__gt=2024-12-01

# 晚于等于指定时间
GET /api/history/history/?datatime__gte=2024-12-01

# 早于指定时间
GET /api/history/history/?datatime__lt=2024-12-31

# 早于等于指定时间
GET /api/history/history/?datatime__lte=2024-12-31
```

**按年月日过滤**
```
# 按年份
GET /api/history/history/?datatime__year=2024

# 按月份
GET /api/history/history/?datatime__month=12

# 按日期
GET /api/history/history/?datatime__day=4
```

### 4. 多条件组合过滤

```
# 查询输入包含"测试"且结果包含"成功"的记录
GET /api/history/history/?input__icontains=测试&result__icontains=成功

# 查询2024年12月的所有记录
GET /api/history/history/?datatime__year=2024&datatime__month=12

# 查询指定日期范围内的记录
GET /api/history/history/?datatime__gte=2024-12-01&datatime__lte=2024-12-31
```

## 搜索功能

使用 `search` 参数可以在多个字段中同时搜索：

```
# 在 input、result、comment 字段中搜索"测试"
GET /api/history/history/?search=测试
```

## 排序功能

### 单字段排序

**升序排序**
```
GET /api/history/history/?ordering=id
GET /api/history/history/?ordering=datatime
```

**降序排序**（字段名前加 `-`）
```
GET /api/history/history/?ordering=-id
GET /api/history/history/?ordering=-datatime
```

### 多字段排序

```
# 先按创建时间降序，再按ID升序
GET /api/history/history/?ordering=-datatime,id
```

## 综合示例

### 示例 1：查询最近7天的记录并按时间降序排列

```
GET /api/history/history/?datatime__gte=2024-11-27&ordering=-datatime
```

### 示例 2：搜索包含"算法"的记录

```
GET /api/history/history/?search=算法
```

### 示例 3：查询特定日期且输入包含"测试"的记录

```
GET /api/history/history/?datatime__year=2024&datatime__month=12&input__icontains=测试
```

### 示例 4：批量查询指定ID的记录

```
GET /api/history/history/?id__in=1,3,5,7&ordering=id
```

## 前端集成示例

### JavaScript (Fetch API)

```javascript
// 查询最近的记录
fetch('/api/history/history/?ordering=-datatime&limit=10')
  .then(response => response.json())
  .then(data => console.log(data));

// 搜索功能
const searchTerm = '测试';
fetch(`/api/history/history/?search=${encodeURIComponent(searchTerm)}`)
  .then(response => response.json())
  .then(data => console.log(data));

// 日期范围查询
const params = new URLSearchParams({
  'datatime__gte': '2024-12-01',
  'datatime__lte': '2024-12-31',
  'ordering': '-datatime'
});

fetch(`/api/history/history/?${params}`)
  .then(response => response.json())
  .then(data => console.log(data));
```

### JavaScript (Axios)

```javascript
import axios from 'axios';

// 基本查询
axios.get('/api/history/history/', {
  params: {
    ordering: '-datatime',
    limit: 10
  }
}).then(response => {
  console.log(response.data);
});

// 复杂查询
axios.get('/api/history/history/', {
  params: {
    'input__icontains': '测试',
    'datatime__year': 2024,
    'datatime__month': 12,
    'ordering': '-datatime'
  }
}).then(response => {
  console.log(response.data);
});
```

### Python (Requests)

```python
import requests
from datetime import datetime, timedelta

# 查询最近7天的记录
seven_days_ago = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
response = requests.get(
    'http://localhost:8000/api/history/history/',
    params={
        'datatime__gte': seven_days_ago,
        'ordering': '-datatime'
    }
)
print(response.json())

# 搜索功能
response = requests.get(
    'http://localhost:8000/api/history/history/',
    params={'search': '测试'}
)
print(response.json())

# 多条件查询
response = requests.get(
    'http://localhost:8000/api/history/history/',
    params={
        'input__icontains': '算法',
        'result__icontains': '成功',
        'datatime__year': 2024,
        'ordering': '-datatime'
    }
)
print(response.json())
```

## 分页参数

除了过滤和排序，还可以使用分页参数：

```
# 获取第1页，每页10条
GET /api/history/history/?page=1&page_size=10

# 结合过滤和分页
GET /api/history/history/?search=测试&ordering=-datatime&page=1&page_size=20
```

## 响应格式

成功响应格式：
```json
{
  "code": 0,
  "message": "Success",
  "data": [
    {
      "id": 1,
      "input": "测试输入",
      "result": "测试结果",
      "image": "/media/history/images/test.jpg",
      "video": null,
      "comment": "测试备注",
      "datatime": "2024-12-04 15:30:00"
    }
  ]
}
```

## 注意事项

1. **URL 编码**：包含特殊字符的参数值需要进行 URL 编码
2. **日期格式**：
   - 完整日期时间：`YYYY-MM-DD HH:MM:SS`
   - 仅日期：`YYYY-MM-DD`
3. **大小写**：使用 `icontains` 进行不区分大小写的搜索
4. **多值参数**：使用逗号分隔，如 `id__in=1,2,3`
5. **默认排序**：如不指定排序，默认按创建时间降序（`-datatime`）

## 常见查询场景

### 1. 获取今天的记录

```javascript
const today = new Date().toISOString().split('T')[0];
fetch(`/api/history/history/?datatime__gte=${today}`)
```

### 2. 获取最新的10条记录

```javascript
fetch('/api/history/history/?ordering=-datatime&page_size=10')
```

### 3. 搜索特定关键词

```javascript
fetch('/api/history/history/?search=关键词&ordering=-datatime')
```

### 4. 查询指定月份的记录

```javascript
fetch('/api/history/history/?datatime__year=2024&datatime__month=12')
```

## 故障排查

### 过滤不生效

1. 确认字段名拼写正确（注意是 `datatime` 不是 `datetime`）
2. 检查过滤语法是否正确
3. 确认 `django_filters` 已安装并添加到 `INSTALLED_APPS`

### 日期过滤返回空结果

1. 检查日期格式是否正确
2. 确认时区设置
3. 尝试使用日期范围而不是精确时间

## 更多资源

- [Django Filter 官方文档](https://django-filter.readthedocs.io/)
- [Django REST Framework 过滤文档](https://www.django-rest-framework.org/api-guide/filtering/)
- [History 模型定义](../history/models.py)
