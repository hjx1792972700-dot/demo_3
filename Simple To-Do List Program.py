# Simple To-Do List Program

tasks = []   # empty list to store tasks

while True:
    print("\n---- TO DO LIST MENU ----")
    print("1. Add Task")
    print("2. Show Tasks")
    print("3. Delete Task")
    print("4. Exit")

    choice = input("Choose option (1-4): ")

    # add task
    if choice == "1":
        new_task = input("Write your task: ")
        tasks.append(new_task)
        print("Task added successfully!")

    # show tasks
    elif choice == "2":
        if len(tasks) == 0:
            print("No tasks available.")
        else:
            print("\nYour Tasks:")
            i = 1
            for t in tasks:
                print(str(i) + ".", t)
                i += 1

    # delete task
    elif choice == "3":
        if len(tasks) == 0:
            print("Nothing to delete.")
        else:
            num = int(input("Enter task number to remove: "))
            if 1 <= num <= len(tasks):
                removed = tasks.pop(num - 1)
                print("Removed:", removed)
            else:
                print("Invalid number.")

    # exit program
    elif choice == "4":
        print("Goodbye! Program closed.")
        break

    else:
        print("Wrong choice. Try again.")
