from datetime import datetime, timedelta
import sys
import platform
import os

tasks = []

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

def check_reminders(show_upcoming=True, upcoming_hours=24):
    current_time = datetime.now()
    expired_tasks = []
    upcoming_tasks = []
    
    for i, task in enumerate(tasks):
        deadline = task['deadline']
        if deadline:
            remaining = deadline - current_time
            
            if remaining.total_seconds() <= 0:
                expired_tasks.append((i, task, remaining))
            elif show_upcoming and remaining.total_seconds() <= upcoming_hours * 3600:
                upcoming_tasks.append((i, task, remaining))
    
    has_reminders = False
    
    if expired_tasks:
        has_reminders = True
        play_beep()
        
        print(f"\n{Colors.RED}{Colors.BOLD}{'=' * 60}{Colors.ENDC}")
        print(f"{Colors.RED}{Colors.BOLD}  ⚠️  紧急提醒！以下任务已过期：{Colors.ENDC}")
        print(f"{Colors.RED}{Colors.BOLD}{'=' * 60}{Colors.ENDC}")
        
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
        
        print(f"\n{Colors.RED}{Colors.BOLD}{'=' * 60}{Colors.ENDC}\n")
    
    if upcoming_tasks:
        has_reminders = True
        if not expired_tasks:
            play_beep()
        
        print(f"\n{Colors.YELLOW}{'=' * 60}{Colors.ENDC}")
        print(f"{Colors.YELLOW}  ⏳ 即将到期！以下任务将在 {upcoming_hours} 小时内截止：{Colors.ENDC}")
        print(f"{Colors.YELLOW}{'=' * 60}{Colors.ENDC}")
        
        for i, task, remaining in upcoming_tasks:
            priority = task['priority']
            color = get_priority_color(priority)
            task_desc = task['description']
            deadline_str = task['deadline'].strftime("%Y-%m-%d %H:%M")
            time_status = format_remaining_time(remaining)
            
            print(f"\n{color}  [{i+1}] {task_desc}{Colors.ENDC}")
            print(f"      优先级: {get_priority_name(priority)}")
            print(f"      截止时间: {deadline_str}")
            print(f"      {Colors.CYAN}⏰ {time_status}{Colors.ENDC}")
        
        print(f"\n{Colors.YELLOW}{'=' * 60}{Colors.ENDC}\n")
    
    return has_reminders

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
        print(f"{Colors.RED}  1. 高优先级 (High) - 会用红色高亮提醒{Colors.ENDC}")
        print(f"{Colors.YELLOW}  2. 中优先级 (Medium) - 会用黄色显示{Colors.ENDC}")
        print(f"{Colors.GREEN}  3. 低优先级 (Low) - 会用绿色显示{Colors.ENDC}")
        
        priority_choice = input("\n请输入选项 (1-3，默认 2 中优先级): ").strip()
        
        if priority_choice == '1':
            return 'high'
        elif priority_choice == '2' or priority_choice == '':
            return 'medium'
        elif priority_choice == '3':
            return 'low'
        else:
            print("无效选项，请重新输入。")

print(f"\n{Colors.CYAN}{Colors.BOLD}{'=' * 60}{Colors.ENDC}")
print(f"{Colors.CYAN}{Colors.BOLD}        📋  待办清单系统 - 带优先级和时间提醒{Colors.ENDC}")
print(f"{Colors.CYAN}{Colors.BOLD}{'=' * 60}{Colors.ENDC}")
print("正在检查所有任务的截止时间...")

check_reminders(show_upcoming=True, upcoming_hours=24)

while True:
    check_reminders(show_upcoming=True, upcoming_hours=2)
    
    print("\n---- TO DO LIST MENU ----")
    print("1. Add Task")
    print("2. Show Tasks")
    print("3. Delete Task")
    print("4. Check Reminders Now")
    print("5. Exit")
    
    choice = input("Choose option (1-5): ")
    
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
        has_reminders = check_reminders(show_upcoming=True, upcoming_hours=24)
        if not has_reminders:
            print(f"\n{Colors.GREEN}✅ 没有需要提醒的任务。所有任务状态正常！{Colors.ENDC}")
    
    elif choice == "5":
        print(f"{Colors.CYAN}Goodbye! Program closed.{Colors.ENDC}")
        break
    
    else:
        print("Wrong choice. Try again.")
