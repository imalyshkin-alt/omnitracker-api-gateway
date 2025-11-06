"""
#Documentation
**Автор:** Малышкин Игорь(imalyshkin@xnet.kz)

**Тип запроса:** PATCH

**Назначение:** Метод служит для внесения изменений в объекты обращений. Помимо обязательных полей достаточно указывать только те поля, значения которых необходимо изменить.
В ответ будет отправлен объект, содержащий данные измененного обращения.
В случае, поптыки выполнить единично действие, недопустимое по логике OMNITRACKER (например оценить еще открытое обращение), ошибка будет возвращена с кодом 400.
Однако, при отправке одновременно нескольких действий, часть из которых вызвала ошибку, а часть отработала успешно, будет возвращен ответ с кодом 200, содержащий и объект обращения после изменений, и список ошибок по не выполненным изменениям.

**Пример запроса:**
```
PATCH https://$gatewayURL$:$gatewayPort$/API/v1/Incidents/ModifyIncident

JSON
    {
    "UniqueId":0000000,
    "UserUniqueId":0000000,
    "NoPermissionCheck":true|false,
    "Answer":"",
    "Mark":-2|-1|0|1|2,
    "Reopen":true|false,
    "Reject":true|false,
    "Subscribe":true|false,
    "Urgency":"Low|Normal|High|Immediately"
    }
```

**Параметры запроса:**

- *UniqueId* - Обязательно. Число. Уникальный идентификатор обращения, в который будут вноситься изменения.
- *UserUniqueId* - Обязательно. Число. Уникальный идентификатор контакта, от лица которого будут вноситься изменения
- *NoPermissionCheck* - Не обязательно. Булева переменная. Отключает проверку того, что пользователь может вносить изменения в обращения. Без особой необходимости использовать НЕ РЕКОМЕНДУЕТСЯ!
- *Answer* - Не обязательно. Текст, который будет добавлен как новое причание в обращение, с указанием авторства от лица пользователя, чей ID передан в UserUniqueId. Простой текст, без форматирования и изображений.
- *Mark* - Не обязательно. Число. Оценка обращения, где Отвратительно = -2, Плохо = -1, Нейтрально = 0, Хорошо = 1, Отлично = 2. Может быть применена только к обращшенияем в статусе Решен.
- *Reopen* - Не обязательно. Булева переменная. true, чтобы вернуть обращение в повторную обработку. Применимо только для обращений в статусе Отклонено и Решено. Вместе с возвратом, в поле Answer(Примечания) желательно указать причину возврата. Если этого не сделать в качестве причины будет добавлена стандартная фраза-заглушка.
- *Reject* - Не обязательно. Булева переменная. true, чтобы отклонить обращение. Применимо только для не Решенных и не Отклоненных обращений. Вместе с отклонением, в поле Answer(Примечания) желательно указать причину отклонения. Если этого не сделать в качестве причины будет добавлена стандартная фраза-заглушка.
- *Subscribe* - Не обязательно. Подписаться на уведомления об изменеинях статуса заявки и добавлении новых примечаний.
- *Urgency* - Не обязательно. Текст, указывающий на новую срочность обращения, где Низкая = Low, Обычшая = Normal, Высокая = High, Немедленно = Immediately. Применимо только для открытых обращений.

**Пример ответа:**
```
JSON
    {
    "Error":"",
    "Request":{Объект ОТ}
    }
```

**Поля ответа:**

- *Request* - В блоке Request будет возвращен объект отрадактированного обращения.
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

- *200* Запрос выполнен успешно
- *400* :
    - No incident ID specified: Запрос не содержал UniqueId обращения
    - No incident found: Не найдено обращения с указанным UniqueId
    - Incident already archieved: Обращение найдено, но оно уже перемещено в архив и доступно только для чтения
    - No contact ID specified: Запрос не содержал UniqueId контакта
    - No contact found: Не найдено контакта с указанным UniqueId
    - Person account disabled: Контакт найден в базе, но отключен
    - Reject failed: Incident already closed: Попытка отклонения обращения была не удачной по причине того, что обращение уже в одном из конечных статусов
    - Reopen failed: Incident is still opened: Попытка возврата обращения в повторную обработку была неудачной, так как обращение еще отркрыто
    - Urgency change failed: Unknown value: Попытка изменения срочности неудачна, так как в запросе было передано неверное значение
    - Mark change failed: Incident still opened: Нельзя оценить еще открыторе обращение
    - Mark change failed: Not numeric value: В параметре Mark переданы не числовые даные
    - Mark change failed: Incorrect value: Оценка, переданная в параметре Mark находится за рамками допустимый границ (от -2 до 2)
    - Subscribtion failed: No email or Telegram: Невозможно подписаться на обращение, так как у контакта не заполнены ни адрес электронной почты, ни логин в Telegram
- *404* Incorrect API method: Запрос выполнен с типом, отличным от PATCH

#/Documentation
"""


def run(objOtSession, objRequest): 
#objOtSession - Already connected to server otSession object (see OMNITRACKERs admin guide). Dont need to close session - its controls outside of this module
#objRequest - Recieved by gateway HTTP request (see Flask documentation)
    strAPIMethod = "PATCH" #Use the required type of request (GET, POST, PUT, PATCH, etc.)
    objResponse = {}
    intCode = 200 #HTTP response status code
    if objRequest.method == strAPIMethod:
        #This is request JSON body. Keys and Values are case sensitive
        #Use strValue = objRequestData["key"] for simple values or strValue = objRequestData["parent_key"]["key"] for objects
        objRequestData = objRequest.get_json(silent=True) 
        objIncident = None
        objUser = None
        #Если задан UniqueId, получаем обращение, встроенной функцией
        if "UniqueId" in objRequestData:
            try:
                strUniqueId = int(objRequestData["UniqueId"])
                if strUniqueId > 0:
                    objIncident = objOtSession.GetRequestByUniqueId(strUniqueId)
                    if objIncident.RequestFolder.Alias == "ClosedIncidents":
                        objIncident = None
                        objResponse["Error"] = "Incident already archieved"
                        intCode = 400
            except:
                pass
            finally:
                if objIncident == None:
                    objResponse["Error"] = "No incident found"
                    intCode = 400
        else:
            objResponse["Error"] = "No incident ID specified"
            intCode = 400
        #Если нашли обращение, ищем контакт, от лица которого будем вносить изменеиня
        if not objIncident == None:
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
                    pass
                finally:
                    if objIncident == None:
                        objResponse["Error"] = "No contact found"
                        intCode = 400
            else:
                objResponse["Error"] = "No contact ID specified"
                intCode = 400
        #Если нашли и обращение, и контакт, который будет его менять, пытаемся вносить изменения
        if not(objIncident == None) and not(objUser == None):
            #Убеждаемся, что переданный контакт - заявитель обращения
            bolPermission = False 
            #Если в теле запроса указано игнорирование разрешений, то считаем что они есть
            if "NoPermissionCheck" in objRequestData:
                if bool(objRequestData["NoPermissionCheck"]) == True:
                    bolPermission = True
            else:
            #Иначе разрешаем изменения только если указанный в запросе контакт является заявителем обращения
                if objUser.UniqueId == objIncident.Fields("ReportingPerson").TValue.UniqueId:
                    bolPermission = True
            
            strIncState = objIncident.Fields("State").TValue.Alias #Статус обращения
            intChangesCount = 0 #Количество изменений. Нужно для определения кода ответа
            strError = "" #Если изменений будет много, ошибок может быть больше одной
            #Блок изменений, требующий проверки разрешений
            if bolPermission == True:
                #Отклонение обращения
                if "Reject" in objRequestData:
                    intChangesCount += 1
                    if bool(objRequestData["Reject"]) == True:
                        colFinishStates = ("Rejected", "Solved", "Closed")
                        if not strIncState in colFinishStates:
                            objIncident.Fields("State").TValue = "Rejected"
                            if "Answer" in objRequestData:
                                strAnswer = objRequestData["Answer"]
                                if len(strAnswer) > 0:
                                    strAnswer = f"{objUser.Name} отклонил(-а) обращение с примечанием: {strAnswer}"
                                else:
                                    strAnswer = f"{objUser.Name} отклонил(-а) без указания причин"
                            colAnswers = objIncident.Fields("Answers").TValue
                            colAnswers.Add(strAnswer)
                            objIncident.Fields("SolutionDescription").TValue = "Отклонено по пожеланию заявителя"
                            objIncident.Fields("Answers").TValue = colAnswers
                        else:
                            strError += "Reject failed: Incident already closed; "
                #Повторная обработка обращения
                if "Reopen" in objRequestData:
                    intChangesCount += 1
                    if bool(objRequestData["Reopen"]) == True:
                        colAllowedStates = ("Rejected", "Solved")
                        if strIncState in colAllowedStates:
                            objIncident.Fields("State").TValue = "Reopened"
                            if "Answer" in objRequestData:
                                strAnswer = objRequestData["Answer"]
                                if len(strAnswer) > 0:
                                    strAnswer = f"{objUser.Name} вернул(-а) обращение в порвторную обработку с примечанием: {strAnswer}"
                                else:
                                    strAnswer = f"{objUser.Name} вернул(-а) обращение в порвторную обработку без указания причин"
                            colAnswers = objIncident.Fields("Answers").TValue
                            colAnswers.Add(strAnswer)
                            objIncident.Fields("Answers").TValue = colAnswers
                        else:
                            strError += "Reopen failed: Incident is still opened; "
                #Изменеиня срочности
                if "Urgency" in objRequestData:
                    intChangesCount += 1
                    strUrgency = objRequestData["Urgency"]
                    colAvailableUrgency = ("Low", "Normal", "High", "Immediately")
                    if strUrgency in colAvailableUrgency:
                        objIncident.Fields("Urgency").TValue = strUrgency
                    else:
                        strError += "Urgency change failed: Unknown value"
                #Оценка
                if "Mark" in objRequestData:
                    intChangesCount += 1
                    colAllowedStates = ("Rejected", "Solved")
                    if strIncState in colAllowedStates:
                        intMark = -100
                        try:
                            intMark = int(objRequestData["Mark"])
                        except:
                            strError += "Mark change failed: Not numeric value"
                        if 3 > intMark > -3:
                            objIncident.Fields("Mark").TValue = str(intMark)
                        else:
                            strError += "Mark change failed: Incorrect value"
                    else:
                        strError += "Mark change failed: Incident still opened"
            #Эти изменения не требую проверки разрешений, так как подписки и примечания разрешены для всех    
            #Добавление примечания
            if "Answer" in objRequestData:
                #Если в запросе есть попытка отклонение или переоткрытия, то примечание относится к ним, и отдельно добавлять его не нужно
                if not("Reject" in objRequestData) and not("Reopen" in objRequestData):
                    intChangesCount += 1
                    colAnswers = objIncident.Fields("Answers").TValue
                    colAnswers.Add(f"{objUser.Name} написал(-а): {str(objRequestData["Answer"])}")
                    objIncident.Fields("Answers").TValue = colAnswers
            #Подписка на объект
            if "Subscribe" in objRequestData:
                intChangesCount += 1
                colFollowers = objIncident.Fields("Followers").TValue
                if bool(objRequestData["Subscribe"]) == True:
                    if not(objUser.Fields("Email Address").Isnull) or not(objUser.Fields("TelegramLogin").Isnull):
                        colFollowers.AddExisting(objUser)
                    else:
                        strError += "Subscribtion failed: No email or Telegram"
                else:
                    colFollowers.RemoveExisting(objUser)
                objIncident.Fields("Followers").TValue = colFollowers
            #Сохраняем изменения
            try:
                objIncident.SaveEx(1 + 256) #Без проверки разрешений и привелегий
            except Exception as objException:
                strError += str(objException)
            #Разбираемся с кодом ответа, и ошибками, если они были
            if len(strError) > 0:
                objResponse["Error"] = strError
                if intChangesCount == 1:
                    intCode = 400
            #Если какие-то изменения прошли, формируем в ответ измененный объект обращения
            if intCode == 200:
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
    else:
        objResponse["Error"] = "Incorrect API method"
        intCode = 404

    return objResponse, intCode