"""
#Documentation
**Автор:** ФИО(email@xnet.kz)

**Тип запроса:** POST

**Назначение:** Опишите назначение метода

**Пример запроса:**
```
POST https://$gatewayURL$:$gatewayPort$/API/

JSON
    {
    "par1":"",
    "par2":""
    }
```

**Параметры запроса:**

- *par1* - Обязательно. 
- *par2* - Не обязательно. 

**Пример ответа:**
```
JSON
    {
    "par3":"",
    "par4":""
    }
```

**Поля ответа:**

- *par3* - 
- *par4* - 

**Возможные коды ответа:**

- *200* Запрос выполнен успешно
- *400* :
    - 
- *404* Incorrect API method: Запрос выполнен с типом, отличным от POST

#/Documentation
"""


def run(objOtSession, objRequest): 
#objOtSession - Already connected to server otSession object (see OMNITRACKERs admin guide). Dont need to close session - its controls outside of this module
#objRequest - Recieved by gateway HTTP request (see Flask documentation)
    from Modules.BaseFunctions import WriteLog
    WriteLog(f"Executing request ({objRequest.method}) {objRequest.path}", "DEBUG")
    strAPIMethod = "POST" #Use the required type of request (GET, POST, PUT, PATCH, etc.)
    objResponse = {}
    intCode = 200 #HTTP response status code
    if objRequest.method == strAPIMethod:
        #This is request JSON body. Keys and Values are case sensitive
        #Use strValue = objRequestData["key"] for simple values or strValue = objRequestData["parent_key"]["key"] for objects
        objRequestData = objRequest.get_json(silent=True) 

        #Place here a code that will form a response to a request
        #Your code must return dictionary, named objResponse, and HTTP responce status code in intCode variable
        #Its already created, so fel free user objResponse["key"] = "Value" to add values
        #This dictionary automatically will convert to JSON response
    else:
        objResponse["Error"] = "Incorrect API method"
        intCode = 404

    WriteLog(f"Request ({objRequest.method}) {objRequest.path} executed sucsessfull", "DEBUG")
    return objResponse, intCode