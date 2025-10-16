"""
#Documentation
**Автор:** Малышкин Игорь(imalyshkin@xnet.kz)

**Тип запроса:** POST

**Назначение:** Метод возвращает значение глобальной переменной по её имени.

**Пример запроса:**
```
POST https://$gatewayURL$:$gatewayPort$/API/v1/General/GetGlobalVariable

JSON
    {
    "Name":""
    }
```

**Параметры запроса:**

- *Name* - Обязательно. Имя глобальной переменной. 

**Пример ответа:**
```
JSON
    {
    "Name":"",
    "Value":""
    }
```

**Поля ответа:**

- *Name* - Имя запрошенной глобальной переменной. 
- *Value* - Значение переменной

**Возможные коды ответа:**

- *200* Запрос выполнен успешно
- *400* :
    - Global variable not found: Глобальная переменная с указанным именем не найдена
- *404* Incorrect API method: Запрос выполнен с типом, отличным от POST

#/Documentation
"""


def run(objOtSession, objRequest): 
#objOtSession - Already connected to server otSession object (see OMNITRACKERs admin guide). Dont need to close session - its controls outside of this module
#objRequest - Recieved by gateway HTTP request (see Flask documentation)
    strAPIMethod = "POST" #Use the required type of request (GET, POST, PUT, PATCH, etc.)
    objResponse = {}
    intCode = 200 #HTTP response status code
    if objRequest.method == strAPIMethod:
        #This is request JSON body. Keys and Values are case sensitive
        #Use strValue = objRequestData["key"] for simple values or strValue = objRequestData["parent_key"]["key"] for objects
        objRequestData = objRequest.get_json(silent=True) 
        strName = objRequestData["Name"]
        objFolder = objOtSession.RequestFolders("System:GlobalVariables")
        objFilter = objFolder.MakeFilter()
        objFilter.SetUserField("Title", strName)
        objSearch = objFolder.CreateSearchRequest()
        objSearch.UseDatabaseLocks = False
        objSearch.Filter = objFilter
        objSearch.Recursive = True
        colObjects = objSearch.Execute()
        if colObjects.Count > 0:
            objGlobalVariable = colObjects(0)
            objResponse["Name"] = objGlobalVariable.Fields("Title").TValue
            objResponse["Value"] = objGlobalVariable.Fields("Value").TValue
        else:
            objResponse["Error"] = "Global variable not found"
            intCode = 400
        #Place here a code that will form a response to a request
        #Your code must return dictionary, named objResponse, and HTTP responce status code in intCode variable
        #Its already created, so fel free use objResponse["key"] = "Value" to add values
        #This dictionary automatically will convert to JSON response
    else:
        objResponse["Error"] = "Incorrect API method"
        intCode = 404

    return objResponse, intCode