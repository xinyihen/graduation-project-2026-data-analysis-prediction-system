# UI 生成操作步骤

## 1. 启动后端服务

- 打开 `server` 项目（Django 或 SpringBoot）
- 确保后端服务正常运行

## 2. 导出 API 接口

- 在后端项目根目录执行 `api_export.bat`
- 等待脚本执行完成，生成 `api-index.txt` 文件

## 3. 复制 API 文件

- 将生成的 `api-index.txt` 复制到 `web/ui/` 文件夹下

## 4. 整理功能点

- 将项目的功能点整理并复制到 `web/ui/functions.txt` 文件中

## 5. 生成设计文档

- 将 `web/ui/specflow.txt` 的内容粘贴到 AI 助手中
- AI 助手会根据 specflow 生成 `design.md` 和 `task.md`

## 6. 重新生成页面

- 让 AI 助手对 `HomeView` 所引用的页面进行操作：
  1. 先全部删除现有页面
  2. 按照 `design.md` 和 `task.md` 的内容重新生成页面

## 7. 调整权限配置

- 权限调整原则：
  - `admin` 角色：拥有全部权限
  - 其他角色：根据 `functions.txt` 中定义的功能点进行权限分配
- 检查并调整各角色的菜单访问权限和操作权限
