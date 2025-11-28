def run(objRequest, colConfig): 
    from pathlib import Path
    from gateway import ConnectToOMNITRACKER

    strAPIMethod = "GET" #Use the required type of request (GET, POST, PUT, PATCH, etc.)
    objResponse = {}
    intCode = 200 #HTTP response status code
    if objRequest.method == strAPIMethod:
        strFolder = str(Path(__file__).parent)
        strHTML = Path(strFolder + "/../Templates/base.html").read_text()
        strHTML = strHTML.replace("$Title$", "API шлюз OMNITRACKER")
        strHTMLBody = "<h2>Статус компонентов:</h2>"
        strHTMLBody += "<ul>"
        strHTMLBody += "<li>API gateway - <b class=OK>OK</b></li>"
        objOtSession = ConnectToOMNITRACKER()
        if not objOtSession is None:
            strHTMLBody += "<li>OMNITRACKER - <b class=OK>OK</b></li>"
            objOtSession.Logoff
        else:
            strHTMLBody += "<li>OMNITRACKER - <b class=ERROR>Connection failed</b></li>"
        strHTMLBody += "</ul>"
        strHTMLBody += "<h2>Ссылки:</h2>"
        strHTMLBody += "<ul>"
        strHTMLBody += "<li><a href=/Documentation>Документация по API методам</a></li>"
        strHTMLBody += f"<li><a href=mailto:{colConfig["Gateway"]["GWcontactemail"]}>Написать в поддержку</a></li>"
        strHTMLBody += "</ul>"
        strHTML = strHTML.replace("$Body$", strHTMLBody)
        return strHTML, 200
    else:
        objResponse["Error"] = "Incorrect request"
        intCode = 404

    return objResponse, intCode