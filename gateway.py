from flask import Flask, request

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'GET':
        return 'Получен GET запрос'
    elif request.method == 'POST':
        data = request.get_json(silent=True) or request.form
        return f'Получен POST запрос с данными: {data}'
    
@app.route('/GetObjects', methods=['POST'])
def test():
    import Endpoints.GetObjects as GetObjectsModule
    return GetObjectsModule.GetObjects(request.get_json(silent=True) or request.form)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)