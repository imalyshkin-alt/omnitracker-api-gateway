"""
#Documentation
**Автор:** Малышкин Игорь(imalyshkin@xnet.kz)

**Тип запроса:** POST

**Назначение:** Служебный метод для обработки уведомлений об изменениях в подписках Microsoft 365.
Используется как часть внутренней интеграции OMNITRACKER с Microsoft 365 для синхронизации событий календаря.
Использование метода регулируется документацией Microsfot Graph API по подпискам и вебхукам:
https://learn.microsoft.com/ru-ru/graph/api/overview?view=graph-rest-1.0&preserve-view=true

#/Documentation
"""


def run(objOtSession, objRequest): 
#objOtSession - Already connected to server otSession object (see OMNITRACKERs admin guide). Dont need to close session - its controls outside of this module
#objRequest - Recieved by gateway HTTP request (see Flask documentation)
    strAPIMethod = "POST" #Use the required type of request (GET, POST, PUT, PATCH, etc.)
    objResponse = {}
    intCode = 200 #HTTP response status code
    if objRequest.method == strAPIMethod:
        #This is request JSON body. Keys and Values are case sensitive
        #Use strValue = objRequestData["key"] for simple values or strValue = objRequestData["parent_key"]["key"] for objects
        objRequestData = objRequest.get_json(silent=True) 
        objRequestArgs = objRequest.args
        #Если в теле запроса есть validationToken - это запрос на проверку вебхука от Microsoft
        if "validationToken" in objRequestArgs:
            return objRequestArgs["validationToken"], 200
        #Если это уведомление об изменениях в подписках Microsoft 365, обрабатываем его установив отметку о необходимости обновления в соответствующих объектах OMNITRACKER
        elif "value" in objRequestData:
            for objObject in objRequestData["value"]:
                strFolder = ""
                strType = objObject["resourceData"]["@odata.type"]
                strID = objObject["resourceData"]["id"]
                if len(strID) > 0 and len(strType) > 0:
                    match strType:
                        case "#microsoft.graph.event":
                            strFolder = "Microsoft365Calendars"
                    if strFolder != "":
                        objFolder = objOtSession.RequestFolders(strFolder)
                        objFilter = objFolder.MakeFilter()
                        objFilter.SetUserField("MS365ID", strID)
                        objSearch = objFolder.CreateSearchRequest()
                        objSearch.Filter = objFilter
                        objSearch.Recursive = True
                        objSearch.UseDatabaseLocks = False
                        colResult = objSearch.Execute()
                        if colResult.Count > 0:
                            objRequest = colResult(0)
                            objRequest.Fields("UpdatedInMS365").TValue = False
                            objRequest.SaveEx(1 + 256) # otSaveDoNotCheckPermissions + otSaveDoNotCheckPrivileges
        else:
            objResponse["Error"] = "Invalid request format"
            intCode = 400
    else:
        objResponse["Error"] = "Incorrect API method"
        intCode = 404

    return objResponse, intCode