"""
#Documentation
**Автор:** Малышкин Игорь (imalyshkin@xnet.kz)

**Тип запроса:** POST

**Назначение:** Позволяет запросить разрешение на запуск машины, госномер которой передан в JSON теле запроса. 

**Пример запроса:**
```
POST https://$gatewayURL$:$gatewayPort$/API/Assets/GetCarState

JSON
    {
    "CarID":"999AAA09",
    "Mileage":000000, 
    "OdometerType":"Kilometers",
    "Fuel":100
    }
```

```
POST https://$gatewayURL$:$gatewayPort$/API/Assets/GetCarState

JSON
    {
    "CarID":"000AAA09"
    }
```

**Параметры запроса:**

- *CarID* - Обязательно. Идентификатор транспорта, в виде его госномера. Соответствующий госномер должен храниться в поле серийного номера соответствующего актива
- *Mileage* - Не обязательно. Текущий пробег автомобиля в виде числа с точностью до двух знаков после запятой
- *OdometerType* - Не обязательно. Единицы измерения одометра. Допускаются значения "Kilometers"/"Miles"/"Hours"
- *Fuel* - Не обязательно. Текущий процент объема топлива в бензобаке в процентах от 0 до 100 с точностью до 2-х знаков после запятой

**Пример ответа:**
```
JSON
    {
    "CarID":"999AAA09",
    "Time":"2025-01-01 23:59:59.00000", 
    "State":True, 
    "TripID":"TRIP-000000000"
    }
```

```
JSON
    {
    "Error":"Не найден транспорт с номером 000AAA09"
    }
```

**Поля ответа:**

- *CarID* - Найденный идентификатор транспорта
- *Time* - Временная метка для которой возвращается статус в формате DD.MM.YYYY HH:MM:SS
- *State* - Текущий статус разрешения поездки (true - поездка разрешена/false - поездка запрещена)
- *TripID* - Номер найденной открытой поездки в системе в формате TRIP-000000000 (если таковая найдена)
- *Error* - Текст ошибки вызванной запросом (если таковая возникла)

**Возможные коды ответа:**

- *200* Запрос выполнен успешно
- *400* :
    - Не найден транспорт с номером: Транспорт с переданным в запросе номером отсутсвует в базе данных OMNITRACKER
    - В запросе отсутствует атрибут CarID или атрибут пуст: В запросе не передан номер транспортного средства для поиска, либо отстутсвует обязательный атрибут CarID
- *404* Incorrect API method: Запрос выполнен с типом, отличным от POST

#/Documentation
"""


def run(objOtSession, objRequest):
    from Modules.BaseFunctions import WriteLog
    from datetime import datetime
    WriteLog(f"Executing request ({objRequest.method}) /Assets/GetCarState", "DEBUG")
    strAPIMethod = "POST" #Use the required type of request (GET, POST, PUT, PATCH, etc.)
    objResponse = {}
    intCode = 200

    strError = ""
    strTripID = ""
    strID = ""
    bolState = False
    if objRequest.method == strAPIMethod:
        objRequestData = objRequest.get_json(silent=True)
        strID = objRequestData["CarID"]
        if len(strID) > 0:
            #Ищем транспорт с переданным госномером
            objFolder = objOtSession.RequestFolders("FLD_ConfigItems")
            objFilter = objFolder.MakeFilter()
            objFilter.SetSearchExpression(f"""SerialNumber:{strID} 
                                          AND RefCIType.LansweeperID:908 
                                          AND State:Active""")
            objSearch = objFolder.CreateSearchRequest()
            objSearch.UseDatabaseLocks = False
            objSearch.Filter = objFilter
            objSearch.Recursive = True
            colObjects = objSearch.Execute()
            #Если транспорт найден - проверяем наличие открытой поездки на нем
            if colObjects.Count > 0:
                objCar = colObjects[0]
                objFolder = objOtSession.RequestFolders("Trips")
                objFilter = objFolder.MakeFilter()
                objFilter1 = objFolder.MakeFilter()
                objFilter.set_UserField("Car", objCar)
                objFilter.SetSearchExpression(f"""Car:{objCar} 
                                          AND (EndReadings:Nothing 
                                          AND End:Nothing)""")
                #objFilter.UserField("Car") == objCar
                #objFilter.UserField("EndReadings") == None
                #objFilter1.UserField("Car") == objCar
                #objFilter1.UserField("End") == None
                objFilter.Combine(objFilter1, 2) #otCombinationOr
                objSearch = objFolder.CreateSearchRequest()
                objSearch.UseDatabaseLocks = False
                objSearch.Filter = objFilter
                objSearch.Recursive = True
                colObjects = objSearch.Execute()
                if colObjects.Count > 0:
                    bolState = True
                    objTrip = colObjects[0]
                    strTripID = objTrip.Fields("Number").Value
            else:
                strError = f"Не найден транспорт с номером {strID}"
                intCode = 400
        else:
            strError = "В запросе отсутствует атрибут CarID или атрибут пуст"
            intCode = 400
    else:
        strError = "Incorrect API method"
        intCode = 404
    #Собираем текст ответа
    objResponse["CarID"] = strID
    objResponse["Time"] = datetime.now()
    objResponse["State"] = bolState
    if len(strTripID) > 0:
        objResponse["TripID"] = strTripID
    if len(strError) > 0:
        objResponse["Error"] = strError
    WriteLog(f"Request ({objRequest.method}) /Assets/GetCarState executed sucsessfull", "DEBUG")
    return objResponse, intCode