"""
#Documentation
**Автор:** Малышкин Игорь(imalyshkin@xnet.kz)

**Тип запроса:** PUT

**Назначение:** Метод позволяет прикрепить вложение к любой сущности в OMNITRACKER. В рамках данного метода также выполняется проверка на наличие поля для вложений.

**Пример запроса:**
```
PUT https://$gatewayURL$:$gatewayPort$/API/v1/General/AddAttachment

JSON
    {
    "UniqueId":"",
    "UserUniqueId":"",
    "Answer":"",
    "FileName":"",
    "FileContent":""
    }
```

**Параметры запроса:**

- *UniqueId* - Обязательно. Уникальный идентификатор объекта в которое будет добавляться вложение. 
- *UserId* - Обязательно. Уникальный идентификатор пользователя, от имени которого будет выполняться добавление вложения.
- *Comment* - Не обязательно. Примечание к вложению. Если заполнить, вместе с вложением в объект будет добавлено примечание.
- *FileName* - Обязательно. Имя файла вложения с расширением.
- *FileContent* - Обязательно. Содержимое файла вложения в формате Base64

**Пример ответа:**
```
JSON
    {
    "Error":""
    }
```

**Возможные коды ответа:**

- *201* Запрос выполнен успешно и новое вложение было создано. Тело ответа будет возвращено пустым
- *400* :
    - No OMNITRACKER object found by specified ID: Объект OMNITRACKER с указанным уникальным идентификатором не найден
    - No request ID specified: Не указан уникальный идентификатор объекта OMNITRACKER
    - No attachment field in specified OMNITRACKER object: В указанном объекте OMNITRACKER отсутствует поле для вложений
    - No permission to add attachment to specified OMNITRACKER object: Отсутствуют права на добавление вложений в указанный объект OMNITRACKER
    - No contact found: Контакт с указанным уникальным идентификатором не найден
    - No contact ID specified: Не указан уникальный идентификатор контакта
    - Person account disabled: Учетная запись контакта отключена
    - Error saving attachment: <Описание ошибки>: Ошибка при сохранении вложения
- *500* Внутренняя ошибка сервера
- *404* Incorrect API method: Запрос выполнен с типом, отличным от PUT

#/Documentation
"""


def run(objOtSession, objRequest): 
#objOtSession - Already connected to server otSession object (see OMNITRACKERs admin guide). Dont need to close session - its controls outside of this module
#objRequest - Recieved by gateway HTTP request (see Flask documentation)
    strAPIMethod = "PUT" #Use the required type of request (GET, POST, PUT, PATCH, etc.)
    objResponse = {}
    intCode = 201 #HTTP response status code
    if objRequest.method == strAPIMethod:
        #This is request JSON body. Keys and Values are case sensitive
        #Use strValue = objRequestData["key"] for simple values or strValue = objRequestData["parent_key"]["key"] for objects
        objRequestData = objRequest.get_json(silent=True) 
        objRequest = None
        objUser = None
        #Если задан UniqueId, получаем обращение, встроенной функцией
        if "UniqueId" in objRequestData:
            try:
                strUniqueId = int(objRequestData["UniqueId"])
                if strUniqueId > 0:
                    objRequest = objOtSession.GetRequestByUniqueId(strUniqueId)
            except:
                objResponse["Error"] = "No OMNITRACKER object found by specified ID"
                intCode = 400     
        else:
            objResponse["Error"] = "No request ID specified"
            intCode = 400
        #Если нашли объект, проверяем наличие поля для вложений и права на изменение этого поля
        if not objRequest == None:
            try:
                objPermissions = objRequest.Permissions
                intFieldId = objRequest.RequestFolder.UserFieldDefinitions("Attachments").UniqueID
                bolPermissions = objPermissions.HasPermissionForUserField(intFieldId, 47)
                if bolPermissions == False:
                    objRequest = None
                    objResponse["Error"] = "No permission to add attachment to specified OMNITRACKER object"
                    intCode = 400
            except:
                objRequest = None
                objResponse["Error"] = "No attachment field in specified OMNITRACKER object"
                intCode = 400
            
        #Если нашли объект и есть права на добавление вложений, ищем контакт, от лица которого будем вносить изменеиня
        if (not objRequest == None) and (bolPermissions == True):
            if "UserUniqueId" in objRequestData:
                try:
                    strUserUniqueId = int(objRequestData["UserUniqueId"])
                    if strUserUniqueId > 0:
                        objUser = objOtSession.GetRequestByUniqueId(strUserUniqueId)
                        if objUser.Fields("State").TValue.Alias == "Inactive":
                            objUser = None
                            objResponse["Error"] = "Person account disabled"
                            intCode = 400
                except:
                    objResponse["Error"] = "No contact found"
                    intCode = 400          
            else:
                objResponse["Error"] = "No contact ID specified"
                intCode = 400
        #Если нашли и обращение, и контакт, который будет его менять, пытаемся вносить изменения
        if not(objRequest == None) and not(objUser == None) and (bolPermissions == True):
            strAnswer = ""
            if "FileName" in objRequestData:
                strFileName = objRequestData["FileName"]
            if "FileContent" in objRequestData:
                strFilecontent = objRequestData["FileContent"]
            if strFileName != "" and strFilecontent != "":
                try:
                    if "Answer" in objRequestData:
                        strAnswer = objRequestData["Answer"]
                        colAnswers = objRequest.Fields("Answers").TValue
                        colAnswers.Add(f"{objUser.Name} приложил(-а) файл {strFileName} с примечанием: {strAnswer}")
                        objRequest.Fields("Answers").TValue = colAnswers
                    colAttachments = objRequest.Fields("Attachments").TValue
                    colAttachments.AddFileBase64(strFilecontent, strFileName, strAnswer)
                    objRequest.Fields("Attachments").TValue = colAttachments
                    #Сохраняем изменения
                    objRequest.SaveEx(1 + 256) #Без проверки разрешений и привелегий
                except Exception as objException:
                    objResponse["Error"] = "Error saving attachment: " + str(objException)
                    intCode = 400
    else:
        objResponse["Error"] = "Incorrect API method"
        intCode = 404

    return objResponse, intCode