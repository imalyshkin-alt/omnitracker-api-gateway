"""
#Documentation
**Автор:** Малышкин Игорь(imalyshkin@xnet.kz)

**Тип запроса:** GET

**Назначение:** Метод пытается найти контакт или пользователя по полученным контактным данным (телефону, почте, логину Telegram, номеру, ID).
При успехе, возвращает объект найденного пользователя или конатакта. Если какие-то из полей не заполнены в ОТ, то они будут возвращены пустыми.
Для поиска достаточно одного любого критерия, однако одновременно можно предать любое их количество, для более точного поиска.
В целях безопасности, в случае, если найдено более одного пользователя, их данные возвращены не будут. Вместо этого будет возвращено соответствующее сообщение.

**Пример запроса:**
```
GET https://$gatewayURL$:$gatewayPort$/API/v1/Users/GetUser?
Phone=<номер телефона>
&TelegramLogin=<логин telegram>
&Login=<логин OMNITRACKER>
&IIN=<ИИН>
&Email=<аорес электронной почты>
&Number=<номер объекта OMNITRACKER>
&UniqueId=<уникальный идентификатор объекта OMNITRACKER>
```

**Параметры запроса:**

- *Phone* - Не обязательно. Номер мобильного телефона в формате произвольном формате, но начиная с кода страны (цифры номера будут извлечены из него автоматически)
- *TelegramLogin* - Не обязательно. Логин пользователя в Telegram
- *Login* - Не обязательно. Логин пользователя в OMNITARCKER
- *IIN* - Не обязательно. ИИН или иной государственный идентификатор человека
- *Email* - Не обязательно. Электронная почта человека
- *Number* - Не обязательно. Уникальный номер пользователя в OMNITRACKER в формате PER-XXXX или USR-XXXXX
- *UniqueId* - Не обязательно. Уникальный идентификатор объекта OMNITRACKER. Число

**Пример ответа:**
```
JSON
    {
    "Error":"",
    "Type":"",
    "Number":"",
    "UniqueId":,
    "Title":"",
    "LastName":"",
    "FirstName":"",
    "Middlename":"",
    "IIN":"",
    "Company":"",
    "CompanyOfficial":"":
    "Address":"",
    "MobilePhone":"",
    "Email":"",
    "Login":"",
    "TelegramLogin":"",
    "Department":"",
    "JobTitle":"",
    "IsVIP":true,
    "IsAdministration":false,
    "IsDomain":false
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
    - More than one person found: Найдено более одного человека с такими данными. Задайте более точные критерии поиска
    - Person account disabled: Учетная запись найденного человека отключена
    - No persons found: Не найдено ни одного человека, данные которого соответствуют запросу
- *404* Incorrect API method: Запрос выполнен с типом, отличным от POST

#/Documentation
"""

def run(objOtSession, objRequest): 
#objOtSession - Already connected to server otSession object (see OMNITRACKERs admin guide). Dont need to close session - its controls outside of this module
#objRequest - Recieved by gateway HTTP request (see Flask documentation)
    strAPIMethod = "GET" #Use the required type of request (GET, POST, PUT, PATCH, etc.)
    objResponse = {}
    intCode = 200 #HTTP response status code
    strError = ""
    if objRequest.method == strAPIMethod:
        #This is request arguments. Keys and Values are case sensitive
        #Use strValue = objRequestData["key"] for acces to request arguments
        objRequestData = objRequest.args

        objUser = None
        #Если у нас есть UniqueId, то нафиг что-то еще, берем объект из него, и ничего не выдумываем
        if "UniqueId" in objRequestData:
            try:
                intUniqueId = int(objRequestData["UniqueId"])
                if intUniqueId > 0:
                    objUser = objOtSession.GetRequestByUniqueId(intUniqueId)
            except:
                pass
        #Если по UniqueId объект не нашелся, проверяем наличие номера и ищем по нему 
        if objUser == None:
            if "Number" in objRequestData:
                try:
                    strFolder = ""
                    strNumber = objRequestData["Number"]
                    if len(strNumber) > 0:
                        if strNumber.find("USR-") > -1:
                            strFolder = "Persons_OT"
                            strNumber = strNumber.replace("USR-", "")
                        elif strNumber.find("PER-") > -1:
                            strFolder = "Persons"
                            strNumber = strNumber.replace("PER-", "")
                    if len(strFolder) > 0:
                        objFolder = objOtSession.RequestFolders(strFolder)
                        objFilter = objFolder.MakeFilter()
                        objFilter.SetUserField("Number", int(strNumber))
                        objSearch = objFolder.CreateSearchRequest()
                        objSearch.UseDatabaseLocks = False
                        objSearch.Filter = objFilter
                        objSearch.Recursive = True
                        colRecords = objSearch.Execute()
                        if colRecords.Count > 0:
                            objUser = colRecords(0)
                except:
                    pass

        #Если и по номеру объекта не нашлось, то ищем по остальным параметрам
        if objUser == None:
            objFolder = objOtSession.RequestFolders("Persons")
            objFilter = objFolder.MakeFilter()
            #Добавляем номер телефона к поисковому запросу
            if "Phone" in objRequestData:
                strPhone = objRequestData["Phone"]
                if len(strPhone) > 0:
                    strSearchPhone = ""
                    for chrPhone in strPhone:
                        strDigits = "0123456789"
                        if strDigits.find(chrPhone) > -1:
                            strSearchPhone += chrPhone
                    if len(strSearchPhone) > 0:
                        objFilter.SetUserField("MobilePhoneSearch", strSearchPhone)
            #Добавляем логин Telegram к поисковому запросу
            if "TelegramLogin" in objRequestData:
                strTelegramLogin = objRequestData["TelegramLogin"]
                if len(strTelegramLogin) > 0:
                    objFilter.SetUserField("TelegramLogin", strTelegramLogin)
            #Добавляем логин OMNITRACKER к поисковому запросу
            if "Login" in objRequestData:
                strLogin = objRequestData["Login"]
                if len(strLogin) > 0:
                        objFilter.SetUserField("Login Name", strLogin)
            #Добавляем ИИН к поисковому запросу
            if "IIN" in objRequestData:
                strIIN = objRequestData["IIN"]
                if len(strIIN) > 0:
                        objFilter.SetUserField("IIN", strIIN)
            #Добавляем электронную почту к поисковому запросу
            if "Email" in objRequestData:
                strEmail = objRequestData["Email"]
                if len(strEmail) > 0:
                        objFilter.SetUserField("Email Address", strEmail)
            
            #Если в запросе был хоть один из параметров, выполняем поиск в базе OMNITRACKER
            if len(objFilter.GetSearchExpression()) > 0:
                #Попробуем найти только активных людей
                objSearchFilter = objFolder.MakeFilter()
                objSearchFilter.SetUserField("State", "Active")
                objSearchFilter.Combine(objFilter, 1) #otCombinationAnd

                objSearch = objFolder.CreateSearchRequest()
                objSearch.UseDatabaseLocks = False
                objSearch.Filter = objSearchFilter
                objSearch.Recursive = True
                colRecords = objSearch.Execute()
                if colRecords.Count == 1:
                    objUser = colRecords(0)
                elif colRecords.Count > 0:
                    strError = "More than one person found"
                else:
                    #Если не нашли активных людей, проверяем, возможно искомый контакт отключен
                    objSearch.Filter = objFilter
                    colRecords = objSearch.Execute()
                    if colRecords.Count > 0:
                        strError = "Person account disabled"

        #Если человек так и не был найден, возвращаем сообщение об ошибке   
        if objUser == None:
            if strError == "":
                strError = "No persons found"
            objResponse["Error"] = strError
            intCode = 400
        #Иначе, формируем ответ на основе данных найденного пользователя  
        else:
            #Проверяем сопособ аутентификации пользователя - для ActiveDirectory пользователей нельзя менять большинство полей
            #Через try, так как в каталоге Контакты нет поля Authentication в принципе
            bolDomain = False
            try:
                if objUser.Fields("Authentication").TValue.Alias == "Windows":
                    bolDomain = True
            except:
                pass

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
            
    else:
        objResponse["Error"] = "Incorrect API method"
        intCode = 404

    return objResponse, intCode