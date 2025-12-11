from pymongo import MongoClient
from pymongo.server_api import ServerApi
from functools import wraps
from pymongo.errors import PyMongoError

client = MongoClient(
    "mongodb+srv://goitlearn:NWvbU56INp6a2ZvE@cluster0.s8u8jp9.mongodb.net/?appName=Cluster0",

    server_api=ServerApi('1')
)

db = client.cats

# --- декоратор для обробки базових помилок
def input_error(func):
    @wraps(func)
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except IndexError:
            return "Помилка: Ви забули ввести дані"
        except ValueError:
            return "Помилка: Введено некоректні дані (наприклад, літери замість цифр для віку)."
        except PyMongoError as e:
            return f"Помилка бази даних: {e}"
        except Exception as e:
            return f"Інша помилка: {e}"
    return inner


# --- функції читання
def read_all():
    all_results_db = db.cats.find({})
    return all_results_db

@input_error
def read(name: list):
    result_db = db.cats.find_one({"name": name[0]},{"_id": 0})
    # --- перевірка на наявність таких даних в бд
    if result_db:
        return result_db
    return "Такого кота немає в базі"

# --- функції оновлення
@input_error
def update_age(args: list):
    name, new_age = args[0], args[1]
    result_db = db.cats.update_one({"name": name}, {"$set": {"age": int(new_age)}}, upsert=False)
    # --- перевірка на наявність дій в бд якщо більше 0 то дія пройшла успішно
    if result_db.matched_count > 0:
        return f"Успішно оновлено вік кота {name}."
    return "Кота з таким ім'ям не знайдено."

@input_error
def update_feature(args: list):
    name, new_feature = args[0], args[1:]
    result_db = db.cats.update_one({"name": name}, {"$push": {"features": {"$each": new_feature}}})
    # --- перевірка на наявність дій в бд якщо більше 0 то дія пройшла успішно
    if result_db.matched_count > 0:
        return f"Характеристики додано для кота {name}."
    return "Кота з таким ім'ям не знайдено."

# --- функції видалення
@input_error
def delete(args: list):
    name = args[0]
    result_db = db.cats.delete_one({"name": name})
    # --- перевірка на наявність дій в бд якщо більше 0 то дія пройшла успішно
    if result_db.deleted_count > 0:
        return f"Кота {name} видалено."
    return "Кота з таким ім'ям не знайдено."

@input_error
def delete_all():
    result_db = db.cats.delete_many({})
    return result_db

# --- функція читання рядків команд

def parse_input(user_input):
    cmd, *args = user_input.split()
    cmd = cmd.strip().lower()
    return cmd, args

def main():
    while True:
        user_input = input("Enter a command: ")
        # --- захист від порожнього вводу
        try:
            command, args = parse_input(user_input)
        except ValueError:
            print("Некоректна команда")
            continue

        if command == "exit":
            break
        elif command == "read_all":
            # всі записи з колекції
            k = 0
            for i in read_all():
                k+=1
                print(f"{k}. {i}")
        elif command == "read":
            #документ по-імені введеному через термінал
            print(read(args))
        elif command == "update_age":
            # оновлення віку за ім'я кота
            print(update_age(args))
        elif command == "update_feature":
            # оновлення характеристики за ім'я кота
            print(update_feature(args))
        elif command == "delete":
            # видалення документа за ім'ям
            print(delete(args))
        elif command == "delete_all":
            # видалення всіх документів
            print(delete_all())
        else:
            print("Invalid command.")


if __name__ == '__main__':
    main()