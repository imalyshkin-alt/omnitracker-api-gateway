#Gateway configuration parameters

#Path to the folder where log files will be stored
GWLOGPATH= "./Logs"
#Enable debug logs
GWDEBUG = False
#Contact email address for support requests
GWCONTACTEMAIL = "development@xnet.kz"
#Hostname or IP address of the OMNITRACKER server   
OTHOST = "omnidev.xnet.kz"
#Port of the OMNITRACKER server
OTPORT = 5085
#Username with sufficient privilegies to access OMNITRACKER data via automation interface
#Exacly privilegies depend on the API methods you are going to use
OTUSER = ""
#Password of the user
OTPASSWORD = ""
#DO NOT CHANGE ANY CODE BELOW THIS LINE
#--------------------------------------------------------------------------------------------




#--------------------------------------------------------------------------------------------
#Write logmessage to current logfile. Log files location defines if gateway.ini
#Logfile naming use YYYY-MM-DD scheme
#5 levels of messages available: 
#  - DEBUG (only if GWdebug in gateway.ini is true)
#  - INFO (default if type is empty or incorrect)
#  - WARNING
#  - ERROR
#  - CRITICAL
def WriteLog(strMessage, strType=""):
        from datetime import datetime, date
        from os import path, makedirs
        global strLogPath, colConfig
        strLogPath = GWLOGPATH
        if strLogPath[0] == '.':
            strLogPath = os.path.dirname(__file__) + strLogPath[1:]
        if strLogPath[-1] != '/':
            strLogPath += '/'
        os.makedirs(strLogPath, exist_ok=True)
        strLogFile = strLogPath + date.today().strftime("%Y-%m-%d") + ".log"
        match strType:
            case "DEBUG":
                if GWDEBUG:
                    strMessage = " - DEBUG: " + strMessage
                else:
                    strMessage = ""
            case "", "INFO":
                strMessage = " - INFO: " + strMessage
            case "WARNING":
                strMessage = " - WARNING: " + strMessage
            case "ERROR":
                strMessage = " - ERROR: " + strMessage
            case "CRITICAL":
                strMessage = " - CRITICAL: " + strMessage
            case "NONE":
                strMessage = " " + strMessage
            case _:
                strMessage = " - INFO: " + strMessage
        if len(strMessage) > 0:
            try:
                with open(strLogFile, 'a', encoding='utf-8') as flLog:
                    flLog.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{strMessage}\n")
                    flLog.close()
            except Exception as objExeption:
                pass

#--------------------------------------------------------------------------------------------
#Connection to OMNITRACKER server via COM interface
#Returns OMNITRACKER session object if connection is sucsessfull, otherwise - None, and write error to log
def ConnectToOMNITRACKER():
    try:
        import win32com.client, pythoncom
        objOTapp = win32com.client.Dispatch("OtAut.OtApplication", pythoncom.CoInitialize())
        objOtSession = objOTapp.MakeSession(OTHOST, OTPORT, OTUSER, OTPASSWORD)
        return objOtSession
    except Exception as objExeption:
        strExeption = str(objExeption)
        WriteLog(f"Failed to connect to OMNITRACKER server with error: {strExeption}", "CRITICAL")
        objOTapp = None
        objOtSession = None
        return None


#--------------------------------------------------------------------------------------------
#Main function starting web server and handling API requests
import os
from importlib import import_module
import flask #import Flask, request, abort, jsonify

objApp = flask.Flask(__name__)

#API method handler
#To add new API method, create new file in API folder with the name of the method
#For example, for method "GetUser", create file "API/GetUser.py"
#In the file, create function "run(request)" that will handle the request
#The function should return the response as a JSON object
#Example of API method files can be found in the MethodTemplates folder
@objApp.route('/API/<path:strAPIMethod>', methods=['GET', 'POST'])
def RunApiMethod(strAPIMethod):
    WriteLog(f"Incomming connection: {flask.request.method} {strAPIMethod}", "DEBUG")
    if GWDEBUG == False:
        #Checking that API method exitst
        try:
            strAPIModule = strAPIMethod.replace("/", ".")
            WriteLog(f"{flask.request.method} {strAPIMethod} recieved", "DEBUG")
            objAPIModule = import_module(f"API.{strAPIModule}", "gateway")
        except Exception as objException:
            objAPIModule = None
            strExeption = str(objException)
            WriteLog(f"{flask.request.method} {strAPIMethod} - Exception: {strExeption}", "WARNING")
            flask.abort(404, description="API Method not found")
            return flask.jsonify(objAPIModule)
        if not objAPIModule is None:
        #Creating OMNITRACKER session to execute request
            objOtSession = ConnectToOMNITRACKER()
            if not objOtSession is None:
                WriteLog(f"{flask.request.method} {strAPIMethod} OMNITRACKER session created", "DEBUG")
                #Execute request
                try:
                    strAnswer, intCode = objAPIModule.run(objOtSession, flask.request)
                    return flask.jsonify(strAnswer), int(intCode)
                except Exception as objException:
                    #Closing OMNITRACKER session
                    strExeption = str(objException)
                    WriteLog(f"Execution error: {flask.request.method} {strAPIMethod} - {strExeption} ", "ERROR")
                    
                    return flask.jsonify(f"Internal server error: {strExeption}"), 502
                finally:
                    if not objOtSession is None:
                        objOtSession.Logoff
                        WriteLog(f"{flask.request.method} {strAPIMethod} OMNITRACKER session closed", "DEBUG")
            else:
                #abort(503, description="Gateway error: Unable connect to OMNITRACKER server. Try later.")
                return flask.jsonify({"error": "Unable connect to OMNITRACKER server. Try later."}), 503
        else:
            #In debug mode, do not use error handling to simplify API method debugging
            strAPIModule = strAPIMethod.replace("/", ".")
            WriteLog(f"{flask.request.method} {strAPIMethod} recieved", "DEBUG")
            objAPIModule = import_module(f"API.{strAPIModule}", "gateway")
            objOtSession = ConnectToOMNITRACKER()
            WriteLog(f"{flask.request.method} {strAPIMethod} OMNITRACKER session created", "DEBUG")
            strAnswer, intCode = objAPIModule.run(objOtSession, flask.request)
            if not objOtSession is None:
                objOtSession.Logoff
                WriteLog(f"{flask.request.method} {strAPIMethod} OMNITRACKER session closed", "DEBUG")
            return flask.jsonify(strAnswer), int(intCode)
        
@objApp.route('/', methods=['GET'])
def TestConnection():
    from pathlib import Path

    strFolder = str(Path(__file__).parent)
    strHTML = Path(strFolder + "/Templates/base.html").read_text()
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
    strHTMLBody += f"<li><a href=mailto:{GWCONTACTEMAIL}>Написать в поддержку</a></li>"
    strHTMLBody += "</ul>"
    strHTML = strHTML.replace("$Body$", strHTMLBody)
    return strHTML, 200

@objApp.route('/IsAlive', methods=['GET'])
def IsAlive():
    strHTML = "Gateway is alive"
    return strHTML, 200

@objApp.route('/Documentation', methods=['GET'])
def GenerateDocumentation():
    from pathlib import Path
    import os, markdown
    from datetime import datetime

    WriteLog("Documentation request recieved, start build documentation page", "DEBUG")
    strFolder = str(Path(__file__).parent)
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
        WriteLog(f" - {strFileName}")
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

#Start local web server if we are in debug mode
if GWDEBUG == True:
    WriteLog("Starting gateway in debug mode. DONT USE IT ON YOUR PRODUCTION SITE", "DEBUG")
    objApp.run(host="0.0.0.0", use_reloader=False)