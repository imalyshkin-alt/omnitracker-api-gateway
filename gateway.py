from flask import Flask, request

app = Flask(__name__)

'''Чтобы не хардкодить пути методов, здесь используется динамический импорт 
    модулей из подкаталога API.
    Каждый API метод должен быть реализован в отдельном файле в каталоге /API.
    Методы могут располагаться в подкаталогах (/API/SomeFolder/MethodName).
    Шаблоны для создания новых методов располагаются в каталоге MethodTemplates.
'''
@app.route('/API/<path:APIMethod>', methods=['GET', 'POST'])
def RunApiMethod(strAPIMethod):
    print(f"API.{strAPIMethod}")
    import importlib
    objAPIModule = importlib.import_module(f"API.{strAPIMethod}")
    return objAPIModule.run(request)
    
    
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)