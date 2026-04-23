from datetime import datetime, timedelta
import sys
import platform
import os
import threading
import time

tasks = []

class Settings:
    sound_enabled = True
    check_interval = 30
    reminder_history = set()
    
    @classmethod
    def get_reminder_hours(cls, priority):
        hours = {
            'high': 72,
            'medium': 24,
            'low': 12
        }
        return hours.get(priority, 24)
    
    @classmethod
    def get_urgent_reminder_hours(cls, priority):
        hours = {
            'high': 6,
            'medium': 2,
            'low': 1
        }
        return hours.get(priority, 2)

class Colors:
    RED = '\033[91m'
    YELLOW = '\033[93m'
    GREEN = '\033[92m'
    CYAN = '\033[96m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    ENDC = '\033[0m'
    
    @classmethod
    def is_supported(cls):
        supported_platform = sys.platform != 'win32' or 'ANSICON' in os.environ
        return supported_platform and hasattr(sys.stdout, 'isatty') and sys.stdout.isatty()

def get_priority_color(priority):
    if priority == 'high':
        return Colors.RED + Colors.BOLD
    elif priority == 'medium':
        return Colors.YELLOW
    elif priority == 'low':
        return Colors.GREEN
    return Colors.ENDC

def get_priority_name(priority):
    names = {
        'high': '🔴 高优先级',
        'medium': '🟡 中优先级',
        'low': '🟢 低优先级'
    }
    return names.get(priority, '未知')

def play_beep():
    if not Settings.sound_enabled:
        return
    if platform.system() == 'Darwin':
        print('\a', end='', flush=True)
    elif platform.system() == 'Windows':
        import winsound
        winsound.Beep(1000, 500)
    else:
        print('\a', end='', flush=True)

def format_remaining_time(remaining):
    if remaining is None:
        return ''
    
    total_seconds = remaining.total_seconds()
    
    if total_seconds < 0:
        minutes_ago = abs(int(total_seconds // 60))
        hours_ago = abs(int(total_seconds // 3600))
        days_ago = abs(int(total_seconds // 86400))
        
        if days_ago > 0:
            return f"已过期 {days_ago} 天"
        elif hours_ago > 0:
            return f"已过期 {hours_ago} 小时"
        else:
            return f"已过期 {max(1, minutes_ago)} 分钟"
    else:
        minutes = int(total_seconds // 60)
        hours = int(total_seconds // 3600)
        days = int(total_seconds // 86400)
        
        if days > 0:
            return f"剩余 {days} 天"
        elif hours > 0:
            return f"剩余 {hours} 小时"
        elif minutes > 0:
            return f"剩余 {minutes} 分钟"
        else:
            return "即将到期"

def get_reminder_key(task_index, task, reminder_type):
    return f"{task_index}_{task['description']}_{task['deadline']}_{reminder_type}"

def check_reminders(show_upcoming=True, urgent_only=False, silent=False):
    current_time = datetime.now()
    expired_tasks = []
    urgent_tasks = []
    upcoming_tasks = []
    
    for i, task in enumerate(tasks):
        deadline = task['deadline']
        if deadline:
            remaining = deadline - current_time
            priority = task.get('priority', 'medium')
            
            if remaining.total_seconds() <= 0:
                key = get_reminder_key(i, task, 'expired')
                if key not in Settings.reminder_history:
                    expired_tasks.append((i, task, remaining))
                    Settings.reminder_history.add(key)
            else:
                urgent_hours = Settings.get_urgent_reminder_hours(priority)
                if remaining.total_seconds() <= urgent_hours * 3600:
                    key = get_reminder_key(i, task, 'urgent')
                    if key not in Settings.reminder_history:
                        urgent_tasks.append((i, task, remaining))
                        Settings.reminder_history.add(key)
                
                if show_upcoming and not urgent_only:
                    normal_hours = Settings.get_reminder_hours(priority)
                    if remaining.total_seconds() <= normal_hours * 3600:
                        upcoming_tasks.append((i, task, remaining))
    
    has_reminders = False
    
    if expired_tasks:
        has_reminders = True
        if not silent:
            play_beep()
            
            print(f"\n{Colors.RED}{Colors.BOLD}{'=' * 70}{Colors.ENDC}")
            print(f"{Colors.RED}{Colors.BOLD}  ⚠️  紧急提醒！以下任务已过期：{Colors.ENDC}")
            print(f"{Colors.RED}{Colors.BOLD}{'=' * 70}{Colors.ENDC}")
            
            for i, task, remaining in expired_tasks:
                priority = task['priority']
                color = get_priority_color(priority)
                task_desc = task['description']
                deadline_str = task['deadline'].strftime("%Y-%m-%d %H:%M")
                time_status = format_remaining_time(remaining)
                
                print(f"\n{color}  [{i+1}] {task_desc}{Colors.ENDC}")
                print(f"      优先级: {get_priority_name(priority)}")
                print(f"      截止时间: {deadline_str}")
                print(f"      {Colors.RED}{Colors.BOLD}⏰ {time_status}{Colors.ENDC}")
            
            print(f"\n{Colors.RED}{Colors.BOLD}{'=' * 70}{Colors.ENDC}\n")
    
    if urgent_tasks:
        has_reminders = True
        if not silent:
            if not expired_tasks:
                play_beep()
            
            print(f"\n{Colors.YELLOW}{Colors.BOLD}{'=' * 70}{Colors.ENDC}")
            print(f"{Colors.YELLOW}{Colors.BOLD}  ⏰ 紧急即将到期！以下任务很快就要截止了：{Colors.ENDC}")
            print(f"{Colors.YELLOW}{Colors.BOLD}{'=' * 70}{Colors.ENDC}")
            
            for i, task, remaining in urgent_tasks:
                priority = task['priority']
                color = get_priority_color(priority)
                task_desc = task['description']
                deadline_str = task['deadline'].strftime("%Y-%m-%d %H:%M")
                time_status = format_remaining_time(remaining)
                urgent_hours = Settings.get_urgent_reminder_hours(priority)
                
                print(f"\n{color}  [{i+1}] {task_desc}{Colors.ENDC}")
                print(f"      优先级: {get_priority_name(priority)} (提前 {urgent_hours} 小时提醒)")
                print(f"      截止时间: {deadline_str}")
                print(f"      {Colors.YELLOW}{Colors.BOLD}⏰ {time_status}{Colors.ENDC}")
            
            print(f"\n{Colors.YELLOW}{Colors.BOLD}{'=' * 70}{Colors.ENDC}\n")
    
    if upcoming_tasks and not urgent_only:
        has_reminders = True
    
    return has_reminders, len(expired_tasks) > 0 or len(urgent_tasks) > 0

def background_monitor(stop_event):
    while not stop_event.is_set():
        has_reminders, should_alert = check_reminders(show_upcoming=False, urgent_only=True)
        for _ in range(Settings.check_interval):
            if stop_event.is_set():
                break
            time.sleep(1)

def parse_deadline(deadline_str):
    if not deadline_str.strip():
        return None
    
    formats = [
        "%Y-%m-%d %H:%M",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d",
        "%Y/%m/%d %H:%M",
        "%Y/%m/%d",
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(deadline_str.strip(), fmt)
        except ValueError:
            continue
    return None

def get_priority_input():
    while True:
        print("\n请选择任务优先级：")
        print(f"{Colors.RED}  1. 高优先级 (High) - 提前 72 小时 + 6 小时提醒{Colors.ENDC}")
        print(f"{Colors.YELLOW}  2. 中优先级 (Medium) - 提前 24 小时 + 2 小时提醒{Colors.ENDC}")
        print(f"{Colors.GREEN}  3. 低优先级 (Low) - 提前 12 小时 + 1 小时提醒{Colors.ENDC}")
        
        priority_choice = input("\n请输入选项 (1-3，默认 2 中优先级): ").strip()
        
        if priority_choice == '1':
            return 'high'
        elif priority_choice == '2' or priority_choice == '':
            return 'medium'
        elif priority_choice == '3':
            return 'low'
        else:
            print("无效选项，请重新输入。")

def show_settings():
    print(f"\n{Colors.BOLD}=== 当前设置 ==={Colors.ENDC}")
    print(f"  🔊 声音提醒: {Colors.GREEN}已开启{Colors.ENDC}" if Settings.sound_enabled else f"  🔇 声音提醒: {Colors.RED}已关闭{Colors.ENDC}")
    print(f"  ⏱️  监控间隔: {Settings.check_interval} 秒")
    print(f"\n{Colors.BOLD}--- 优先级提醒配置 ---{Colors.ENDC}")
    print(f"  {Colors.RED}🔴 高优先级:{Colors.ENDC} 提前 72 小时初提醒 + 提前 6 小时紧急提醒")
    print(f"  {Colors.YELLOW}🟡 中优先级:{Colors.ENDC} 提前 24 小时初提醒 + 提前 2 小时紧急提醒")
    print(f"  {Colors.GREEN}🟢 低优先级:{Colors.ENDC} 提前 12 小时初提醒 + 提前 1 小时紧急提醒")

def toggle_sound():
    Settings.sound_enabled = not Settings.sound_enabled
    if Settings.sound_enabled:
        print(f"\n{Colors.GREEN}✅ 声音提醒已开启{Colors.ENDC}")
    else:
        print(f"\n{Colors.YELLOW}⚠️  声音提醒已关闭{Colors.ENDC}")

def change_check_interval():
    print(f"\n当前检查间隔: {Settings.check_interval} 秒")
    try:
        new_interval = input("请输入新的检查间隔（秒，默认 30）: ").strip()
        if new_interval:
            new_interval = int(new_interval)
            if new_interval >= 5:
                Settings.check_interval = new_interval
                print(f"\n{Colors.GREEN}✅ 检查间隔已设置为 {new_interval} 秒{Colors.ENDC}")
            else:
                print(f"\n{Colors.RED}❌ 间隔时间过短，最少需要 5 秒{Colors.ENDC}")
    except ValueError:
        print(f"\n{Colors.RED}❌ 请输入有效的数字{Colors.ENDC}")

def clear_reminder_history():
    Settings.reminder_history.clear()
    print(f"\n{Colors.GREEN}✅ 提醒历史已清空，所有任务将重新触发提醒{Colors.ENDC}")

def main():
    stop_event = threading.Event()
    monitor_thread = threading.Thread(target=background_monitor, args=(stop_event,), daemon=True)
    monitor_thread.start()
    
    try:
        print(f"\n{Colors.CYAN}{Colors.BOLD}{'=' * 70}{Colors.ENDC}")
        print(f"{Colors.CYAN}{Colors.BOLD}        📋  智能待办清单系统 - 实时监控版{Colors.ENDC}")
        print(f"{Colors.CYAN}{Colors.BOLD}{'=' * 70}{Colors.ENDC}")
        print(f"  🔄 后台实时监控已启动，每隔 {Settings.check_interval} 秒检查一次")
        print(f"  🔊 声音提醒: {'已开启' if Settings.sound_enabled else '已关闭'}")
        print("正在检查所有任务的截止时间...")

        check_reminders(show_upcoming=True, urgent_only=False)

        while True:
            print("\n" + "=" * 70)
            print("---- TO DO LIST MENU ----")
            print("1. Add Task")
            print("2. Show Tasks")
            print("3. Delete Task")
            print("4. Check Reminders Now")
            print("5. Settings (设置)")
            print("6. Exit")
            print("=" * 70)
            
            choice = input("Choose option (1-6): ")
            
            if choice == "1":
                new_task = input("Write your task: ")
                
                priority = get_priority_input()
                
                while True:
                    deadline_str = input("Enter deadline (e.g. 2026-04-23 15:30) or press Enter to skip: ")
                    
                    if not deadline_str.strip():
                        deadline = None
                        break
                    
                    deadline = parse_deadline(deadline_str)
                    if deadline:
                        break
                    else:
                        print("Invalid time format. Please use format like: 2026-04-23 15:30")
                
                task_dict = {
                    'description': new_task,
                    'deadline': deadline,
                    'priority': priority
                }
                tasks.append(task_dict)
                print(f"\n{Colors.GREEN}Task added successfully!{Colors.ENDC}")
                print(f"  优先级: {get_priority_name(priority)}")
                if deadline:
                    print(f"  截止时间: {deadline.strftime('%Y-%m-%d %H:%M')}")
                    remind_hours = Settings.get_reminder_hours(priority)
                    urgent_hours = Settings.get_urgent_reminder_hours(priority)
                    print(f"  提醒配置: 提前 {remind_hours} 小时初提醒，提前 {urgent_hours} 小时紧急提醒")
            
            elif choice == "2":
                if len(tasks) == 0:
                    print("No tasks available.")
                else:
                    print(f"\n{Colors.BOLD}=== Your Tasks ==={Colors.ENDC}")
                    current_time = datetime.now()
                    
                    sorted_tasks = []
                    for i, t in enumerate(tasks):
                        if t['deadline']:
                            remaining = t['deadline'] - current_time
                            sorted_tasks.append((t, i, remaining.total_seconds()))
                        else:
                            sorted_tasks.append((t, i, float('inf')))
                    
                    priority_order = {'high': 0, 'medium': 1, 'low': 2}
                    sorted_tasks.sort(key=lambda x: (priority_order.get(x[0]['priority'], 3), x[2]))
                    
                    for idx, (t, original_idx, remaining_sec) in enumerate(sorted_tasks, 1):
                        task_desc = t['description']
                        deadline = t['deadline']
                        priority = t['priority']
                        color = get_priority_color(priority)
                        
                        print(f"\n{color}--- 任务 {idx}: {task_desc} ---{Colors.ENDC}")
                        print(f"   优先级: {get_priority_name(priority)}")
                        
                        if deadline:
                            deadline_str = deadline.strftime("%Y-%m-%d %H:%M")
                            remaining = deadline - current_time
                            time_status = format_remaining_time(remaining)
                            
                            if remaining.total_seconds() <= 0:
                                status_color = Colors.RED + Colors.BOLD
                            elif remaining.total_seconds() <= 2 * 3600:
                                status_color = Colors.YELLOW
                            else:
                                status_color = Colors.CYAN
                            
                            print(f"   截止时间: {deadline_str}")
                            print(f"   {status_color}⏰ {time_status}{Colors.ENDC}")
                        else:
                            print(f"   截止时间: 未设置")
                        
                        print()
            
            elif choice == "3":
                if len(tasks) == 0:
                    print("Nothing to delete.")
                else:
                    print(f"\n{Colors.BOLD}当前任务列表：{Colors.ENDC}")
                    for i, t in enumerate(tasks, 1):
                        color = get_priority_color(t['priority'])
                        print(f"  {color}{i}. {t['description']}{Colors.ENDC}")
                    
                    try:
                        num = int(input("\nEnter task number to remove: "))
                        if 1 <= num <= len(tasks):
                            removed = tasks.pop(num - 1)
                            print(f"{Colors.RED}Removed: {removed['description']}{Colors.ENDC}")
                        else:
                            print("Invalid number.")
                    except ValueError:
                        print("请输入有效的数字。")
            
            elif choice == "4":
                print("\n正在检查所有任务...")
                has_reminders, has_alerts = check_reminders(show_upcoming=True, urgent_only=False)
                if not has_reminders:
                    print(f"\n{Colors.GREEN}✅ 没有需要提醒的任务。所有任务状态正常！{Colors.ENDC}")
            
            elif choice == "5":
                while True:
                    show_settings()
                    print(f"\n{Colors.BOLD}--- 设置菜单 ---{Colors.ENDC}")
                    print("  1. 开关声音提醒")
                    print("  2. 修改检查间隔")
                    print("  3. 清空提醒历史（重新触发提醒）")
                    print("  4. 返回主菜单")
                    
                    setting_choice = input("\n请选择 (1-4): ").strip()
                    
                    if setting_choice == "1":
                        toggle_sound()
                    elif setting_choice == "2":
                        change_check_interval()
                    elif setting_choice == "3":
                        clear_reminder_history()
                    elif setting_choice == "4":
                        break
                    else:
                        print(f"\n{Colors.RED}无效选项{Colors.ENDC}")
            
            elif choice == "6":
                print(f"\n{Colors.CYAN}正在关闭后台监控...{Colors.ENDC}")
                stop_event.set()
                monitor_thread.join(timeout=2)
                print(f"{Colors.CYAN}Goodbye! Program closed.{Colors.ENDC}")
                break
            
            else:
                print("Wrong choice. Try again.")
    
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}检测到中断信号，正在关闭...{Colors.ENDC}")
        stop_event.set()
        monitor_thread.join(timeout=2)
        print(f"{Colors.CYAN}程序已退出{Colors.ENDC}")

if __name__ == "__main__":
    main()
