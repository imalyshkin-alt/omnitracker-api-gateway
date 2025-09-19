import Modules.BaseFunctions as BaseFunctions

#Считываем настройки программы 
colConfig = dict(BaseFunctions.LoadConfig())

#Формируем путь для логов
#Запись в лог выполняется командой BaseFunctions.WriteLog("Some message")
from datetime import date
import os
dirname = os.path.dirname(__file__)
strLogPath = colConfig["gateway"]["logpath"]
if strLogPath[0] == '.':
    strLogPath = dirname + strLogPath[1:]
if strLogPath[-1] != '/':
    strLogPath += '/'
os.makedirs(strLogPath, exist_ok=True)


#Создаем обработчик входящих подключений
from flask import Flask, request
app = Flask(__name__)

'''Чтобы не хардкодить пути, здесь используется динамический импорт модулей из подкаталога API.
    Каждый API метод должен быть реализован в отдельном файле в каталоге API.
    Методы могут располагаться в подкаталогах (/API/SomeFolder/SomeMethod).
    Шаблоны для создания новых методов располагаются в каталоге MethodTemplates.
'''
@app.route('/API/<path:APIMethod>', methods=['GET', 'POST'])
def RunApiMethod(strAPIMethod):
    import importlib
    objAPIModule = importlib.import_module(f"API.{strAPIMethod}")
    return objAPIModule.run(request)

if __name__ == '__main__':
    BaseFunctions.WriteLog("Gateway server started")
    app.run(host='0.0.0.0', port=8080)
    BaseFunctions.WriteLog("Gateway server stopped")