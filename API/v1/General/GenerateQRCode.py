"""
#Documentation
**Автор:** Малышкин Игорь(imalyshkin@xnet.kz)

**Тип запроса:** POST

**Назначение:** Метод позволяет сгенерировать QR код из переданного текста и прикрепить его в указанное поле типа изображение в указанном объекте.
Метож может выполняться ассинхронно, так как ожидание ответа от сервера будет приводить к зависанию всех активных сессий пользователей.

**Пример запроса:**
```
POST https://$gatewayURL$:$gatewayPort$/API/v1/General/GenerateQRCode

JSON
    {
    "UniqueId":"",
    "Field":"",
    "Text":""
    
    }
```

**Параметры запроса:**

- *UniqueId* - Обязательно. Уникальный идентификатор объекта, в который нужно прикрепить сгенерированный QR код.
- *Field* - Обязательно. Поле типа изображение, в которое нужно прикрепить сгенерированный QR код.
- *Text* - Обязательно. Текст для конвертации в QR код.

**Пример ответа:**
```
JSON
    {
    "Error":""
    }
```

**Поля ответа:**

- *Error* - Если при выполнении запроса произошла ошибка, в это поле будет записано описание ошибки. Если ошибок не произошло, тело ответа будет пустым.

**Возможные коды ответа:**

- *200* Запрос выполнен успешно
- *400* :
    - Missing 'UniqueId' parameter: В запросе не передан UniqueId запроса
    - Request with specified UniqueId not found: Объект с указанным UniqueId не найден
    - Field with specified name not found in request, or field is not of type image: В запросе не найдено поле с указанным именем, либо поле не является полем типа изображение
    - Missing 'Text' parameter: В запросе не передан текст для конвертации в QR код
- *404* Incorrect API method: Запрос выполнен с типом, отличным от POST

#/Documentation
"""


def run(objOtSession, objRequest): 
    import qrcode
#objOtSession - Already connected to server otSession object (see OMNITRACKERs admin guide). Dont need to close session - its controls outside of this module
#objRequest - Recieved by gateway HTTP request (see Flask documentation)
    strAPIMethod = "POST" #Use the required type of request (GET, POST, PUT, PATCH, etc.)
    objResponse = {}
    intCode = 200 #HTTP response status code
    if objRequest.method == strAPIMethod:
        #This is request JSON body. Keys and Values are case sensitive
        #Use strValue = objRequestData["key"] for simple values or strValue = objRequestData["parent_key"]["key"] for objects
        objRequestData = objRequest.get_json(silent=True) 
        #Сначала убедимся, что запрос с таким UniqueId существует
        objRequest = None
        if "uniqueId" in objRequestData:
            objRequest = objOtSession.GetRequestByUniqueId(objRequestData["uniqueId"])
            try:
                intUniqueId = 0
                intUniqueId = objRequest.UniqueId
                if intUniqueId <= 0:
                    objRequest = None
                    raise Exception
            except:
                objResponse["Error"] = "Request with specified UniqueId not found"
                intCode = 400
        else:
            objResponse["Error"] = "Missing 'UniqueId' parameter"
            intCode = 400
        #Теперь ищем поле в которое нужно будет прикрепить QR код
        if not objRequest is None:
            if "Field" in objRequestData:
                strfield = str(objRequestData["Field"])
                try:
                    intFieldId = 0
                    intFieldId = objRequest.RequestFolder.UserFieldDefinitions(strfield).UniqueID
                    if intFieldId <= 0:
                        raise Exception
                    else:
                        if objRequest.RequestFolder.UserFieldDefinitions(strfield).Type != 56:
                            raise Exception
                except:
                    strfield = ""
                    objResponse["Error"] = "Field with specified name not found in request, or field is not of type image"
                    intCode = 400
        if not objRequest is None and strfield != "":
            if "Text" in objRequestData:
                imgQRcode = qrcode.make(str(objRequestData["Text"]))
                objImage = objRequest.Fields(strfield).TValue
                objImage.Data = imgQRcode.tobytes()
                objRequest.Fields(strfield).TValue = objImage
                objRequest.Save(1 + 256)
            else:
                objResponse["Error"] = "Missing 'Text' parameter"
                intCode = 400
    else:
        objResponse["Error"] = "Incorrect API method"
        intCode = 404

    return objResponse, intCode