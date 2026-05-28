# File 类型实现说明

## 修改概述

本次修改为 `config/server.json` 中的 `fields` 添加了 `file` 数据类型支持，其处理逻辑与 `video` 类型完全相同。

## 修改的文件

### 1. functions/apps.py

**位置**: 第 76-83 行

**修改内容**: 在动态字段创建逻辑中添加了 `file` 类型的处理

```python
elif field_type == "file":
    field = models.FileField(
        upload_to="functions/files/",
        verbose_name=field_config["display_name"],
        blank=True,
        null=True,
        help_text=f"上传的{field_config['display_name']}文件",
    )
```

**作用**: 当在 `config/server.json` 的 `functions[].fields` 中定义 `data_type: "file"` 时，会自动创建一个 `FileField` 字段，文件上传到 `media/functions/files/` 目录。

### 2. functions/management/commands/import_functions.py

**修改位置 1**: 第 244 行

**修改内容**: 创建 files 目录

```python
media_files_dir = os.path.join(media_functions_dir, "files")
```

**修改位置 2**: 第 248 行

**修改内容**: 确保 files 目录存在

```python
os.makedirs(media_files_dir, exist_ok=True)
```

**修改位置 3**: 第 260 行

**修改内容**: 将 file 类型添加到媒体字段列表

```python
is_media_field = field_type in ["image", "video", "file"]
```

**修改位置 4**: 第 297-301 行

**修改内容**: 添加 file 类型的文件处理逻辑

```python
elif field_type == "file":
    target_path = os.path.join(
        media_files_dir, target_filename
    )
    relative_path = f"functions/files/{target_filename}"
```

**作用**: 在导入 CSV 数据时，自动处理 file 类型字段的文件：
- 从 CSV 同级目录查找文件
- 复制文件到 `media/functions/files/` 目录
- 在数据库中存储相对路径

### 3. utils/mock_data.py

**位置**: 第 83 行（注释）和第 98 行

**修改内容**: 

```python
media_fields = []  # image/video/file字段

# ...

elif data_type in ["image", "video", "file"]:
    media_fields.append(field_name)
```

**作用**: 在生成模拟数据时，将 file 类型字段识别为媒体字段，不生成文本内容。

## 技术实现细节

### 字段类型映射

| 配置中的 data_type | Django 模型字段 | 上传目录 (functions) | 上传目录 (history) |
|-------------------|----------------|---------------------|-------------------|
| `"image"` | `ImageField` | `functions/images/` | `history/images/` |
| `"video"` | `FileField` | `functions/videos/` | `history/videos/` |
| `"file"` | `FileField` | `functions/files/` | `history/files/` |

### 文件导入流程

1. **读取 CSV**: 解析 CSV 文件，识别 file 类型字段
2. **查找文件**: 在 CSV 同级目录查找文件（支持相对路径和文件名）
3. **复制文件**: 将文件复制到 `media/functions/files/` 目录
4. **重命名**: 文件重命名为 `{表名}_{字段名}_{行号}{扩展名}`
5. **存储路径**: 在数据库中存储相对路径 `functions/files/xxx.ext`

### 序列化器处理

由于使用了动态序列化器创建机制，file 类型字段会自动被处理为 `FileField`，支持：
- 文件上传（multipart/form-data）
- 文件 URL 返回
- 文件下载

## 使用示例

### 在 functions 中使用

```json
{
  "functions": [
    {
      "title": "document_management",
      "description": "文档管理",
      "fields": [
        {
          "original": "标题",
          "field": "title",
          "display_name": "标题",
          "data_type": "string"
        },
        {
          "original": "PDF文档",
          "field": "pdf_file",
          "display_name": "PDF文档",
          "data_type": "file"
        },
        {
          "original": "Word文档",
          "field": "word_file",
          "display_name": "Word文档",
          "data_type": "file"
        }
      ]
    }
  ]
}
```

### CSV 导入示例

**document_management.csv**:
```csv
title,pdf_file,word_file
文档1,files/doc1.pdf,files/doc1.docx
文档2,doc2.pdf,doc2.docx
```

**目录结构**:
```
data/
├── document_management.csv
├── files/
│   ├── doc1.pdf
│   └── doc1.docx
├── doc2.pdf
└── doc2.docx
```

**导入后的文件路径**:
- `media/functions/files/document_management_pdf_file_1.pdf`
- `media/functions/files/document_management_word_file_1.docx`
- `media/functions/files/document_management_pdf_file_2.pdf`
- `media/functions/files/document_management_word_file_2.docx`

## 与 video 类型的一致性

file 类型的实现完全遵循 video 类型的处理逻辑：

1. **模型字段**: 都使用 `FileField`
2. **文件存储**: 都有独立的子目录（videos/ 和 files/）
3. **导入逻辑**: 文件查找、复制、重命名逻辑完全相同
4. **序列化器**: 自动处理为 `FileField`
5. **API 支持**: 支持文件上传和下载

## 测试建议

1. **配置测试**: 在 `config/server.json` 中添加 file 类型字段
2. **模型测试**: 运行 `python manage.py makemigrations` 和 `python manage.py migrate`
3. **导入测试**: 准备测试 CSV 和文件，运行 `python manage.py import_functions`
4. **API 测试**: 通过 Swagger UI 测试文件上传和下载
5. **前端测试**: 在前端测试文件上传功能

## 注意事项

1. **文件大小**: 确保 Django settings 中配置了合适的文件大小限制
2. **文件类型**: 建议添加文件类型验证（如只允许 PDF、Word 等）
3. **存储空间**: 监控服务器存储空间，定期清理无用文件
4. **安全性**: 对上传的文件进行安全检查，防止恶意文件
5. **备份**: 定期备份 media 目录中的文件

## 兼容性

- ✅ 与现有的 image 和 video 类型完全兼容
- ✅ 不影响现有功能和数据
- ✅ 支持动态字段创建机制
- ✅ 支持 CSV 导入功能
- ✅ 支持 REST API 操作

## 后续优化建议

1. **文件类型验证**: 添加文件扩展名和 MIME 类型验证
2. **文件大小限制**: 为不同类型的文件设置不同的大小限制
3. **文件预览**: 为常见文件类型（PDF、图片等）添加预览功能
4. **文件压缩**: 对大文件自动压缩以节省存储空间
5. **CDN 支持**: 将文件存储到 CDN 以提高访问速度

