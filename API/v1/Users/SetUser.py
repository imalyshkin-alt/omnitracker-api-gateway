"""
#Documentation
**Автор:** ФИО(email@xnet.kz)

**Тип запроса:** POST

**Назначение:** Метод изменяет данные карточки контакта или пользователя.
Важно: В теле запроса необходимо передавать только те поля, значения которых необходимо изменить. Если поле передано с пустым занчением, то в карточке значение поял также затрется.
Важно: Часть полей для пользователей не может быть изменена, в случае, если данные пользователя импортируются в OMNITRACKER из внешнего источника.

**Пример запроса:**
```
PATCH https://$gatewayURL$:$gatewayPort$/API/v1/Users/SetUser

JSON
    {
    "UniqueId":,
    "Department": "",
    "Email": "",
    "FirstName": "",
    "IIN": "",
    "JobTitle": "",
    "LastName": "",
    "Middlename": "",
    "MobilePhone": "",
    "TelegramLogin": ""
    }
```

**Параметры запроса:**

- *UniqueId* - Обязательно. Число. Уникальный идентификатор контакта, для которого будут изменяться данные.
- *Department* - Не обязательно. Подразделение в котором работает человек
- *Email* - Не обязательно. Адрес электронной почты человека
- *FirstName* - Не обязательно. Имя
- *IIN* - Не обязательно. ИИН или иной государственный идентификатор человека
- *JobTitle* - Не обязательно. Должность
- *LastName* - Не обязательно. Фамилия
- *Middlename* - Не обязательно. Отчество
- *MobilePhone* - Не обязательно. Номер мобильного телефона в формате "+0 (000) 000 00 00" с соблюдением всех знаков и пробелов
- *TelegramLogin* - Не обязательно. Логин в Telegram

**Пример ответа:**
```
JSON
    {
    "Error": "",
    "Address": "",
    "Company": "",
    "CompanyOfficial": "",
    "Department": "",
    "Email": "",
    "FirstName": "",
    "IIN": "",
    "IsAdministration": false,
    "IsVIP": false,
    "IsDomain": false,
    "JobTitle": "",
    "LastName": "",
    "Login": "",
    "Middlename": "",
    "MobilePhone": "",
    "Number": "",
    "TelegramLogin": "",
    "Title": "",
    "Type": "",
    "UniqueId": 
    }
```

**Поля ответа:**

- *Error* - Сообщение о возникших ошибках (если таковые произошли).
- *Type* - Тип возвращаемого объекта: 
        - "*Контакт*" - Запись о человеке из каталога контакты. Не имеет возможности входа в ОТ. 
        - "*Пользователь*" - Запись о полноценном пользователе OMNITRACKER, который может выполнять вход в систему. 
- *Number* - Номер объекта в OMNITACKER
- *UniqueId* - Уникальный идентификатор объекта в OMNITRACKER. Число.
- *Title* - Полное ФИО человека
- *LastName* - Фамилия
- *FirstName* - Имя
- *Middlename* - Отчество
- *IIN* - ИИН или иной государственный идентификатор человека
- *Company* - Организация в которой работает человек
- *CompanyOfficial* - Официальное название организации, в которой работает человек
- *Address* - Основной адрес, указанный в карточке контакта или пользователя
- *MobilePhone* - Основной номер мобильного
- *Email* - Адрес электронной почты
- *Login* - Логин человека в OMNITRACKER
- *TelegramLogin* - Логин человека в Telegram
- *Department* - Одел в котором работает человек
- *JobTitle* - Должность
- *IsVIP* - Пометка о том, что человек является очень важным клиентом. Булева переменная.
- *IsAdministration* - Пометка о том, что человек является представителем администрации клиента. Булева переменная.
- *IsDomain* - Пометка о том, человек связан с учетной записью в Active Directory. Для таких записей нельзя редактировать большинство полей. Булева переменная.


**Возможные коды ответа:**

- *200* Запрос выполнен успешно
- *400* :
    - No person found with specified UniqueID: Человек с заданным UniqueID не найден, либо передан не корректный UniqueId
    - Person account disabled: Учетная запись найденного человека отключена 
- *404* Incorrect API method: Запрос выполнен с типом, отличным от POST
- *406* Ошибки обработки переданных в OMNITRACKER данных - несовпадение форматов ввода, невозможность изменить поле согласно правилам OMNITRACKER и т.п. Текст ошибки транслируется напрямую из OMNITRACKER.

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
        objUser = None
        #Получаем пользователя, в котором будем вносить изменения
        try:
            strUniqueId = objRequestData["UniqueId"]
            if strUniqueId > 0:
                    try:
                        objUser = objOtSession.GetRequestByUniqueId(strUniqueId)
                    except:
                        pass
        except:
            pass

        #Если пользователь не найден - возвращаем сообщение об ошибке
        if objUser == None:
            objResponse["Error"] = "No person found with specified UniqueID"
            intCode = 400
        #Если пользователь не активен - возвращаем сообщение об ошибке
        elif objUser.Fields("State") == "Inactive":
            objResponse["Error"] = "Person account disabled"
            intCode = 400
        #Если пользователь найден и он активен, пытаемся изменить значения его полей
        else:
            #Проверяем сопособ аутентификации пользователя - для ActiveDirectory пользователей нельзя менять большинство полей
            #Через try, так как в каталоге Контакты нет поля Authentication в принципе
            try:
                if objUser.Fields("Authentication").TValue.Alias == "Windows":
                    bolDomain = True
            except:
                bolDomain = False
            #Теперь перебираем все досутпные для изменения поля, и обновляем их в записи, если они переданы в запросе и доступны для записи
            strError = ""
            #Подразделение
            try:
                strDepartment = objRequestData["Department"]
                if bolDomain == False:
                    objUser.Fields("Department").Value = strDepartment
            except:
                pass
            #Адрес email
            try:
                strEmail = objRequestData["Email"]
                if bolDomain == False:
                    objUser.Fields("Email Address").Value = strEmail
            except:
                pass
            #Имя
            try:
                strFirstName = objRequestData["FirstName"]
                if bolDomain == False:
                    objUser.Fields("FirstName").Value = strFirstName
            except:
                pass
            #ИИН
            try:
                strIIN = objRequestData["IIN"]
                if bolDomain == False:
                    objUser.Fields("IIN").Value = strIIN
            except:
                pass
            #Должность
            try:
                strJobTitle = objRequestData["JobTitle"]
                if bolDomain == False:
                    objUser.Fields("JobTitle").Value = strJobTitle
            except:
                pass
            #Фамилия
            try:
                strLastName = objRequestData["LastName"]
                if bolDomain == False:
                    objUser.Fields("LastName").Value = strLastName
            except:
                pass
            #Отчество
            try:
                strMiddlename = objRequestData["Middlename"]
                if bolDomain == False:
                    objUser.Fields("Middlename").Value = strMiddlename
            except:
                pass
            #Номер мобильного
            try:
                strMobilePhone = objRequestData["MobilePhone"]
                if bolDomain == False:
                    objUser.Fields("MobilePhone").Value = strMobilePhone
            except:
                pass
            #Логин Telegram
            try:
                strTelegramLogin = objRequestData["TelegramLogin"]
                objUser.Fields("TelegramLogin").Value = strTelegramLogin
            except:
                pass
            #Пробуем сохранить изменения
            #Все провреки обязательных полей и форматов данных оставляем на стороне ОТ. 
            #Если что-то пойдет не так, он вернет сообщение об ошибке, которое мы транслируем в ответ
            try:
                objUser.Save()
                objResponse["Type"] = objUser.RequestFolder.TermSingular
                objResponse["Number"] = objUser.Fields("Number").Value
                objResponse["UniqueId"] = objUser.UniqueId
                objResponse["Title"] = objUser.Fields("Title").Value
                objResponse["LastName"] = objUser.Fields("LastName").Value
                objResponse["FirstName"] = objUser.Fields("FirstName").Value
                objResponse["Middlename"] = objUser.Fields("Middlename").Value
                objResponse["IIN"] = objUser.Fields("IIN").Value
                objResponse["Company"] = objUser.Fields("Company").Value
                objResponse["CompanyOfficial"] = objUser.Fields("Company").TValue.Fields("FullNameComp").Value
                objResponse["Address"] = objUser.Fields("Location").Value
                objResponse["MobilePhone"] = objUser.Fields("MobilePhone").Value
                objResponse["Email"] = objUser.Fields("Email Address").Value
                objResponse["Login"] = objUser.Fields("Login Name").Value
                objResponse["TelegramLogin"] = objUser.Fields("TelegramLogin").Value
                objResponse["Department"] = objUser.Fields("Department").Value
                objResponse["JobTitle"] = objUser.Fields("JobTitle").Value
                objResponse["IsVIP"] = objUser.Fields("IsVIP").TValue
                objResponse["IsAdministration"] = objUser.Fields("Administration").TValue
                objResponse["IsDomain"] = bolDomain
            except Exception as objExeption:
                objResponse["Error"] = str(objExeption)
                intCode = 406
                return objResponse, intCode

    else:
        objResponse["Error"] = "Incorrect API method"
        intCode = 404

    return objResponse, intCode