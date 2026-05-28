# File 类型使用说明

本文档说明如何在 `config/server.json` 中使用 `file` 数据类型。

## 概述

`file` 类型的处理逻辑与 `video` 类型完全相同，用于上传和存储各种文件（如 PDF、Word、Excel 等）。

## 支持的位置

`file` 类型可以在以下配置中使用：

1. **history.fields** - 历史记录字段
2. **functions[].fields** - 功能模块字段

## 配置示例

### 1. 在 history 中使用 file 类型

```json
{
  "history": {
    "enable": true,
    "title": "history",
    "description": "检测记录",
    "fields": [
      {
        "original": "输入",
        "field": "input",
        "display_name": "输入",
        "data_type": "string"
      },
      {
        "original": "附件",
        "field": "attachment",
        "display_name": "附件",
        "data_type": "file"
      }
    ]
  }
}
```

### 2. 在 functions 中使用 file 类型

```json
{
  "functions": [
    {
      "title": "pet",
      "description": "宠物及宠物用品",
      "fields": [
        {
          "original": "标题",
          "field": "title",
          "display_name": "标题",
          "data_type": "string"
        },
        {
          "original": "文档",
          "field": "document",
          "display_name": "文档",
          "data_type": "file"
        },
        {
          "original": "图片",
          "field": "image",
          "display_name": "图片",
          "data_type": "image"
        },
        {
          "original": "视频",
          "field": "video",
          "display_name": "视频",
          "data_type": "video"
        }
      ]
    }
  ]
}
```

## 技术实现

### 1. 模型字段

`file` 类型会被转换为 Django 的 `FileField`：

```python
field = models.FileField(
    upload_to="functions/files/",  # 或 "history/files/"
    verbose_name=field_config["display_name"],
    blank=True,
    null=True,
    help_text=f"上传的{field_config['display_name']}文件",
)
```

### 2. 文件存储路径

- **functions 应用**: `media/functions/files/`
- **history 应用**: `media/history/files/`

### 3. 文件导入

使用 `import_functions` 命令导入 CSV 数据时，`file` 类型字段的文件会被自动复制到对应的 media 目录：

```bash
python manage.py import_functions
```

文件路径处理逻辑：
- 如果 CSV 中的值是相对路径（如 `files/document.pdf`），会在 CSV 同级目录查找
- 如果是文件名（如 `document.pdf`），会在 CSV 同级目录查找
- 文件会被复制到 `media/functions/files/` 目录
- 数据库中存储的是相对路径：`functions/files/pet_document_1.pdf`

### 4. 序列化器

`file` 类型字段会被自动处理为 `FileField`，支持文件上传和下载。

## 与 video 类型的对比

| 特性 | video 类型 | file 类型 |
|------|-----------|----------|
| Django 字段类型 | FileField | FileField |
| 存储目录 (functions) | `media/functions/videos/` | `media/functions/files/` |
| 存储目录 (history) | `media/history/videos/` | `media/history/files/` |
| 序列化器字段 | FileField | FileField |
| 支持的文件格式 | 主要用于视频文件 | 所有文件类型 |

## 使用场景

`file` 类型适用于以下场景：

1. **文档管理**: 上传 PDF、Word、Excel 等文档
2. **附件存储**: 存储各种类型的附件文件
3. **数据文件**: 上传 CSV、JSON、XML 等数据文件
4. **压缩包**: 上传 ZIP、RAR 等压缩文件
5. **其他文件**: 任何需要存储的文件类型

## 注意事项

1. **文件大小限制**: 请在 Django settings 中配置 `DATA_UPLOAD_MAX_MEMORY_SIZE` 和 `FILE_UPLOAD_MAX_MEMORY_SIZE`
2. **文件类型验证**: 建议在前端或后端添加文件类型验证
3. **存储空间**: 确保服务器有足够的存储空间
4. **安全性**: 对上传的文件进行安全检查，防止恶意文件上传

## 完整配置示例

```json
{
  "users": {
    "roles": [
      {
        "id": "admin",
        "display_name": "管理员"
      },
      {
        "id": "user",
        "display_name": "用户"
      }
    ]
  },
  "dataset": {
    "enable": true,
    "type": "csv",
    "name": "xxx.csv",
    "source": "https://www.baidu.com"
  },
  "history": {
    "enable": true,
    "title": "history",
    "description": "检测记录",
    "fields": [
      {
        "original": "输入",
        "field": "input",
        "display_name": "输入",
        "data_type": "string"
      },
      {
        "original": "结果",
        "field": "result",
        "display_name": "结果",
        "data_type": "string"
      },
      {
        "original": "图片",
        "field": "image",
        "display_name": "图片",
        "data_type": "image"
      },
      {
        "original": "视频",
        "field": "video",
        "display_name": "视频",
        "data_type": "video"
      },
      {
        "original": "附件",
        "field": "attachment",
        "display_name": "附件",
        "data_type": "file"
      },
      {
        "original": "备注",
        "field": "comment",
        "display_name": "备注",
        "data_type": "string"
      },
      {
        "original": "创建时间",
        "field": "datatime",
        "display_name": "创建时间",
        "data_type": "string"
      }
    ]
  },
  "functions": [
    {
      "title": "pet",
      "description": "宠物及宠物用品",
      "fields": [
        {
          "original": "标题",
          "field": "title",
          "display_name": "标题",
          "data_type": "string"
        },
        {
          "original": "图片",
          "field": "image",
          "display_name": "图片",
          "data_type": "image"
        },
        {
          "original": "视频",
          "field": "video",
          "display_name": "视频",
          "data_type": "video"
        },
        {
          "original": "文档",
          "field": "document",
          "display_name": "文档",
          "data_type": "file"
        },
        {
          "original": "备注",
          "field": "comment",
          "display_name": "备注",
          "data_type": "string"
        }
      ]
    }
  ]
}
```

