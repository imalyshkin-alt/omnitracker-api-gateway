"""
#Documentation
**Автор:** Малышкин Игорь(imalyshkin@xnet.kz)

**Тип запроса:** POST

**Назначение:** Метод служит для пересылки электронных писем из надстройки OMNITACKER для Outlook на attach@xnet.kz, для дальнейшего прикрепления к объектам в OMNITRACKER.
При успешной пересылке письма, метод возвращает пустой ответ с кодом 202. При ошибке отправки, возвращается описание ошибки.
Для успешного выполнения запроса, необходимо указать в заголовке Authorization Bearer токен доступа к Microsoft Graph API с правами на отправку писем от имени пользователя.

**Пример запроса:**
```
POST https://$gatewayURL$:$gatewayPort$/API/v1/OtOutlookAddIn/AttachMailToOTObject

JSON
    {
    "Account": "",
    "Subject":"",
    "MessageId":"",
    "ObjectNumber":""
    }
```

**Параметры запроса:**

- *Account* - Обязательно. Учетная запись MS365, с которой будет отправлено письмо, в формате user@domain.
- *Subject* - Обязательно. Тема письма.
- *MessageId* - Обязательно. Идентификатор пересылаемого письма в формате "<...@domain>".
- *ObjectNumber* - Обязательно. Номер объекта в OMNITRACKER, к которому будет прикреплено пересылаемое письмо.

**Пример ответа:**
```
Response Type: JSON
    {
    "Error":""
    }

```

**Поля ответа:**
JSON ответ содержит следующие поля:
- *Error* - Если при выполнении запроса произошла ошибка, в это поле будет записано описание ошибки.


**Возможные коды ответа:**

- *202* Запрос выполнен успешно
- *400* :
    - Missing parameter: В запросе не передан один из обязательных параметров
    - Error when try to forward mail: Ошибка при попытке переслать письмо
    - Error when try to add object number to enail subject: Ошибка при попытке добавить номер объекта в тему письма
    - Error retrieving Microsoft365 access token: Ошибка при попытке получить токен доступа к Microsoft365
- *401* Unauthorized: Ошибка аутентификации. Вероятно в запросе отсутствует или неверен заголовок Authorization.
- *404* Incorrect API method: Запрос выполнен с типом, отличным от POST

#/Documentation
"""


def run(objOtSession, objRequest): 
    import requests
#objRequest - Recieved by gateway HTTP request (see Flask documentation)
    strAPIMethod = "POST" #Use the required type of request (GET, POST, PUT, PATCH, etc.)
    objResponse = {}
    intCode = 202 #HTTP response status code
    if objRequest.method == strAPIMethod:
        #This is request JSON body. Keys and Values are case sensitive
        #Use strValue = objRequestData["key"] for simple values or strValue = objRequestData["parent_key"]["key"] for objects
        objRequestData = objRequest.get_json(silent=True) 
        if "Account" in objRequestData and "Subject" in objRequestData and "MessageId" in objRequestData and "ObjectNumber" in objRequestData:
            #Get appication access token from OMNITRACKER
            objFolder = objOtSession.RequestFolders("System:GlobalVariables")
            objFilter = objFolder.MakeFilter()
            objFilter.SetUserField("Title", "Office 365: Токен аутентификации")
            objSearch = objFolder.CreateSearchRequest()
            objSearch.UseDatabaseLocks = False
            objSearch.Filter = objFilter
            objSearch.Recursive = True
            colObjects = objSearch.Execute()
            if colObjects.Count > 0:
                objGlobalVariable = colObjects(0)
                strAppToken = objGlobalVariable.Fields("Value").TValue
                strAccount = objRequestData["Account"]
                strSubject = objRequestData["Subject"] + f" ({objRequestData["ObjectNumber"]})"
                strMessageId = objRequestData["MessageId"]
                objURLResponse = requests.patch(f"https://graph.microsoft.com/v1.0/users/{strAccount}/messages/{strMessageId}",
                                            json={"subject": strSubject},
                                                headers={"Authorization": "Bearer " + strAppToken, "Content-Type": "application/json"}
                                                )
                if objURLResponse.status_code == 200:
                    objURLResponse = requests.post(f"https://graph.microsoft.com/v1.0/users/{strAccount}/messages/{strMessageId}/forward",
                                                json={
                                                        "comment": "Переслано из надстройки OMNITRACKER для Outlook",
                                                        "toRecipients": [
                                                            {
                                                            "emailAddress": {
                                                                "name": "Привязка писем к объекту OMNITRACKER",
                                                                "address": "attach@xnet.kz"
                                                            }
                                                            }
                                                        ]
                                                        },
                                                headers={"Authorization": "Bearer " + strAppToken, "Content-Type": "application/json"}
                                                )
                    if objURLResponse.status_code == 202:
                        pass
                    else:
                        objResponse["Error"] = "Error when try to forward mail: " + str(objURLResponse.status_code) + " - " + objURLResponse.text
                        intCode = 400
                elif objURLResponse.status_code == 401:
                    objResponse["Error"] = "Unauthorized"
                    intCode = 401
                else:
                    objResponse["Error"] = "Error when try to add object number to enail subject: " + str(objURLResponse.status_code) + " - " + objURLResponse.text
                    intCode = 400
            else:
                objResponse["Error"] = "Error retrieving Microsoft365 access token"
                intCode = 400
        else:
            objResponse["Error"] = "Missing parameter"
            intCode = 400
    else:
        objResponse["Error"] = "Incorrect request"
        intCode = 404

    return objResponse, intCode