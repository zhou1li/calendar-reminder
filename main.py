#!/usr/bin/env python3
"""
个人日程提醒软件 - 主程序
功能：
1. 日历页面显示每天待办事项
2. 支持新建待办事项
3. 用不同颜色标注优先级
4. 支持设置提前提醒时间
"""

import tkinter as tk
from tkinter import ttk, messagebox
import calendar
import datetime
import json
import os
import threading
import time
from enum import Enum

# 第三方库
try:
    import tkcalendar
    TK_CALENDAR_AVAILABLE = True
except ImportError:
    TK_CALENDAR_AVAILABLE = False
    print("警告: tkcalendar库未安装，将使用基本日历控件")
    print("请运行: pip install tkcalendar")


class Priority(Enum):
    """优先级枚举"""
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    URGENT = 4

    @property
    def color(self):
        """获取优先级对应的颜色"""
        colors = {
            Priority.LOW: "#4CAF50",      # 绿色
            Priority.MEDIUM: "#FFC107",   # 橙色
            Priority.HIGH: "#FF9800",     # 深橙色
            Priority.URGENT: "#F44336"    # 红色
        }
        return colors[self]


class TodoItem:
    """待办事项类"""

    def __init__(self, title, description="", priority=Priority.MEDIUM,
                 due_date=None, reminder_minutes=0, completed=False):
        self.title = title
        self.description = description
        self.priority = priority
        self.due_date = due_date if due_date else datetime.datetime.now()
        self.reminder_minutes = reminder_minutes  # 提前提醒的分钟数
        self.completed = completed
        self.created_at = datetime.datetime.now()
        self.id = id(self)  # 简单ID生成

    def to_dict(self):
        """转换为字典用于序列化"""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'priority': self.priority.value,
            'due_date': self.due_date.isoformat(),
            'reminder_minutes': self.reminder_minutes,
            'completed': self.completed,
            'created_at': self.created_at.isoformat()
        }

    @classmethod
    def from_dict(cls, data):
        """从字典创建对象"""
        todo = cls(
            title=data['title'],
            description=data.get('description', ''),
            priority=Priority(data['priority']),
            due_date=datetime.datetime.fromisoformat(data['due_date']),
            reminder_minutes=data.get('reminder_minutes', 0),
            completed=data.get('completed', False)
        )
        todo.id = data['id']
        todo.created_at = datetime.datetime.fromisoformat(data['created_at'])
        return todo

    @property
    def reminder_time(self):
        """计算提醒时间"""
        if self.reminder_minutes > 0:
            return self.due_date - datetime.timedelta(minutes=self.reminder_minutes)
        return None

    def should_remind_now(self):
        """检查是否应该现在提醒"""
        if self.completed or self.reminder_minutes <= 0:
            return False

        reminder_time = self.reminder_time
        now = datetime.datetime.now()
        # 如果当前时间在提醒时间之后，且事项未完成
        return reminder_time <= now <= self.due_date and not self.completed


class CalendarApp:
    """日历应用主类"""

    def __init__(self, root):
        self.root = root
        self.root.title("个人日程提醒软件")
        self.root.geometry("1200x700")

        # 当前显示的日期
        self.current_date = datetime.datetime.now()

        # 当前选中的日期
        self.selected_date = datetime.date.today()

        # 待办事项列表
        self.todos = []

        # 提醒线程
        self.reminder_thread = None
        self.reminder_running = True

        # 数据文件路径
        self.data_file = os.path.join(os.path.dirname(__file__), 'todos.json')

        # 加载数据
        self.load_data()

        # 初始化UI
        self.setup_ui()

        # 启动提醒线程
        self.start_reminder_thread()

        # 窗口关闭事件处理
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def setup_ui(self):
        """设置用户界面"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)

        # 顶部控制栏
        control_frame = ttk.Frame(main_frame)
        control_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))

        # 月份导航
        ttk.Button(control_frame, text="◀ 上个月",
                  command=self.prev_month).pack(side=tk.LEFT, padx=5)

        self.month_year_label = ttk.Label(control_frame, text="", font=('Arial', 14, 'bold'))
        self.month_year_label.pack(side=tk.LEFT, padx=20)

        ttk.Button(control_frame, text="下个月 ▶",
                  command=self.next_month).pack(side=tk.LEFT, padx=5)

        ttk.Button(control_frame, text="今天",
                  command=self.go_to_today).pack(side=tk.LEFT, padx=20)

        # 新建待办事项按钮
        ttk.Button(control_frame, text="+ 新建待办事项",
                  command=self.create_todo).pack(side=tk.RIGHT, padx=5)

        # 左侧日历区域
        calendar_frame = ttk.LabelFrame(main_frame, text="日历", padding="10")
        calendar_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))

        # 日历控件
        self.setup_calendar(calendar_frame)

        # 右侧待办事项列表区域
        todos_frame = ttk.LabelFrame(main_frame, text="待办事项", padding="10")
        todos_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        todos_frame.columnconfigure(0, weight=1)
        todos_frame.rowconfigure(1, weight=1)

        # 日期标题
        self.selected_date_label = ttk.Label(todos_frame, text="", font=('Arial', 12, 'bold'))
        self.selected_date_label.grid(row=0, column=0, sticky=tk.W, pady=(0, 10))

        # 待办事项列表
        self.setup_todo_list(todos_frame)

        # 初始化显示
        self.update_calendar()
        self.update_date_label()
        self.update_todo_list()

    def setup_calendar(self, parent):
        """设置日历显示"""
        if TK_CALENDAR_AVAILABLE:
            self._setup_tkcalendar(parent)
        else:
            self._setup_basic_calendar(parent)

    def _setup_basic_calendar(self, parent):
        """设置基本日历控件（手动实现）"""
        # 星期标题
        weekdays = ["一", "二", "三", "四", "五", "六", "日"]
        for i, day in enumerate(weekdays):
            label = ttk.Label(parent, text=day, anchor='center',
                             font=('Arial', 10, 'bold'))
            label.grid(row=0, column=i, sticky=(tk.W, tk.E), ipady=5)
            parent.columnconfigure(i, weight=1)

        # 日期按钮框架
        self.calendar_frame = ttk.Frame(parent)
        self.calendar_frame.grid(row=1, column=0, columnspan=7,
                                sticky=(tk.W, tk.E, tk.N, tk.S), pady=(5, 0))

        # 配置日历网格
        for i in range(6):  # 最多6行
            self.calendar_frame.rowconfigure(i, weight=1)
            for j in range(7):
                self.calendar_frame.columnconfigure(j, weight=1)

        parent.rowconfigure(1, weight=1)

    def _setup_tkcalendar(self, parent):
        """使用tkcalendar库设置专业日历控件"""
        # 创建框架来容纳日历控件
        self.calendar_frame = ttk.Frame(parent)
        self.calendar_frame.grid(row=0, column=0, columnspan=7,
                                sticky=(tk.W, tk.E, tk.N, tk.S), pady=(5, 0))

        # 创建日历控件（放在calendar_frame中）
        self.calendar_widget = tkcalendar.Calendar(
            self.calendar_frame,
            selectmode='day',
            year=self.current_date.year,
            month=self.current_date.month,
            day=self.current_date.day,
            locale='zh_CN',  # 中文显示
            date_pattern='y-mm-dd',
            font=('Arial', 10),
            background='white',
            foreground='black',
            selectbackground='#4CAF50',
            selectforeground='white',
            normalbackground='white',
            normalforeground='black',
            weekendbackground='white',
            weekendforeground='black',
            othermonthbackground='#F5F5F5',
            othermonthforeground='gray',
            othermonthwebackground='#F5F5F5',
            othermonthweforeground='gray',
            bordercolor='#CCCCCC'
        )

        # 绑定日期选择事件
        self.calendar_widget.bind("<<CalendarSelected>>", self._on_calendar_date_selected)

        # 将日历控件放入框架
        self.calendar_widget.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # 配置父框架
        parent.rowconfigure(0, weight=1)
        for i in range(7):
            parent.columnconfigure(i, weight=1)

        # 初始更新日期标记（日期选择会在UI完全初始化后处理）
        self._update_date_marks()

    def _on_calendar_date_selected(self, event):
        """日历日期选择事件处理"""
        if TK_CALENDAR_AVAILABLE:
            try:
                selected_date = self.calendar_widget.get_date()
                # 解析日期字符串 (格式: yyyy-mm-dd)
                year, month, day = map(int, selected_date.split('-'))
                date_obj = datetime.date(year, month, day)
                self.select_date(date_obj)
                # 更新当前日期和月份年份标签
                self._update_current_date_from_calendar()
            except (ValueError, AttributeError) as e:
                print(f"日期解析错误: {e}")
                # 使用当前日期作为备选
                self.select_date(datetime.date.today())
                self._update_current_date_from_calendar()
        else:
            # 基本日历模式下，日期选择由按钮直接处理
            pass

    def _update_current_date_from_calendar(self):
        """从日历控件更新当前日期"""
        if TK_CALENDAR_AVAILABLE and hasattr(self, 'calendar_widget'):
            try:
                selected_date = self.calendar_widget.get_date()
                year, month, day = map(int, selected_date.split('-'))
                # 更新当前日期（保持datetime.datetime类型）
                self.current_date = datetime.datetime(year, month, day)

                # 更新月份年份标签
                month_name = ["一月", "二月", "三月", "四月", "五月", "六月",
                            "七月", "八月", "九月", "十月", "十一月", "十二月"]
                self.month_year_label.config(
                    text=f"{month_name[month - 1]} {year}"
                )
            except (ValueError, AttributeError) as e:
                print(f"更新当前日期错误: {e}")
                # 保持原日期不变

    def _update_date_marks(self):
        """更新日历中的日期标记（有待办事项的日期）"""
        if not TK_CALENDAR_AVAILABLE or not hasattr(self, 'calendar_widget'):
            return

        try:
            # 清除所有现有标记
            self.calendar_widget.calevent_remove('all')

            # 获取所有未完成的待办事项的日期
            todo_dates = set()
            for todo in self.todos:
                if not todo.completed:
                    todo_dates.add(todo.due_date.date())

            # 为每个有待办事项的日期添加标记
            for date in todo_dates:
                # 创建事件标记
                event_id = self.calendar_widget.calevent_create(
                    date,
                    text='',  # 不在日期上显示文本
                    tags=['todo']
                )
                # 配置标记样式
                self.calendar_widget.tag_config('todo', background='#FFF3E0', foreground='black')

            # 高亮今天
            today = datetime.date.today()
            self.calendar_widget.tag_config('today', background='#E3F2FD', foreground='black')
            # 注意：tkcalendar可能已经有今天的高亮，我们只是额外标记

        except AttributeError as e:
            print(f"更新日期标记错误: {e} - tkcalendar版本可能不支持calevent功能")
        except Exception as e:
            print(f"更新日期标记未知错误: {e}")

    def setup_todo_list(self, parent):
        """设置待办事项列表"""
        # 工具栏
        toolbar = ttk.Frame(parent)
        toolbar.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        # 筛选选项
        self.filter_var = tk.StringVar(value="all")
        ttk.Radiobutton(toolbar, text="全部", variable=self.filter_var,
                       value="all", command=self.update_todo_list).pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(toolbar, text="未完成", variable=self.filter_var,
                       value="active", command=self.update_todo_list).pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(toolbar, text="已完成", variable=self.filter_var,
                       value="completed", command=self.update_todo_list).pack(side=tk.LEFT, padx=5)

        # 列表框架
        list_frame = ttk.Frame(parent)
        list_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)

        # 创建树状视图
        columns = ('completed', 'priority', 'title', 'time')
        self.todo_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)

        # 定义列
        self.todo_tree.heading('completed', text='状态')
        self.todo_tree.heading('priority', text='优先级')
        self.todo_tree.heading('title', text='标题')
        self.todo_tree.heading('time', text='时间')

        self.todo_tree.column('completed', width=60, anchor='center')
        self.todo_tree.column('priority', width=80, anchor='center')
        self.todo_tree.column('title', width=200)
        self.todo_tree.column('time', width=100, anchor='center')

        # 滚动条
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.todo_tree.yview)
        self.todo_tree.configure(yscrollcommand=scrollbar.set)

        # 网格布局
        self.todo_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))

        # 绑定事件
        self.todo_tree.bind('<Double-1>', self.on_todo_double_click)

        # 按钮框架
        button_frame = ttk.Frame(parent)
        button_frame.grid(row=3, column=0, sticky=(tk.E), pady=(10, 0))

        ttk.Button(button_frame, text="编辑",
                  command=self.edit_todo).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="删除",
                  command=self.delete_todo).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="标记完成/未完成",
                  command=self.toggle_todo).pack(side=tk.LEFT, padx=5)

    def update_calendar(self):
        """更新日历显示"""
        if TK_CALENDAR_AVAILABLE and hasattr(self, 'calendar_widget'):
            # tkcalendar模式：更新日期标记
            self._update_date_marks()
            # 月份年份标签已经在 _update_current_date_from_calendar 中更新
        else:
            # 基本日历模式：手动创建按钮
            # 清除现有按钮
            for widget in self.calendar_frame.winfo_children():
                widget.destroy()

            # 更新月份年份标签
            month_name = ["一月", "二月", "三月", "四月", "五月", "六月",
                         "七月", "八月", "九月", "十月", "十一月", "十二月"]
            self.month_year_label.config(
                text=f"{month_name[self.current_date.month - 1]} {self.current_date.year}"
            )

            # 获取当月第一天和天数
            first_day, month_days = calendar.monthrange(self.current_date.year, self.current_date.month)

            # 调整first_day（周一为0）
            first_day = (first_day + 1) % 7

            # 创建日期按钮
            day = 1
            for row in range(6):
                for col in range(7):
                    if (row == 0 and col < first_day) or day > month_days:
                        # 空白单元格
                        frame = ttk.Frame(self.calendar_frame, relief='flat')
                        frame.grid(row=row, column=col, sticky=(tk.W, tk.E, tk.N, tk.S), padx=1, pady=1)
                    else:
                        # 创建日期按钮
                        date_str = f"{self.current_date.year}-{self.current_date.month:02d}-{day:02d}"
                        date_obj = datetime.datetime.strptime(date_str, "%Y-%m-%d").date()

                        # 检查是否为今天
                        today = datetime.date.today()
                        is_today = (date_obj == today)

                        # 检查该日期是否有待办事项
                        has_todos = any(
                            todo.due_date.date() == date_obj and not todo.completed
                            for todo in self.todos
                        )

                        # 创建按钮
                        btn = tk.Button(
                            self.calendar_frame,
                            text=str(day),
                            command=lambda d=date_obj: self.select_date(d),
                            relief='raised',
                            borderwidth=1,
                            font=('Arial', 10, 'bold' if is_today else 'normal')
                        )

                        # 设置颜色
                        if is_today:
                            btn.config(bg='#E3F2FD', activebackground='#BBDEFB')  # 浅蓝色
                        elif has_todos:
                            btn.config(bg='#FFF3E0', activebackground='#FFE0B2')  # 浅橙色

                        btn.grid(row=row, column=col, sticky=(tk.W, tk.E, tk.N, tk.S), padx=1, pady=1)

                        day += 1

    def update_date_label(self):
        """更新选中的日期标签"""
        selected_date = self.selected_date if hasattr(self, 'selected_date') else datetime.date.today()
        if not hasattr(self, 'selected_date'):
            self.selected_date = selected_date

        weekday = ["一", "二", "三", "四", "五", "六", "日"]
        date_str = f"{selected_date.year}年{selected_date.month}月{selected_date.day}日 星期{weekday[selected_date.weekday()]}"
        self.selected_date_label.config(text=date_str)

    def update_todo_list(self):
        """更新待办事项列表"""
        # 清除现有项
        for item in self.todo_tree.get_children():
            self.todo_tree.delete(item)

        # 获取选中的日期
        selected_date = getattr(self, 'selected_date', datetime.date.today())

        # 筛选待办事项
        filtered_todos = []
        for todo in self.todos:
            if todo.due_date.date() == selected_date:
                filter_type = self.filter_var.get()
                if filter_type == "all":
                    filtered_todos.append(todo)
                elif filter_type == "active" and not todo.completed:
                    filtered_todos.append(todo)
                elif filter_type == "completed" and todo.completed:
                    filtered_todos.append(todo)

        # 按优先级和创建时间排序
        filtered_todos.sort(key=lambda x: (x.priority.value, x.created_at), reverse=True)

        # 添加到树状视图
        for todo in filtered_todos:
            status = "✓" if todo.completed else "○"
            priority_text = todo.priority.name
            time_str = todo.due_date.strftime("%H:%M")

            # 插入项
            item_id = self.todo_tree.insert(
                '', 'end',
                values=(status, priority_text, todo.title, time_str),
                tags=(todo.priority.name.lower(),)
            )

            # 根据优先级设置颜色
            self.todo_tree.tag_configure(
                todo.priority.name.lower(),
                foreground=todo.priority.color
            )

    def prev_month(self):
        """切换到上个月"""
        if TK_CALENDAR_AVAILABLE and hasattr(self, 'calendar_widget'):
            # 使用tkcalendar的导航
            self.calendar_widget._prev_month()
            # 更新当前日期
            self._update_current_date_from_calendar()
            # 更新日期标记
            self._update_date_marks()
        else:
            # 基本日历模式
            if self.current_date.month == 1:
                self.current_date = self.current_date.replace(year=self.current_date.year - 1, month=12)
            else:
                self.current_date = self.current_date.replace(month=self.current_date.month - 1)
            self.update_calendar()

    def next_month(self):
        """切换到下个月"""
        if TK_CALENDAR_AVAILABLE and hasattr(self, 'calendar_widget'):
            # 使用tkcalendar的导航
            self.calendar_widget._next_month()
            # 更新当前日期
            self._update_current_date_from_calendar()
            # 更新日期标记
            self._update_date_marks()
        else:
            # 基本日历模式
            if self.current_date.month == 12:
                self.current_date = self.current_date.replace(year=self.current_date.year + 1, month=1)
            else:
                self.current_date = self.current_date.replace(month=self.current_date.month + 1)
            self.update_calendar()

    def go_to_today(self):
        """跳转到今天"""
        today = datetime.date.today()
        if TK_CALENDAR_AVAILABLE and hasattr(self, 'calendar_widget'):
            # 使用tkcalendar跳转到今天
            self.calendar_widget.selection_set(today)
            self.calendar_widget.see(today)
            self._update_current_date_from_calendar()
            self.select_date(today)
            self.update_calendar()  # 更新标记
        else:
            # 基本日历模式
            self.current_date = datetime.datetime.now()
            self.select_date(today)
            self.update_calendar()

    def select_date(self, date):
        """选择日期"""
        self.selected_date = date
        self.update_date_label()
        self.update_todo_list()

    def create_todo(self):
        """创建新的待办事项"""
        dialog = TodoDialog(self.root, "新建待办事项")
        if dialog.result:
            todo_data = dialog.result
            todo = TodoItem(
                title=todo_data['title'],
                description=todo_data['description'],
                priority=todo_data['priority'],
                due_date=todo_data['due_date'],
                reminder_minutes=todo_data['reminder_minutes']
            )
            self.todos.append(todo)
            self.save_data()
            self.update_calendar()
            self.update_todo_list()
            messagebox.showinfo("成功", "待办事项已创建！")

    def edit_todo(self):
        """编辑选中的待办事项"""
        selected = self.todo_tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择一个待办事项")
            return

        # 获取选中的待办事项
        item_id = selected[0]
        item_index = self.todo_tree.index(item_id)

        # 获取当前显示的待办事项列表
        selected_date = getattr(self, 'selected_date', datetime.date.today())
        filtered_todos = [
            todo for todo in self.todos
            if todo.due_date.date() == selected_date
        ]

        # 按当前排序获取对应的待办事项
        filter_type = self.filter_var.get()
        filtered_todos = []
        for todo in self.todos:
            if todo.due_date.date() == selected_date:
                if filter_type == "all":
                    filtered_todos.append(todo)
                elif filter_type == "active" and not todo.completed:
                    filtered_todos.append(todo)
                elif filter_type == "completed" and todo.completed:
                    filtered_todos.append(todo)

        filtered_todos.sort(key=lambda x: (x.priority.value, x.created_at), reverse=True)

        if item_index < len(filtered_todos):
            todo = filtered_todos[item_index]

            # 打开编辑对话框
            dialog = TodoDialog(self.root, "编辑待办事项", todo)
            if dialog.result:
                # 更新待办事项
                todo_data = dialog.result
                todo.title = todo_data['title']
                todo.description = todo_data['description']
                todo.priority = todo_data['priority']
                todo.due_date = todo_data['due_date']
                todo.reminder_minutes = todo_data['reminder_minutes']

                self.save_data()
                self.update_calendar()
                self.update_todo_list()
                messagebox.showinfo("成功", "待办事项已更新！")

    def delete_todo(self):
        """删除选中的待办事项"""
        selected = self.todo_tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择一个待办事项")
            return

        # 确认删除
        if not messagebox.askyesno("确认", "确定要删除这个待办事项吗？"):
            return

        # 获取选中的待办事项
        item_id = selected[0]
        item_index = self.todo_tree.index(item_id)

        # 获取当前显示的待办事项列表
        selected_date = getattr(self, 'selected_date', datetime.date.today())

        filter_type = self.filter_var.get()
        filtered_todos = []
        for todo in self.todos:
            if todo.due_date.date() == selected_date:
                if filter_type == "all":
                    filtered_todos.append(todo)
                elif filter_type == "active" and not todo.completed:
                    filtered_todos.append(todo)
                elif filter_type == "completed" and todo.completed:
                    filtered_todos.append(todo)

        filtered_todos.sort(key=lambda x: (x.priority.value, x.created_at), reverse=True)

        if item_index < len(filtered_todos):
            todo = filtered_todos[item_index]
            self.todos.remove(todo)
            self.save_data()
            self.update_calendar()
            self.update_todo_list()
            messagebox.showinfo("成功", "待办事项已删除！")

    def toggle_todo(self):
        """切换待办事项的完成状态"""
        selected = self.todo_tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择一个待办事项")
            return

        # 获取选中的待办事项
        item_id = selected[0]
        item_index = self.todo_tree.index(item_id)

        # 获取当前显示的待办事项列表
        selected_date = getattr(self, 'selected_date', datetime.date.today())

        filter_type = self.filter_var.get()
        filtered_todos = []
        for todo in self.todos:
            if todo.due_date.date() == selected_date:
                if filter_type == "all":
                    filtered_todos.append(todo)
                elif filter_type == "active" and not todo.completed:
                    filtered_todos.append(todo)
                elif filter_type == "completed" and todo.completed:
                    filtered_todos.append(todo)

        filtered_todos.sort(key=lambda x: (x.priority.value, x.created_at), reverse=True)

        if item_index < len(filtered_todos):
            todo = filtered_todos[item_index]
            todo.completed = not todo.completed
            self.save_data()
            self.update_calendar()
            self.update_todo_list()

    def on_todo_double_click(self, event):
        """双击待办事项时编辑"""
        self.edit_todo()

    def load_data(self):
        """加载待办事项数据"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.todos = [TodoItem.from_dict(item) for item in data]
            except Exception as e:
                print(f"加载数据失败: {e}")
                self.todos = []
        else:
            self.todos = []

    def save_data(self):
        """保存待办事项数据"""
        try:
            data = [todo.to_dict() for todo in self.todos]
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存数据失败: {e}")

    def start_reminder_thread(self):
        """启动提醒线程"""
        def reminder_checker():
            while self.reminder_running:
                try:
                    self.check_reminders()
                except Exception as e:
                    print(f"提醒检查出错: {e}")
                time.sleep(60)  # 每分钟检查一次

        self.reminder_thread = threading.Thread(target=reminder_checker, daemon=True)
        self.reminder_thread.start()

    def check_reminders(self):
        """检查需要提醒的事项"""
        now = datetime.datetime.now()
        reminded_todos = []

        for todo in self.todos:
            if todo.should_remind_now():
                reminded_todos.append(todo)

        # 在主线程中显示提醒
        if reminded_todos:
            self.root.after(0, self.show_reminders, reminded_todos)

    def show_reminders(self, todos):
        """显示提醒"""
        reminder_text = "提醒：\n\n"
        for todo in todos:
            time_left = todo.due_date - datetime.datetime.now()
            minutes_left = int(time_left.total_seconds() / 60)
            reminder_text += f"• {todo.title} ({todo.priority.name}) - 还剩{minutes_left}分钟\n"

        messagebox.showwarning("日程提醒", reminder_text)

    def on_closing(self):
        """窗口关闭事件处理"""
        self.reminder_running = False
        if self.reminder_thread:
            self.reminder_thread.join(timeout=2)
        self.root.destroy()


class TodoDialog:
    """待办事项对话框"""

    def __init__(self, parent, title, todo=None):
        self.parent = parent
        self.todo = todo
        self.result = None

        # 创建对话框
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("500x450")
        self.dialog.transient(parent)
        self.dialog.grab_set()

        # 居中显示
        self.dialog.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() - self.dialog.winfo_width()) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - self.dialog.winfo_height()) // 2
        self.dialog.geometry(f"+{x}+{y}")

        # 初始化UI
        self.setup_ui()

        # 等待对话框关闭
        parent.wait_window(self.dialog)

    def setup_ui(self):
        """设置对话框UI"""
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 标题
        ttk.Label(main_frame, text="标题:", font=('Arial', 10, 'bold')).grid(
            row=0, column=0, sticky=tk.W, pady=(0, 5))

        self.title_var = tk.StringVar()
        if self.todo:
            self.title_var.set(self.todo.title)

        title_entry = ttk.Entry(main_frame, textvariable=self.title_var, width=40)
        title_entry.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 15))

        # 描述
        ttk.Label(main_frame, text="描述:", font=('Arial', 10, 'bold')).grid(
            row=2, column=0, sticky=tk.W, pady=(0, 5))

        self.desc_text = tk.Text(main_frame, height=4, width=40)
        if self.todo and self.todo.description:
            self.desc_text.insert('1.0', self.todo.description)
        self.desc_text.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 15))

        # 优先级
        ttk.Label(main_frame, text="优先级:", font=('Arial', 10, 'bold')).grid(
            row=4, column=0, sticky=tk.W, pady=(0, 5))

        self.priority_var = tk.IntVar(value=Priority.MEDIUM.value)
        if self.todo:
            self.priority_var.set(self.todo.priority.value)

        priority_frame = ttk.Frame(main_frame)
        priority_frame.grid(row=5, column=0, columnspan=2, sticky=tk.W, pady=(0, 15))

        priorities = [
            (Priority.LOW, "低", "#4CAF50"),
            (Priority.MEDIUM, "中", "#FFC107"),
            (Priority.HIGH, "高", "#FF9800"),
            (Priority.URGENT, "紧急", "#F44336")
        ]

        for i, (priority, text, color) in enumerate(priorities):
            rb = ttk.Radiobutton(
                priority_frame,
                text=text,
                variable=self.priority_var,
                value=priority.value
            )
            rb.pack(side=tk.LEFT, padx=10)

            # 创建颜色标签
            color_label = tk.Label(priority_frame, text="■", fg=color, font=('Arial', 14))
            color_label.pack(side=tk.LEFT, padx=(0, 15))

        # 日期和时间
        ttk.Label(main_frame, text="日期和时间:", font=('Arial', 10, 'bold')).grid(
            row=6, column=0, sticky=tk.W, pady=(0, 5))

        datetime_frame = ttk.Frame(main_frame)
        datetime_frame.grid(row=7, column=0, columnspan=2, sticky=tk.W, pady=(0, 15))

        # 日期
        default_date = datetime.datetime.now() + datetime.timedelta(days=1)
        if self.todo:
            default_date = self.todo.due_date

        self.date_var = tk.StringVar(value=default_date.strftime("%Y-%m-%d"))
        self.time_var = tk.StringVar(value=default_date.strftime("%H:%M"))

        ttk.Label(datetime_frame, text="日期:").pack(side=tk.LEFT, padx=(0, 5))
        date_entry = ttk.Entry(datetime_frame, textvariable=self.date_var, width=12)
        date_entry.pack(side=tk.LEFT, padx=(0, 15))

        ttk.Label(datetime_frame, text="时间:").pack(side=tk.LEFT, padx=(0, 5))
        time_entry = ttk.Entry(datetime_frame, textvariable=self.time_var, width=8)
        time_entry.pack(side=tk.LEFT)

        # 提醒时间
        ttk.Label(main_frame, text="提前提醒时间:", font=('Arial', 10, 'bold')).grid(
            row=8, column=0, sticky=tk.W, pady=(0, 5))

        reminder_frame = ttk.Frame(main_frame)
        reminder_frame.grid(row=9, column=0, columnspan=2, sticky=tk.W, pady=(0, 20))

        self.reminder_var = tk.IntVar(value=0)
        if self.todo:
            self.reminder_var.set(self.todo.reminder_minutes)

        ttk.Radiobutton(reminder_frame, text="不提醒",
                       variable=self.reminder_var, value=0).pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(reminder_frame, text="提前5分钟",
                       variable=self.reminder_var, value=5).pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(reminder_frame, text="提前15分钟",
                       variable=self.reminder_var, value=15).pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(reminder_frame, text="提前30分钟",
                       variable=self.reminder_var, value=30).pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(reminder_frame, text="提前1小时",
                       variable=self.reminder_var, value=60).pack(side=tk.LEFT, padx=10)

        # 自定义提醒输入框
        ttk.Label(reminder_frame, text="自定义:").pack(side=tk.LEFT, padx=(20, 5))

        self.custom_reminder_var = tk.StringVar(value="")
        custom_entry = ttk.Entry(reminder_frame, textvariable=self.custom_reminder_var, width=6)
        custom_entry.pack(side=tk.LEFT, padx=(0, 5))

        ttk.Label(reminder_frame, text="分钟").pack(side=tk.LEFT)

        # 按钮
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=10, column=0, columnspan=2, pady=(10, 0))

        ttk.Button(button_frame, text="确定",
                  command=self.on_ok).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="取消",
                  command=self.on_cancel).pack(side=tk.RIGHT)

    def on_ok(self):
        """确定按钮处理"""
        # 验证标题
        title = self.title_var.get().strip()
        if not title:
            messagebox.showerror("错误", "标题不能为空")
            return

        # 获取描述
        description = self.desc_text.get('1.0', 'end-1c').strip()

        # 获取优先级
        try:
            priority = Priority(self.priority_var.get())
        except ValueError:
            priority = Priority.MEDIUM

        # 获取日期和时间
        try:
            date_str = self.date_var.get()
            time_str = self.time_var.get()
            due_date = datetime.datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")
        except ValueError:
            messagebox.showerror("错误", "日期或时间格式不正确\n格式应为: YYYY-MM-DD 和 HH:MM")
            return

        # 获取提醒时间
        reminder_minutes = self.reminder_var.get()
        if reminder_minutes == 0 and self.custom_reminder_var.get().strip():
            try:
                custom_minutes = int(self.custom_reminder_var.get().strip())
                if custom_minutes > 0:
                    reminder_minutes = custom_minutes
            except ValueError:
                pass

        # 设置结果
        self.result = {
            'title': title,
            'description': description,
            'priority': priority,
            'due_date': due_date,
            'reminder_minutes': reminder_minutes
        }

        self.dialog.destroy()

    def on_cancel(self):
        """取消按钮处理"""
        self.dialog.destroy()


def main():
    """主函数"""
    root = tk.Tk()
    app = CalendarApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()