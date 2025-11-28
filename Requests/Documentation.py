def run(objRequest, colConfig): 
    from pathlib import Path
    import os, markdown
    from datetime import datetime
    from gateway import WriteLog

    strAPIMethod = "GET" #Use the required type of request (GET, POST, PUT, PATCH, etc.)
    objResponse = {}
    intCode = 200 #HTTP response status code
    if objRequest.method == strAPIMethod:
        #This is request arguments. Keys and Values are case sensitive
        #Use strValue = objRequestData["key"] for acces to request arguments
        objRequestData = objRequest.args
        WriteLog("Documentation request recieved, start build documentation page", "DEBUG")
        strFolder = str(Path(__file__).parent.parent)
        strHTML = Path(strFolder + "/Templates/base.html").read_text()
        strContents = "<ul>"
        strHTMLBody = ""

        colPyList = []
        #Function to iterate python files in API folder and subfolders
        WriteLog("Searching for API methods", "DEBUG")
        def IteratePyFiles(strPath):
            from glob import iglob
            import os

            nonlocal colPyList

            colFiles = iglob("**/*", root_dir=strPath, recursive=True)
            for objFile in colFiles:
                if os.path.isdir(str(objFile)) == True:
                    IteratePyFiles(str(objFile))
                else:
                    strFileName, strExtension = os.path.splitext(str(objFile))
                    if strExtension == ".py":
                        colPyList.append(str(objFile))
        #Collect all python files in API folder and subfolders to colPyList
        IteratePyFiles(strFolder + "/API/")
        #Iterate collected python files and generate documentation page
        i = 1
        WriteLog("Build documentation HTML", "DEBUG")
        for strFile in colPyList:
            strFileName, strExtension = os.path.splitext(strFile)
            #Add link to table of contents
            strFileName = strFileName.replace("\\", "/")
            strContents += f"<li><a href=#block{i}>API/{strFileName}</a></li>"
            WriteLog(f" - {strFileName}", "DEBUG")
            #Add method documentation block
            strDocBlock = Path(strFolder + "/API/" + strFile).read_text(encoding="utf8")
            strDocBlock = strDocBlock.partition("#Documentation")[2]
            strDocBlock = strDocBlock.partition("#/Documentation")[0]
            if len(strDocBlock) == 0:
                strDocBlock = "Документация по данному модулю не предоставлена"
            #Add block basement
            strHTMLBody += f"<br><br><br><h3 id=block{i}>API/{strFileName}</h3>"
            strHTMLBody += markdown.markdown(strDocBlock, extensions=["extra", "sane_lists"])
            strHTMLBody += "<br><br><a href=#TOC>Назад к содержанию</a><br><br><hr>"
            #Next module
            i += 1
        strContents += "</ul>"
        strHTML = strHTML.replace("$Title$", "Документация по API шлюзу OMNITRACKER")
        strHTML = strHTML.replace("$Body$", """<h1>Документация по API OMNITRACKER</h1>
    <p>
        <b>Обновлена:</b> $Now$ <br><br>
        Данная документация автоматически формируется из документации отдельных API методов, реализованных на стороне OMNITRACKER API gateway. 
        Если документация по какому-либо из модулей недостаточна, либо не точна, необходимо сообщить об этом автору метода, по электронной почте, указанной в описании метода.
    </p>
    <h2 id="TOC">Содержание:</h2>
    $TableOfContents$
    <br><br>
    <h2>Описание методов:</h2>
    $DocumentationBody$""")
        strHTML = strHTML.replace("$TableOfContents$", f"{strContents}")
        strHTML = strHTML.replace("$DocumentationBody$", f"{strHTMLBody}")
        strHTML = strHTML.replace("$Now$", datetime.now().strftime('%d-%m-%Y %H:%M:%S'))
        WriteLog("Documentation complete send answer", "DEBUG")
        return strHTML, 200
    else:
        objResponse["Error"] = "Incorrect request"
        intCode = 404

    return objResponse, intCode