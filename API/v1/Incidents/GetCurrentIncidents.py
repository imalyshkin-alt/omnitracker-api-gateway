"""
#Documentation
**Автор:** Малышкин Игорь(imalyshkin@xnet.kz)

**Тип запроса:** GET

**Назначение:** Метод возвращает список список актуальных обращений для указанного пользователя.
В зависимости от переданных в запросе параметров, актуальными являются либо открытые, либо недавно закрытые обращения, либо и те и другие

**Пример запроса:**
```
GET https://$gatewayURL$:$gatewayPort$/API/v1/Incidents/GetCurrentIncidents?
UniqueId=<id - число>
&TelegramLogin=<login>
&List={opened|solved|all}
```

**Параметры запроса:**

- *UniqueId* - Обязательно, может быть заменен на TelegramLogin. Уникальный идентификатор контакта, для которого нужно получить список обращений.
- *TelegramLogin* - Обязательно, может быть заменен на UniqueId. Логин контакта в Telegram, для которого нужно получить список обращений. Работает медленнее, чем UniqueId, также менее надежен, так как логин может быть не указан в системе.
- *List* - Не обязательно. Список обращенй, который нужно получить: opened - все открытые обращения; solved - все решенные и не оцененные обращения; all - и те и другие. Если данный параметр не задан, то сервис вернет список открытых обращений

**Пример ответа:**
```
JSON
    {
    "Error":"",
    "Requests":
            [
                {Объект ОТ},
                {Объект ОТ}
            ],
    }
```

**Поля ответа:**

- *Requests* - В блоке Requests будут возвращены все найденные объекты ОMNITRACKER.
- *Error* - Ошибка, возникшая при выполнении запроса, если таковая возникла.

В рамках блока Requests, каждый объект будет иметь следующий формат:
```
{
  "UniqueID" : "000000000",
  "Number" : "ХХХХ-00000000",
  "Name" : "Имя обращения, согласно правилам, заданным в папке",
  "Ttile" : "Тема обращения",
  "State" : "Статус обращения",
  "ReportingPerson" : "Заявитель обращения",
  "ReportingLocation" : "Адрес обращения",
  "ReportingCompany" : "Разговорное название организации заявителя",
  "ReportingCompanyOfficial" : "Официальное название организации заявителя",
  "Source" : "Источник обращения",
  "SolutionDescription" : "Решение обрашения",
  "Urgency" : "Срочность обращения",
  "Impact" : "Уровень влияния",
  "Priority" : "Приоритет",
  "CreationDate" : "Дата создания обращения",
  "ResolutionTargetDate" : "Крайний срок решения обращения, согласно срокам, утвержденным в договоре с заказчиком",
  "ResolutionSLAStoppedDate" : "Фактическое время решения обращения",
  "Mark" : "Оценка обращения",
  "Answers" : [
                {
                "Date" : "Дата и время примечания",
                "State" : "Статус обращения в момент написания примечания"
                "Text" : "Текст примечания"
                },
                {
                ...
                }
              ]
}

**Возможные коды ответа:**

- *200* Запрос выполнен успешно
- *400* :
    - There is no user ID in the request: В аргументах запроса не обнаружены ни UniqueId ни TelegramLogin, чтобы по ним можно было получить пользователя
    - No user with specified ID found: Контакт с указанным идентификатором не найден в базе данных OMNITRACKER
    - Person account disabled: Контакт найден в базе, но отключен
- *404* Incorrect API method: Запрос выполнен с типом, отличным от GET

#/Documentation
"""


def run(objOtSession, objRequest): 
#objOtSession - Already connected to server otSession object (see OMNITRACKERs admin guide). Dont need to close session - its controls outside of this module
#objRequest - Recieved by gateway HTTP request (see Flask documentation)
    strAPIMethod = "GET" #Use the required type of request (GET, POST, PUT, PATCH, etc.)
    objResponse = {}
    intCode = 200 #HTTP response status code
    if objRequest.method == strAPIMethod:
        #This is request arguments. Keys and Values are case sensitive
        #Use strValue = objRequestData["key"] for acces to request arguments
        objRequestData = objRequest.args
        objUser = None
        objFoundUser = None
        #Если задан UniqueId, получаем контакт, встроенной функцией
        if "UniqueId" in objRequestData:
            try:
                strUniqueId = int(objRequestData["UniqueId"])
                if strUniqueId > 0:
                    objFoundUser = objOtSession.GetRequestByUniqueId(strUniqueId)
            except:
                pass
        #Если задан TelegramLogin, ищем контакт через поиск
        elif "TelegramLogin" in objRequestData:
            try:
                strTelegramLogin = objRequestData["TelegramLogin"]
                if len("TelegramLogin") > 0:
                    objFolder = objOtSession.RequestFolders("Persons")
                    objFilter = objFolder.MakeFilter()
                    objFilter.SetUserField("TelegramLogin", strTelegramLogin)
                    objSearch = objFolder.CreateSearchRequest()
                    objSearch.UseDatabaseLocks = False
                    objSearch.Filter = objFilter
                    objSearch.Recursive = True
                    colRecords = objSearch.Execute()
                    if colRecords.Count > 0:
                        objFoundUser = colRecords(0)
            except:
                pass
        #Если не задан ни UniqueId, ни TelegramLogin, то возвращаем сообщение об ошибке
        else:
            objResponse["Error"] = "There is no person ID in the request"
            intCode = 400
        #Проверяем, что найденный аккаунт пользователя активен, и находится в правидьном каталоге 
        #(по UniqueId можно получить любой объект, и у него может оказаться поле статус)
        try:
            if objFoundUser.RequestFolder.Alias == "Persons" or objFoundUser.RequestFolder.Alias == "Persons_OT":
                if objFoundUser.Fields("State").TValue.ALias == "Inactive":
                    objResponse["Error"] = "Person account disabled"
                    intCode = 400
                else:
                    objUser = objFoundUser
        except:
            pass
        #Если контакт не найден - возвращаем сообщение об ошибке
        if objUser == None:
            objResponse["Error"] = "No person with specified ID found"
            intCode = 400
        #Если контакт нашелся, ищем обращения
        else:
            #Определяемся с типом искомых обращений (открытые/решенные/все)
            strList = "opened"
            if "List" in objRequestData:
                if objRequestData["List"] == "solved" or objRequestData["List"] == "all":
                    strList = objRequestData["List"]
            #Выполняем поиск
            objFolder = objOtSession.RequestFolders("Incidents")
            objFilter = objFolder.MakeFilter()
            objFilter1 = objFolder.MakeFilter()
            #Открытые
            if strList == "opened":
                objFilter.SetUserField("ReportingPerson", objUser)
                objFilter.SetUserField("State", "Rejected")
                objFilter.SetNegateField("State", True)
                objFilter1.SetUserField("ReportingPerson", objUser)
                objFilter1.SetUserField("State", "Solved")
                objFilter1.SetNegateField("State", True)
                objFilter.Combine(objFilter1, 1) #And
                objFilter1.Clear()
                objFilter1.SetUserField("ReportingPerson", objUser)
                objFilter1.SetUserField("State", "Closed")
                objFilter1.SetNegateField("State", True)
                objFilter.Combine(objFilter1, 1) #And
            #Решенные
            elif strList == "solved":
                objFilter.SetUserField("ReportingPerson", objUser)
                objFilter.SetUserField("State", "Solved")
                objFilter1.SetUserField("ReportingPerson", objUser)
                objFilter1.SetUserField("State", "Rejected")
                objFilter.Combine(objFilter1, 2) #Or
            #Все
            else:
                objFilter.SetUserField("ReportingPerson", objUser)
            objSearch = objFolder.CreateSearchRequest()
            objSearch.UseDatabaseLocks = False
            objSearch.Filter = objFilter
            objSearch.Recursive = False
            colRecords = objSearch.Execute()
            colResponseRecords = [] #Коллекция, в которую будем собирать объекты обращений
            #Если обращения нашлись, создаем их как объекты-словари, и помещаем в коллекцию
            if colRecords.Count > 0:
                for objIncident in colRecords:
                    objResponseRecord = {}
                    objResponseRecord["UniqueID"] = objIncident.UniqueId
                    objResponseRecord["Number"] = objIncident.Fields("Number").Value
                    objResponseRecord["Name"] = objIncident.Name
                    objResponseRecord["Ttile"] = objIncident.Fields("Title").TValue
                    objResponseRecord["State"] = objIncident.Fields("State").Value
                    objResponseRecord["ReportingPerson"] = objIncident.Fields("ReportingPerson").TValue.Fields("Title").TValue
                    objResponseRecord["ReportingLocation"] = objIncident.Fields("ReportingLocation").Value
                    objResponseRecord["ReportingCompany"] = objIncident.Fields("ReportingCompany").Value
                    objResponseRecord["ReportingCompanyOfficial"] = objIncident.Fields("ReportingCompany").TValue.Fields("FullNameComp").Value
                    objResponseRecord["Source"] = objIncident.Fields("Source").Value
                    objResponseRecord["SolutionDescription"] = objOtSession.Application.ConvertFormattedToPlainText(objIncident.Fields("SolutionDescription").TValue)
                    objResponseRecord["Urgency"] = objIncident.Fields("Urgency").Value
                    objResponseRecord["Impact"] = objIncident.Fields("Impact").Value
                    objResponseRecord["Priority"] = objIncident.Fields("Priority").Value
                    objResponseRecord["CreationDate"] = objIncident.Fields("CreationDate").Value
                    objResponseRecord["ResolutionTargetDate"] = objIncident.Fields("ResolutionTargetDate").Value
                    objResponseRecord["ResolutionSLAStoppedDate"] = objIncident.Fields("ResolutionSLAStoppedDate").Value
                    objResponseRecord["Mark"] = objIncident.Fields("Mark").Value
                    colAnswers = objIncident.Fields("Answers").TValue
                    colDictAnswers = []
                    for objAnswer in colAnswers:
                        objDictAnswer = {}
                        objDictAnswer["Date"] = str(objAnswer.Date).replace("+00:00", "")
                        objDictAnswer["State"] = objAnswer.State.Name
                        objDictAnswer["Text"] =  objAnswer.Text
                        colDictAnswers.append(objDictAnswer)
                    objResponseRecord["Answers"] = colDictAnswers
                    colResponseRecords.append(objResponseRecord)
            #Отправляем коллекцию собранных обращений в ответ
            objResponse["Requests"] = colResponseRecords
    else:
        objResponse["Error"] = "Incorrect API method"
        intCode = 404

    return objResponse, intCode