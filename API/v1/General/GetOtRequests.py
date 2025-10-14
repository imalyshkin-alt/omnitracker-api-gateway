"""
#Documentation
**Автор:** Малышкин Игорь(imalyshkin@xnet.kz)

**Тип запроса:** POST

**Назначение:** Метод получает номер или внутренний идентификатор любого объекта OMNITRACKER, и возвращает блок данных этого объекта в JSON формате.
Также поддерживается получение нескольких объектов за один запрос, либо передача блока текста, который предположительно содержит номера или внутренние идентификаторы объектов.

**Пример запроса:**
```
POST https://$gatewayURL$:$gatewayPort$/API/v1/General/GetOtRequests

JSON
    {
    '{"UniqueIDs":["", ""],
    "Numbers":["",""],
    "TextString":""}
    }
```

**Параметры запроса:**

- *UniqueIDs* - Не обязательно. Уникальные идентификаторы объектов ОТ
- *Numbers* - Не обязательно. Номера объектов в формате XXX-000000. Поиск в OMNITRACKER выполняется только по полю с названием Number
- *TextString* - Не обязательно. Строка текста, почищенная от любых управляющих символов JSON, в которой могут быть номера объектов OMNITRACKER в формате XXX-000000

**Пример ответа:**
```
JSON
    {
        "Requests" : 
            [
                {Объект ОТ},
                {Объект ОТ}
            ],
        "Errors" : 
            {
                "UniqueIDs":["",""], 
                "Numbers":["", ""],
                "TextString":["", ""]
            }
    }
```

**Поля ответа:**

- *Requests* - В блоке Requests будут возвращены все найденные объекты ОТ, по переданным в запросе идентификаторам и номерам.
- *Errors* - В блоке Errors будут возвращены те идентификаторы из запроса, по которым не удалось найти объектов в ОТ (если таковые будут).

В рамках блока Requests, каждый объект будет иметь следующий формат:
```
{
  "UniqueID" : "000000000",
  "Number" : "ХХХХ-00000000",
  "RequestType" : "Тип объекта(Задание, Возможная сделка, Контракт и т.п.)",
  "Name" : "Имя объекта, согласно правилам, заданным в его папке",
  "State" : "Статус объекта на русском, если применимо",
  "URLs" :  
        [
            {
                "Title" : "Описание ссылки",
                "Value" : "сама ссылка"
            },
            ..., 
            {
                "Title" : "Описание ссылки",
                "Value" : "сама ссылка"
            }
         ]
}
```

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
    strAPIMethod = "POST" #Use the required type of request (GET, POST, PUT, PATCH, etc.)
    objResponse = {}
    intCode = 200 #HTTP response status code

    #Функция возвращает объект на основании переданных в нее Префикса нумерации объектов ОТ и унимального номера
    #Вход: strFolder - префикс, используемый в номерации объектов какого-либо каталога (AT, INT, CON и т.п.) , intNumber - номер объекта, определяемый в поле Number
    #Выход: Найденный объект, либо Null, если объект не был найден
    def FindObject(strNumber):
        objReturn = None
        if strNumber.find("-") > -1:
            strFolder, intNumber = strNumber.split("-", 2)
            #Сначала выполняем поиск в справочнике каталогов ОТ по префиксу, чтобы понять к какой папке относится объект
            objFolder = objOtSession.RequestFolders("System:FolderDirectory")
            objFilter = objFolder.MakeFilter()
            objFilter1 = objFolder.MakeFilter()
            objFilter.SetUserField("Prefix", strFolder)
            objFilter1.SetUserField("AdditionalPrefixes", f"*{strFolder}*")
            objFilter1.SetAllowWildcards("AdditionalPrefixes", True)
            objFilter.Combine(objFilter1, 2) #otCombinationOr
            objSearch = objFolder.CreateSearchRequest()
            objSearch.UseDatabaseLocks = False
            objSearch.Filter = objFilter
            colRecords = objSearch.Execute()
            if colRecords.Count > 0:
                #Если в ОТ есть каталоги, в которых используются такие префиксы, ищем объект в каждом каталоге, пока не найдем
                try:
                    for objRecord in colRecords:
                        objOTFolder = objOtSession.RequestFolders(objRecord.Fields("Alias").TValue)
                        objFilter = objOTFolder.MakeFilter()
                        objFilter.SetUserField("Number", intNumber)
                        objSearch = objOTFolder.CreateSearchRequest()
                        objSearch.UseDatabaseLocks = False
                        objSearch.Filter = objFilter
                        objSearch.Recursive = True
                        colObjects = objSearch.Execute()
                        if colObjects.Count > 0:
                            objReturn = colObjects(0)
                            break
                except:
                    pass
        return objReturn

    def GenerateRichClientObjectLink(objRequest):
        strLink = f"/[{objRequest.Fields("Number").Value}]/{objRequest.UniqueId}"
        objFolder = objRequest.RequestFolder
        strLink = "/" + objFolder.Name + strLink
        while not objFolder.ParentFolder is None:
            strLink = "/" + objFolder.Name + strLink
            objFolder = objFolder.ParentFolder
        strLink = f"ot://{objOtSession.Hostname}:{objOtSession.Portnumber}{strLink}"
        return strLink

    #Функция преобразует переданный в нее объект в словарь, содержащий стандартный набор данных об объекте
    def ConvertRequestToDict(objRequest):
        objDict = {}
        #Уникальный идентификатор
        objDict["UniqueID"] = objRequest.UniqueId
        #Номер
        strNumber = ""
        try:
            strNumber = objRequest.Fields("Number").Value
        except:
            pass
        objDict["Number"] = strNumber
        #Тип объекта
        objFolder = objRequest.RequestFolder
        if objFolder.InheritsTerms == True:
            objFolder.LoadInheritedValues()
        objDict["RequestType"] = objFolder.TermSingular
        objDict["Name"] = objRequest.Name.replace('"', '').replace(':', '')
        #Текущий статус
        strState = ""
        try:
            strState = objRequest.Fields("State").Value
        except:
            pass
        objDict["State"] = strState
        #Список ссылок для объекта
        objDict["URLs"] = []
        objApplication = objRequest.Application
        #Ссылка на открытие объекта в клиенте ОТ
        objURL = {}
        objURL["Title"] = "Открыть этот объект в OMNITRACKER"
        objURL["Value"] = GenerateRichClientObjectLink(objRequest)
        objDict["URLs"].append(objURL)
        #Ссылка на открытие объекта в веб клиенте ОТ
        objURL = {}
        objURL["Title"] = "Открыть этот объект в веб клиенте OMNITRACKER"
        objURL["Value"] = objOtSession.GetSystemParameter("XNetSettings", "OmnitrackerObjectURL") + str(objRequest.UniqueId)
        objDict["URLs"].append(objURL)
        #Опционально - Ссылка на расчет сделки
        try:
            strURL = ""
            objTransactionSettlement = objRequest.Fields("TransactionSettlement").TValue
            strURL = objTransactionSettlement.Fields("FileURL").TValue
            if len(strURL) > 0:
                objURL = {}
                objURL["Title"] = "Открыть файл расчета"
                objURL["Value"] = strURL
                objDict["URLs"].append(objURL)
        except:
            pass
        #Опционально - Ссылка на связанный файл
        try:
            strURL = ""
            strURL = objRequest.Fields("FileURL").TValue
            if len(strURL) > 0:
                objURL = {}
                objURL["Title"] = "Открыть связанный документ"
                objURL["Value"] = strURL
                objDict["URLs"].append(objURL)
        except:
            pass
        #Опционально - Ссылка на папку документов по объекту
        try:
            strURL = ""
            strURL = objRequest.Fields("DocumentsURL").TValue
            if len(strURL) > 0:
                objURL = {}
                objURL["Title"] = "Открыть каталог документов"
                objURL["Value"] = strURL
                objDict["URLs"].append(objURL)
        except:
            pass
        #Опционально - Ссылка на папку рабочей документации по проекту из контракта
        try:
            strURL = ""
            strURL = objRequest.Fields("WorkingDocumentationURL").TValue
            if len(strURL) > 0:
                objURL = {}
                objURL["Title"] = "Открыть каталог рабочей документации по проекту"
                objURL["Value"] = strURL
                objDict["URLs"].append(objURL)
        except:
            pass
        return objDict

    if objRequest.method == strAPIMethod:
        #This is request JSON body. Keys and Values are case sensitive
        #Use strValue = objRequestData["key"] for simple values or strValue = objRequestData["parent_key"]["key"] for objects
        objRequestData = objRequest.get_json(silent=True)

        #Place here a code that will form a response to a request
        #Your code must return dictionary, named objResponse, and HTTP responce status code in intCode variable
        #Its already created, so fel free user objResponse["key"] = "Value" to add values
        #This dictionary automatically will convert to JSON response

        colErrUniqueIDs = []
        colErrNumbers = []
        colErrTextString = []
        colRequestsDic = [] #Пока в отдельную коллекцию соберем словари-объекты найденных объектов ОТ, и позже поместим ее в словарь ответа
        strReqNumbers = "" #Тут будем собирать список всех найденных объектов, чтобы не доабвлять их в ответ дважды

        #Сначала разбираем идентификаторы, полученные в параметре UniqueIDs
        try:
            colUniqueIDs = objRequestData["UniqueIDs"]
            for strUniqueId in colUniqueIDs:
                #Если оказалось, что GetRequestByUniqueId не нашла объекта с таким ID, записываем его в ошибки. В противном случае - собираем информацию по нему и добавляем в ответ
                objRequest = objOtSession.GetRequestByUniqueId(strUniqueId)
                try:
                    #Этой конструкцией мы проверям что GetRequestByUniqueId действиетльно вернула объект, и из него можно извлечь данные.
                    strUniqueId = 0
                    strUniqueId = objRequest.UniqueId
                    if int(strUniqueId) > 0:
                        if strReqNumbers.find(objRequest.Fields("Number").Value) == -1:
                            colRequestsDic.append(ConvertRequestToDict(objRequest))
                            strReqNumbers += objRequest.Fields("Number").Value + "; "
                except:
                    colErrUniqueIDs.append(strUniqueId)
        except:
            pass

        #Теперь разбираем идентификаторы, полученные в параметре Numbers
        try:
            colNumbers = objRequestData["Numbers"]
            for strNumber in colNumbers:
                #Если оказалось, что FindObject не нашла объекта с таким ID, записываем его в ошибки. В противном случае - собираем информацию по нему и добавляем в ответ
                objRequest = FindObject(strNumber)
                if not objRequest is None:
                    if strReqNumbers.find(objRequest.Fields("Number").Value) == -1:
                        colRequestsDic.append(ConvertRequestToDict(objRequest))
                        strReqNumbers += objRequest.Fields("Number").Value + "; "
                else:
                    colErrNumbers.append(strNumber)
        except:
            pass

        #И на последок разбираем идентификаторы, полученные в параметре TextString
        try:
            strTextString = objRequestData["TextString"]
            print(strTextString)
            #Проверяем наличие паттерна номера объекта в полученной строке
            from re import findall
            colNumbers = findall("[a-zA-Z]+-[0-9]+", strTextString)
            #Если паттерны найдены, перебираем их все в поисках значений
            for strNumber in colNumbers:
                objRequest = FindObject(strNumber)
                if not objRequest is None:
                    if strReqNumbers.find(objRequest.Fields("Number").Value) == -1:
                        colRequestsDic.append(ConvertRequestToDict(objRequest))
                        strReqNumbers += objRequest.Fields("Number").Value + "; "
                else:
                    colErrTextString.append(strNumber)
        except:
            pass

        #Формируем словарь ответа    
        objResponse["Requests"] = colRequestsDic
        colErrors = {}
        if len(colErrUniqueIDs) > 0:
            colErrors["UniqueIDs"] = colErrUniqueIDs
        if len(colErrNumbers) > 0:
            colErrors["Numbers"] = colErrNumbers
        if len(colErrTextString) > 0:
            colErrors["TextString"] = colErrTextString
        objResponse["Errors"] = colErrors
    else:
        objResponse["Error"] = "Incorrect API method"
        intCode = 404

    return objResponse, intCode