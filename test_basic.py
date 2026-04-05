#!/usr/bin/env python3
"""
基本功能测试 - 不依赖GUI
测试数据模型和核心逻辑
"""

import sys
import os
import datetime
import json

# 添加当前目录到路径以便导入
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 从main.py导入相关类
from main import Priority, TodoItem


def test_priority():
    """测试优先级枚举"""
    print("测试优先级枚举...")

    # 测试优先级值
    assert Priority.LOW.value == 1
    assert Priority.MEDIUM.value == 2
    assert Priority.HIGH.value == 3
    assert Priority.URGENT.value == 4

    # 测试颜色
    assert Priority.LOW.color == "#4CAF50"
    assert Priority.MEDIUM.color == "#FFC107"
    assert Priority.HIGH.color == "#FF9800"
    assert Priority.URGENT.color == "#F44336"

    # 测试从值创建
    assert Priority(1) == Priority.LOW
    assert Priority(2) == Priority.MEDIUM
    assert Priority(3) == Priority.HIGH
    assert Priority(4) == Priority.URGENT

    print("[OK] 优先级枚举测试通过")


def test_todo_item():
    """测试待办事项类"""
    print("测试待办事项类...")

    # 创建待办事项
    due_date = datetime.datetime(2025, 4, 15, 14, 30)
    todo = TodoItem(
        title="测试待办事项",
        description="这是一个测试",
        priority=Priority.HIGH,
        due_date=due_date,
        reminder_minutes=30,
        completed=False
    )

    # 测试属性
    assert todo.title == "测试待办事项"
    assert todo.description == "这是一个测试"
    assert todo.priority == Priority.HIGH
    assert todo.due_date == due_date
    assert todo.reminder_minutes == 30
    assert todo.completed == False
    assert isinstance(todo.id, int)
    assert isinstance(todo.created_at, datetime.datetime)

    # 测试提醒时间计算
    reminder_time = todo.reminder_time
    expected_reminder = due_date - datetime.timedelta(minutes=30)
    assert reminder_time == expected_reminder

    # 测试should_remind_now
    # 创建过去的事项
    past_due = datetime.datetime.now() - datetime.timedelta(days=1)
    past_todo = TodoItem(
        title="过去事项",
        due_date=past_due,
        reminder_minutes=60
    )
    assert not past_todo.should_remind_now()

    # 创建未来的事项（提醒时间在未来）
    future_due = datetime.datetime.now() + datetime.timedelta(hours=3)  # 3小时后到期
    future_todo = TodoItem(
        title="未来事项",
        due_date=future_due,
        reminder_minutes=120  # 提前2小时提醒，所以提醒时间是1小时后
    )
    assert not future_todo.should_remind_now()  # 现在不应该提醒

    print("[OK] 待办事项类测试通过")


def test_serialization():
    """测试序列化和反序列化"""
    print("测试序列化和反序列化...")

    # 创建待办事项
    due_date = datetime.datetime(2025, 4, 15, 14, 30)
    original = TodoItem(
        title="序列化测试",
        description="测试JSON序列化",
        priority=Priority.URGENT,
        due_date=due_date,
        reminder_minutes=45,
        completed=True
    )

    # 转换为字典
    data = original.to_dict()

    # 验证字典结构
    assert data['title'] == "序列化测试"
    assert data['description'] == "测试JSON序列化"
    assert data['priority'] == Priority.URGENT.value
    assert data['due_date'] == due_date.isoformat()
    assert data['reminder_minutes'] == 45
    assert data['completed'] == True
    assert 'id' in data
    assert 'created_at' in data

    # 从字典重建
    reconstructed = TodoItem.from_dict(data)

    # 验证重建后的对象
    assert reconstructed.title == original.title
    assert reconstructed.description == original.description
    assert reconstructed.priority == original.priority
    assert reconstructed.due_date == original.due_date
    assert reconstructed.reminder_minutes == original.reminder_minutes
    assert reconstructed.completed == original.completed
    assert reconstructed.id == original.id
    assert reconstructed.created_at == original.created_at

    # 测试JSON序列化往返
    json_str = json.dumps(data, ensure_ascii=False)
    data_from_json = json.loads(json_str)
    todo_from_json = TodoItem.from_dict(data_from_json)

    assert todo_from_json.title == original.title
    assert todo_from_json.priority == original.priority

    print("[OK] 序列化测试通过")


def test_date_handling():
    """测试日期处理"""
    print("测试日期处理...")

    # 测试日期字符串解析
    date_str = "2025-04-15"
    time_str = "14:30"
    datetime_str = f"{date_str} {time_str}"

    parsed = datetime.datetime.strptime(datetime_str, "%Y-%m-%d %H:%M")
    assert parsed.year == 2025
    assert parsed.month == 4
    assert parsed.day == 15
    assert parsed.hour == 14
    assert parsed.minute == 30

    # 测试日期格式化
    formatted_date = parsed.strftime("%Y-%m-%d")
    formatted_time = parsed.strftime("%H:%M")
    assert formatted_date == date_str
    assert formatted_time == time_str

    print("[OK] 日期处理测试通过")


def test_priority_sorting():
    """测试优先级排序"""
    print("测试优先级排序...")

    # 创建不同优先级的待办事项
    todos = [
        TodoItem("低优先级", priority=Priority.LOW),
        TodoItem("紧急优先级", priority=Priority.URGENT),
        TodoItem("中优先级", priority=Priority.MEDIUM),
        TodoItem("高优先级", priority=Priority.HIGH),
    ]

    # 按优先级排序（降序）
    sorted_todos = sorted(todos, key=lambda x: x.priority.value, reverse=True)

    # 验证排序顺序
    assert sorted_todos[0].priority == Priority.URGENT
    assert sorted_todos[1].priority == Priority.HIGH
    assert sorted_todos[2].priority == Priority.MEDIUM
    assert sorted_todos[3].priority == Priority.LOW

    print("[OK] 优先级排序测试通过")


def main():
    """运行所有测试"""
    print("开始运行基本功能测试...")
    print("=" * 50)

    try:
        test_priority()
        test_todo_item()
        test_serialization()
        test_date_handling()
        test_priority_sorting()

        print("=" * 50)
        print("所有测试通过！[OK]")
        print("\n基本功能验证完成。")
        print("要测试GUI功能，请运行: python main.py")

    except AssertionError as e:
        print(f"测试失败: {e}")
        import traceback
        traceback.print_exc()
        return 1
    except Exception as e:
        print(f"测试出错: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())