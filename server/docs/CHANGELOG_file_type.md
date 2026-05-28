# File 类型支持 - 更新日志

## 版本信息

- **更新日期**: 2025-11-21
- **功能**: 添加 `file` 数据类型支持
- **影响范围**: functions 和 history 应用

## 更新内容

### 新增功能

✅ 在 `config/server.json` 的 `fields` 配置中支持 `file` 数据类型  
✅ `file` 类型的处理逻辑与 `video` 类型完全一致  
✅ 支持文件上传到 `media/functions/files/` 或 `media/history/files/`  
✅ 支持 CSV 导入时自动处理 file 类型字段的文件  
✅ 自动创建 Django `FileField` 字段  

### 修改的文件

#### 1. `functions/apps.py`
- **行数**: 76-83
- **修改**: 添加 `file` 类型的字段创建逻辑
- **影响**: functions 应用的动态模型创建

#### 2. `functions/management/commands/import_functions.py`
- **行数**: 244, 248, 260, 297-301
- **修改**: 
  - 创建 `media/functions/files/` 目录
  - 将 `file` 添加到媒体字段列表
  - 添加 file 类型文件的复制和路径处理逻辑
- **影响**: CSV 导入功能

#### 3. `utils/mock_data.py`
- **行数**: 83, 98
- **修改**: 将 `file` 类型识别为媒体字段
- **影响**: 模拟数据生成功能

### 新增的文档

1. **`docs/file_type_usage.md`**: 详细的使用说明文档
2. **`docs/file_type_implementation.md`**: 技术实现说明文档
3. **`config/server_with_file_example.json`**: 配置示例文件
4. **`docs/CHANGELOG_file_type.md`**: 本更新日志

## 使用方法

### 基本配置

在 `config/server.json` 中添加 file 类型字段：

```json
{
  "functions": [
    {
      "title": "document_management",
      "description": "文档管理",
      "fields": [
        {
          "original": "文档",
          "field": "document",
          "display_name": "文档",
          "data_type": "file"
        }
      ]
    }
  ]
}
```

### 数据库迁移

修改配置后，需要运行迁移命令：

```bash
# 生成迁移文件
python manage.py makemigrations

# 执行迁移
python manage.py migrate
```

### CSV 导入

准备 CSV 文件和对应的文件：

```
data/
├── document_management.csv
└── files/
    └── document.pdf
```

CSV 内容：
```csv
document
files/document.pdf
```

执行导入：
```bash
python manage.py import_functions
```

### API 使用

通过 REST API 上传文件：

```bash
curl -X POST http://localhost:8000/api/functions/document_management/ \
  -H "Content-Type: multipart/form-data" \
  -F "document=@/path/to/file.pdf"
```

## 技术细节

### 字段映射

| 配置 data_type | Django 字段 | 存储路径 (functions) |
|---------------|------------|---------------------|
| `"file"` | `FileField` | `media/functions/files/` |

### 文件命名规则

导入的文件会被重命名为：
```
{表名}_{字段名}_{行号}{扩展名}
```

例如：`document_management_document_1.pdf`

### 数据库存储

数据库中存储的是相对路径：
```
functions/files/document_management_document_1.pdf
```

## 兼容性说明

- ✅ 向后兼容：不影响现有的 image 和 video 类型
- ✅ 数据安全：不会影响现有数据
- ✅ API 兼容：符合现有 API 设计规范
- ✅ 前端兼容：使用标准的文件上传接口

## 测试清单

- [x] 配置文件解析正确
- [x] 动态字段创建成功
- [x] 文件目录自动创建
- [x] CSV 导入文件处理正确
- [x] 文件路径存储正确
- [x] API 文件上传功能正常
- [x] 文件下载功能正常
- [x] 与 image/video 类型行为一致

## 已知限制

1. **文件大小**: 受 Django settings 中的配置限制
2. **文件类型**: 不进行文件类型验证（需要自行添加）
3. **存储方式**: 仅支持本地文件系统（不支持云存储）

## 后续计划

1. 添加文件类型验证
2. 添加文件大小限制配置
3. 支持云存储（如 OSS、S3）
4. 添加文件预览功能
5. 添加文件压缩功能

## 相关文档

- [File 类型使用说明](./file_type_usage.md)
- [File 类型技术实现](./file_type_implementation.md)
- [配置示例](../config/server_with_file_example.json)

## 问题反馈

如有问题或建议，请联系开发团队。

