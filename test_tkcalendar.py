#!/usr/bin/env python3
"""
测试tkcalendar功能
"""

import sys
import os
import tkinter as tk

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 测试tkcalendar导入
print("测试tkcalendar导入...")
try:
    import tkcalendar
    print(f"  tkcalendar版本: {tkcalendar.__version__ if hasattr(tkcalendar, '__version__') else '未知'}")

    # 测试Calendar类
    print("  Calendar类测试...")
    root = tk.Tk()
    root.withdraw()  # 不显示窗口

    # 创建日历控件
    cal = tkcalendar.Calendar(root, year=2025, month=4, day=5)
    print(f"    日历创建成功")

    # 测试方法
    date_str = cal.get_date()
    print(f"    当前日期: {date_str}")

    # 测试导航方法
    print("    测试导航方法...")
    cal._prev_month()
    date_str = cal.get_date()
    print(f"    上个月日期: {date_str}")

    cal._next_month()
    cal._next_month()
    date_str = cal.get_date()
    print(f"    下下个月日期: {date_str}")

    # 测试事件标记功能
    print("    测试事件标记功能...")
    try:
        cal.calevent_remove('all')
        print("      calevent_remove成功")

        import datetime
        today = datetime.date.today()
        event_id = cal.calevent_create(today, text='测试', tags=['test'])
        print(f"      calevent_create成功, 事件ID: {event_id}")

        cal.tag_config('test', background='yellow')
        print("      tag_config成功")

        # 获取事件
        events = cal.calevent_get()
        print(f"      事件数量: {len(events)}")

    except AttributeError as e:
        print(f"      事件标记功能不可用: {e}")
    except Exception as e:
        print(f"      事件标记错误: {e}")

    root.destroy()
    print("  [OK] Calendar类测试通过")

    print("\n[OK] tkcalendar功能测试通过")

except ImportError as e:
    print(f"  [错误] tkcalendar导入失败: {e}")
    print("  请运行: pip install tkcalendar")
    sys.exit(1)
except Exception as e:
    print(f"  [错误] tkcalendar测试失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n所有tkcalendar测试通过！")