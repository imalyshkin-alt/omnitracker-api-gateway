"""
#Documentation
**Автор:** Малышкин Игорь(imalyshkin@xnet.kz)

**Тип запроса:** POST

**Назначение:** Метод служит для отправки электронных писем об ошибках в отдел разработки из надстройки OMNITACKER для Outlook.
При успешной отправке письма, метод возвращает пустой ответ с кодом 202. При ошибке отправки, возвращается описание ошибки.
Для успешного выполнения запроса, необходимо указать в заголовке Authorization Bearer токен доступа к Microsoft Graph API с правами на отправку писем от имени пользователя.

**Пример запроса:**
```
POST https://$gatewayURL$:$gatewayPort$/API/v1/OtOutlookAddIn/SendErrorMail
JSON
    {
    "Account": "",
    "Subject":"",
    "Body":""
}
```

**Параметры запроса:**

- *Account* - Обязательно. Учетная запись MS365, с которой будет отправлено письмо, в формате user@domain.
- *Subject* - Обязательно. Тема письма.
- *Body* - Обязательно. Текст письма. Может содержать HTML разметку.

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
    - Error sending email: Ошибка при попытке отправить письмо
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
        if "Account" in objRequestData and "Subject" in objRequestData and "Body" in objRequestData:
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
                strSubject = objRequestData["Subject"]
                strBody = objRequestData["Body"]
                objURLResponse = requests.post(f"https://graph.microsoft.com/v1.0/users/{strAccount}/sendMail",
                                            json={
                                                "message": {
                                                    "subject": strSubject,
                                                    "body": {
                                                        "contentType": "HTML",
                                                        "content": strBody
                                                    },
                                                    "toRecipients": [
                                                        {
                                                            "emailAddress": {
                                                                "address": "development@xnet.kz"
                                                            }
                                                        }
                                                    ],
                                                    },
                                                    
                                                    "saveToSentItems": "true"
                                                },
                                                headers={"Authorization": "Bearer " + strAppToken, "Content-Type": "application/json"}
                                                )
                if objURLResponse.status_code == 202:
                    pass
                elif objURLResponse.status_code == 401:
                    objResponse["Error"] = "Unauthorized"
                    intCode = 401
                else:
                    objResponse["Error"] = "Error sending email: " + str(objURLResponse.status_code) + " - " + objURLResponse.text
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