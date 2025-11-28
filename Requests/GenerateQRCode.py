"""
#Documentation
**Автор:** Малышкин Игорь(imalyshkin@xnet.kz)

**Тип запроса:** POST

**Назначение:** Метод позволяет сгенерировать QR код из переданного текста и прикрепить его в указанное поле типа изображение в указанном объекте.
Метож может выполняться ассинхронно, так как ожидание ответа от сервера будет приводить к зависанию всех активных сессий пользователей.

**Пример запроса:**
```
POST https://$gatewayURL$:$gatewayPort$/Requests/GenerateQRCode

JSON
    {
    "Response": "HTML|JSON",
    "Text":""
    }
```

**Параметры запроса:**

- *Response* - Не обязательно. Формат ответа. Возможные значения:
    - *HTML* - Ответ в формате HTML с встроенным изображением QR кода (по умолчанию).
    - *JSON* - Ответ в формате JSON с полем QRCode, содержащим QR код в формате base64.
- *Text* - Обязательно. Текст для конвертации в QR код.

**Пример ответа:**
```
Response Type: JSON
    {
    "Error":"",
    "QRCode":""
    }

Response Type: HTML
    <img src='data:image/png;base64,...'/>
```

**Поля ответа:**
JSON ответ содержит следующие поля:
- *Error* - Если при выполнении запроса произошла ошибка, в это поле будет записано описание ошибки.
- *QRCode* - В случае успешного выполнения запроса, в это поле будет записан сгенерированный QR код в формате base64 (только при указании Response: JSON).
HTML ответ содержит встроенное изображение QR кода.


**Возможные коды ответа:**

- *200* Запрос выполнен успешно
- *400* :
    - Missing 'Text' parameter: В запросе не передан текст для конвертации в QR код
- *404* Incorrect API method: Запрос выполнен с типом, отличным от POST

#/Documentation
"""


def run(objRequest, colConfig): 
    import qrcode, base64, io
#objRequest - Recieved by gateway HTTP request (see Flask documentation)
    strAPIMethod = "POST" #Use the required type of request (GET, POST, PUT, PATCH, etc.)
    objResponse = {}
    intCode = 200 #HTTP response status code
    if objRequest.method == strAPIMethod:
        #This is request JSON body. Keys and Values are case sensitive
        #Use strValue = objRequestData["key"] for simple values or strValue = objRequestData["parent_key"]["key"] for objects
        objRequestData = objRequest.get_json(silent=True) 
        if "Text" in objRequestData:
            objQRcode = qrcode.make(objRequestData["Text"], box_size=10, border=0).get_image()
            img_byte_arr = io.BytesIO()
            objQRcode.save(img_byte_arr, format='PNG')
            objQRcode = img_byte_arr.getvalue()
            objBase64 = base64.b64encode(objQRcode).decode('utf-8')
            strResponseType = "HTML"
            if "Response" in objRequestData:
                strResponseType = str(objRequestData["Response"]).upper()
            match strResponseType:
                case "JSON":
                    objResponse["QRCode"] = objBase64
                case _:
                    objResponse = "<img src='data:image/png;base64," + objBase64 + "'/>"
        else:
            objResponse["Error"] = "Missing 'Text' parameter"
            intCode = 400
    else:
        objResponse["Error"] = "Incorrect request"
        intCode = 404

    return objResponse, intCode