"""
#Documentation
**Автор:** Малышкин Игорь(imalyshkin@xnet.kz)

**Тип запроса:** POST

**Назначение:** Метод создает новое обращение на основании данных, полученных в запросе

**Пример запроса:**
```
POST https://$gatewayURL$:$gatewayPort$/API/v1/Incidents/NewIncident

JSON
    {
    "UserUniqueId":,
    "Title":"",
    "Source":""
    "DescriptionFormat":"text|html",
    "Description":""
    }
```

**Параметры запроса:**

- *UserUniqueId* - Обязательно. 
- *Title* - Не обязательно. Текст, который будет помещен в тему обращения. Если этот параметр не передан, либо пуст, то вместо темы будет подставлена стандартная текстовка/заглушка "Обращение без темы". Даже если вам нечем заполнить тему обращения, как минимум передавайте тему вида "Обращение из название_источника". Это позволит хоть как-то дифференцировать обращения в базе данных OMNITRACKER.
- *Source* - Не обязательно, но крайне рекомендуется. Определяет источник поступления обращения. Если не будет передано, источник будет указан как "(Не определено)" Может принимать следующие значения:
    - Messenger - Обращение поступило из мессенджера
    - Call - Обращение поступило из телефонного звонка
    - Personal Request - Обращение поступило из личного обращения человека
    - Email - Обращение поступило из электронной почты
    - WorkingMail - Обращение поступило из служебного или официального письма
    - Monitoring - Обращение поступило из системы мониторинга
    - VoiceUnit - Обращение поступило из голосовой почты
    - Other - Обращение поступило из другого источника
    - Web - Обращение поступило с веб сайта
    - Fax - Обращение поступило по факсу
    - Event - Обращение поступило из автоматически сгенерированного события
    - SelfServicePortal - Обращение поступило с портала самообслуживания
- *DescriptionFormat* - Не обязательно. Параметр, определяющий формат отправляемого обращения: text - простой текст; html - html документ (может начинаться как полноценно с <html>, так и просто содержать текст, отформатированный с помощью произвольных HTML тегов). Если это параметр не передан, либо пуст, то по умолчанию используется text 
- *Description* - Обязательно. Текст, описывающий суть обращения. Формат в котором должны передаваться данные зависит от параметра DescriptionFormat

**Пример ответа:**
```
JSON
    {
    "Error":"",
    "Request":{Объект ОТ}
    }
```

**Поля ответа:**

- *Request* - В блоке Request будет возвращен объект созданного обращения.
- *Error* - Ошибка, возникшая при выполнении запроса, если таковая возникла.

В рамках блока Request, объект будет иметь следующий формат:
```
JSON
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
```

**Возможные коды ответа:**

- *201* Запрос выполнен успешно
- *400* :
    - No contact ID specified: Запрос не содержал UniqueId контакта
    - No contact found: Не найдено контакта с указанным UniqueId
    - Person account disabled: Контакт найден в базе, но отключен
    - No incident description specified: В запросе не найден параметр Description
    - Incident description is empty: В запросе передано пустое описание
    - Также, если при попытке сохранения обращения в OMNITRACKER возникнет ошибка, она также будет возвращена.
- *404* Incorrect API method: Запрос выполнен с типом, отличным от POST

#/Documentation
"""


def run(objOtSession, objRequest): 
#objOtSession - Already connected to server otSession object (see OMNITRACKERs admin guide). Dont need to close session - its controls outside of this module
#objRequest - Recieved by gateway HTTP request (see Flask documentation)
    strAPIMethod = "POST" #Use the required type of request (GET, POST, PUT, PATCH, etc.)
    objResponse = {}
    intCode = 201 #HTTP response status code
    if objRequest.method == strAPIMethod:
        #This is request JSON body. Keys and Values are case sensitive
        #Use strValue = objRequestData["key"] for simple values or strValue = objRequestData["parent_key"]["key"] for objects
        objRequestData = objRequest.get_json(silent=True) 
        #Ищем контакт, от лица которого будем создавать обращение
        objUser = None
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
        if not objUser == None:
            #Тема
            strtitle = "Обращение без темы"
            if "Title" in objRequestData:
                if len(objRequestData["Title"]) > 0:
                    strtitle = objRequestData["Title"]
            #Описание
            if "Description" in objRequestData:
                strDescription = objRequestData["Description"]
                if len(strDescription) == 0:
                    objResponse["Error"] = "Incident description is empty"
                    intCode = 400
            else:
                objResponse["Error"] = "No incident description specified"
                intCode = 400
            #Источник обращения
            strSource = "(not specified)"
            if "Source" in objRequestData:
                strAvailableSources = ("Messenger", "Call", "Personal" "Request", "Email", "WorkingMail", "Monitoring", "VoiceUnit", "Other", "Web", "Fax", "Event", "SelfServicePortal")
                if objRequestData["Source"] in strAvailableSources:
                    strSource = objRequestData["Source"]

        #Если у нас есть контакт, и описание обращения, пытаемся создать его
        if not(objUser == None) and len(strDescription) > 0:
            objFolder = objOtSession.RequestFolders("Incidents")
            objIncident = objUser.Clone(objFolder, "FromPerson", False)
            objIncident.Fields("Source").TValue = strSource
            objIncident.Fields("Title").TValue = strtitle
            objIncident.Fields("Description").TValue = strDescription
            #Пробуем сохранить обращение
            try:
                objIncident.SaveEx(1 + 256) #Ignore permissions and privilegies
                #Если сохранились без ошибок, формируем ответ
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
                objResponse["Request"] = objResponseRecord
            except Exception as objException:
                objResponse["Error"] = str(objException)
                intCode = 400
    else:
        objResponse["Error"] = "Incorrect API method"
        intCode = 404

    return objResponse, intCode