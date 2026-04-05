# 个人日程提醒软件

一个基于Python的个人日程提醒软件，提供日历视图显示每日待办事项，支持优先级标注和提前提醒功能。

## 功能特性

- 📅 **专业日历视图**：使用tkcalendar库提供专业的日历控件，支持月份导航、日期选择和高亮标记
- ✅ **待办事项管理**：创建、编辑、删除待办事项
- 🎨 **优先级标注**：四种优先级（低、中、高、紧急）用不同颜色标注
- ⏰ **提前提醒**：支持设置提前提醒时间（5分钟、15分钟、30分钟、1小时或自定义）
- 🔍 **筛选功能**：可按全部/未完成/已完成筛选待办事项
- 💾 **数据持久化**：自动保存待办事项到本地JSON文件
- 📱 **响应式界面**：适配不同窗口大小的用户界面

## 界面预览

```
+-------------------------------------------+
|        个人日程提醒软件                    |
+-------------------------------------------+
| ◀ 上个月      [2025年4月]     下个月 ▶    |
|                                            |
|  一  二  三  四  五  六  日                |
|  [1] [2] [3] [4] [5] [6] [7]              |
|  ...                                       |
|                                            |
|  2025年4月15日 星期二                     |
|  [待办事项列表]                            |
|  ○ 高   会议准备         14:00            |
|  ✓ 中   购物清单         18:30            |
|  ○ 紧急 项目截止         23:59            |
+-------------------------------------------+
```

## 安装要求

### 必需环境
- Python 3.6 或更高版本
- Tkinter（通常随Python一起安装）
- tkcalendar 1.6.1 或更高版本（专业日历控件）

### 检查Tkinter
```bash
python -m tkinter
```
如果显示一个简单的Tkinter窗口，说明Tkinter已正确安装。

### 安装tkcalendar
```bash
pip install tkcalendar
```

如果未安装tkcalendar，程序将自动回退到基本日历控件，但推荐安装以获得更好的用户体验。

## 快速开始

1. **克隆或下载项目**
```bash
cd e:/claude/calendar-reminder
```

2. **安装依赖**（推荐）
```bash
pip install tkcalendar
```

3. **运行程序**
```bash
python main.py
```

或者直接双击`main.py`文件（如果系统配置了Python关联）。

> **注意**：如果未安装tkcalendar，程序将自动使用基本日历控件，功能完整但体验较差。

## 使用指南

### 1. 导航日历
- 点击 **"上个月"**/**"下个月"** 按钮切换月份
- 点击 **"今天"** 按钮快速跳转到当前日期
- 点击日历中的日期单元格选择特定日期

### 2. 创建待办事项
1. 点击 **"+ 新建待办事项"** 按钮
2. 填写标题（必填）
3. 可选填写描述
4. 选择优先级（低/中/高/紧急）
5. 设置日期和时间
6. 设置提前提醒时间
7. 点击 **"确定"** 保存

### 3. 管理待办事项
- **编辑**：双击待办事项或选中后点击"编辑"按钮
- **删除**：选中待办事项后点击"删除"按钮
- **标记完成/未完成**：选中待办事项后点击"标记完成/未完成"按钮
- **筛选**：使用顶部的单选按钮筛选全部/未完成/已完成事项

### 4. 提醒功能
- 设置提前提醒时间后，程序会在到期前提醒
- 提醒窗口会在桌面弹出
- 程序每分钟检查一次提醒

## 数据结构

待办事项保存在 `todos.json` 文件中，包含以下信息：
- 标题和描述
- 优先级（1-4对应低到紧急）
- 到期日期和时间
- 提醒分钟数
- 完成状态
- 创建时间

## 项目结构

```
calendar-reminder/
├── main.py              # 主程序文件（包含tkcalendar支持）
├── README.md            # 说明文档
├── requirements.txt     # 依赖列表（包含tkcalendar）
├── run.py               # 跨平台启动器
├── start.bat            # Windows启动脚本
├── test_basic.py        # 基本功能测试
├── test_tkcalendar.py   # tkcalendar功能测试
├── check_tkcalendar_methods.py  # tkcalendar方法检查
├── LICENSE              # MIT许可证
├── .gitignore           # Git忽略配置
└── todos.json           # 数据文件（运行时自动创建）
```

## 自定义配置

### 修改优先级颜色
在 `main.py` 中修改 `Priority` 类的 `color` 属性：
```python
colors = {
    Priority.LOW: "#4CAF50",      # 绿色
    Priority.MEDIUM: "#FFC107",   # 橙色
    Priority.HIGH: "#FF9800",     # 深橙色
    Priority.URGENT: "#F44336"    # 红色
}
```

### 调整提醒间隔
默认每分钟检查一次提醒，可在 `check_reminders` 方法中修改：
```python
time.sleep(60)  # 60秒 = 1分钟
```

### 自定义日历样式
如果使用tkcalendar，可以在 `_setup_tkcalendar` 方法中修改日历控件的样式参数：
```python
self.calendar_widget = tkcalendar.Calendar(
    parent,
    selectmode='day',
    year=self.current_date.year,
    month=self.current_date.month,
    day=self.current_date.day,
    locale='zh_CN',  # 中文显示
    date_pattern='y-mm-dd',
    font=('Arial', 10),
    background='white',
    foreground='black',
    selectbackground='#4CAF50',  # 选中日期背景色
    selectforeground='white',    # 选中日期文字色
    # ... 其他样式参数
)
```

## 故障排除

### 常见问题

1. **无法启动程序**
   - 检查Python是否安装：`python --version`
   - 检查Tkinter：`python -m tkinter`

2. **界面显示异常**
   - 尝试调整窗口大小
   - 重启程序

3. **提醒不工作**
   - 确保程序在后台运行
   - 检查系统通知设置

4. **数据丢失**
   - 检查 `todos.json` 文件是否可写
   - 避免手动编辑JSON文件

5. **日历控件显示异常**
   - 确保已安装tkcalendar：`pip install tkcalendar`
   - 如果tkcalendar不可用，程序会自动使用基本日历控件
   - 检查tkcalendar版本：`pip show tkcalendar`

### 错误报告

如遇到问题，请提供：
1. Python版本
2. 操作系统版本
3. 错误信息
4. 重现步骤

## 开发计划

- [ ] 添加数据备份功能
- [ ] 支持导出为CSV/Excel
- [ ] 添加重复事件功能
- [ ] 支持多语言界面
- [ ] 添加主题切换（深色/浅色模式）

## 许可证

本项目使用 MIT 许可证。详见 [LICENSE](LICENSE) 文件。

## 部署到GitHub

### 方法1: 使用脚本（推荐）

1. **Windows用户**：双击 [push_to_github.bat](push_to_github.bat)
2. **Linux/Mac用户**：运行 `bash push_to_github.sh`

按照脚本提示操作：
- 在GitHub上创建新仓库
- 添加远程仓库URL
- 推送代码

### 方法2: 手动部署

1. **初始化Git仓库**（已完成）
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   ```

2. **创建GitHub仓库**
   - 访问 https://github.com/new
   - 输入仓库名称（如 `calendar-reminder`）
   - 不要初始化README、.gitignore或许可证（因为本地已有）

3. **添加远程仓库并推送**
   ```bash
   git remote add origin https://github.com/你的用户名/仓库名.git
   git push -u origin master
   ```

### 方法3: 使用GitHub CLI

1. **安装GitHub CLI**: https://cli.github.com/
2. **登录GitHub**
   ```bash
   gh auth login
   ```
3. **创建并推送仓库**
   ```bash
   gh repo create calendar-reminder --public --source=. --remote=origin --push
   ```

## 贡献

欢迎提交Issue和Pull Request！

---

**温馨提示**：定期备份您的待办事项数据，重要事项建议设置多重提醒。