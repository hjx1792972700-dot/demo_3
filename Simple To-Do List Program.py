from datetime import datetime
import time

tasks = []

def check_reminders():
    current_time = datetime.now()
    expired_tasks = []
    for i, task in enumerate(tasks):
        deadline = task['deadline']
        if deadline and current_time >= deadline:
            expired_tasks.append((i, task))
    
    if expired_tasks:
        print("\n" + "=" * 50)
        print("⚠️  任务提醒！以下任务已到截止时间：")
        print("=" * 50)
        for i, task in expired_tasks:
            task_desc = task['description']
            deadline_str = task['deadline'].strftime("%Y-%m-%d %H:%M")
            print(f"  [{i+1}] {task_desc}")
            print(f"      截止时间: {deadline_str}")
        print("=" * 50 + "\n")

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

while True:
    check_reminders()
    
    print("\n---- TO DO LIST MENU ----")
    print("1. Add Task")
    print("2. Show Tasks")
    print("3. Delete Task")
    print("4. Exit")
    
    choice = input("Choose option (1-4): ")
    
    if choice == "1":
        new_task = input("Write your task: ")
        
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
            'deadline': deadline
        }
        tasks.append(task_dict)
        print("Task added successfully!")
    
    elif choice == "2":
        if len(tasks) == 0:
            print("No tasks available.")
        else:
            print("\nYour Tasks:")
            current_time = datetime.now()
            for i, t in enumerate(tasks, 1):
                task_desc = t['description']
                deadline = t['deadline']
                
                if deadline:
                    deadline_str = deadline.strftime("%Y-%m-%d %H:%M")
                    if current_time >= deadline:
                        status = "⚠️  OVERDUE"
                    else:
                        status = ""
                    print(f"{i}. {task_desc}")
                    print(f"   Deadline: {deadline_str} {status}")
                else:
                    print(f"{i}. {task_desc}")
                print()
    
    elif choice == "3":
        if len(tasks) == 0:
            print("Nothing to delete.")
        else:
            num = int(input("Enter task number to remove: "))
            if 1 <= num <= len(tasks):
                removed = tasks.pop(num - 1)
                print("Removed:", removed['description'])
            else:
                print("Invalid number.")
    
    elif choice == "4":
        print("Goodbye! Program closed.")
        break
    
    else:
        print("Wrong choice. Try again.")
