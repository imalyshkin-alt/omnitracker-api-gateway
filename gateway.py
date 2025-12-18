#--------------------------------------------------------------------------------------------
#Write logmessage to current logfile. Log files location defines if gateway.ini
#Logfile naming use YYYY-MM-DD scheme
#5 levels of messages available: 
#  - DEBUG (only if GWdebug in gateway.conf is true)
#  - INFO (default if type is empty or incorrect)
#  - WARNING
#  - ERROR
#  - CRITICAL
def WriteLog(strMessage, strType=""):
        from datetime import datetime, date
        global strLogPath, colConfig
        strLogFile = strLogPath + date.today().strftime("%Y-%m-%d") + ".log"
        match strType:
            case "DEBUG":
                if colConfig["Debug"]["GWdebug"]=="True":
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
        objOtSession = objOTapp.MakeSession(colConfig["OMNITRACKER"]["OThost"], colConfig["OMNITRACKER"]["OTport"], colConfig["OMNITRACKER"]["OTuser"], colConfig["OMNITRACKER"]["OTpassword"])
        return objOtSession
    except Exception as objExeption:
        strExeption = str(objExeption)
        WriteLog(f"Failed to connect to OMNITRACKER server with error: {strExeption}", "CRITICAL")
        objOTapp = None
        objOtSession = None
        return None

#--------------------------------------------------------------------------------------------
#Check if API method can be executed without authentication
#Returns True if method is allowed for anonymous users, otherwise - False
def CheckAlternativeAuthentification(objRequest, strMethod):
    import requests
    #Get authorization header
    strAuth = str(objRequest.authorization)
    bolAllowed = False
    #Check if method is in allowed anonymous methods
    if strAuth == "None":
        colMethods = colConfig["Gateway"]["GWAllowedAnonymousMethods"]
        if len(colMethods) > 0:
            if strMethod in colMethods:
                bolAllowed = True
    #If authorization type is bearer, validate token if needed
    elif "Bearer" in strAuth:
        #Now only MS Graph token validation is supported, so check if AuthType header is set to MSGraph
        if objRequest.headers.get("AuthType", "") == "MSGraph":
            #Validating MS Graph token
            WriteLog(f"Validating MS Graph token {strAuth}")
            objURLResponse = requests.get("https://graph.microsoft.com/v1.0/me", {"Authorization": strAuth})
            WriteLog(f"Response: {objURLResponse.status_code} - {objURLResponse.text}")
            try:
                if "id" in objURLResponse.json():
                    objOtSession = ConnectToOMNITRACKER()
                    if not objOtSession is None:
                        objFolder = objOtSession.RequestFolders("Persons")
                        objFilter = objFolder.MakeFilter()
                        objFilter.SetUserField("State", "Active")
                        objFilter.SetUserField("MSID", objURLResponse.json()["id"])
                        objSearch = objFolder.CreateSearchRequest()
                        objSearch.UseDatabaseLocks = False
                        objSearch.Filter = objFilter
                        objSearch.Recursive = True
                        objSearch.ReturnTotalNumberOfObjects = True
                        objSearch.Execute()
                        if objSearch.ReturnedTotalNumberOfObjects > 0:
                            bolAllowed = True
            except:
                pass
    #If Basic authentication is used, then web server already validated user credentials
    elif "Basic" in strAuth:
        bolAllowed = True
    else:
        bolAllowed = False
    return bolAllowed


#--------------------------------------------------------------------------------------------
#Main function starting web server and handling API requests


#--------------------------------------------------------------------------------------------
#Open config file and store it to colConfig dictionary to make it programwide acesseble 
colConfig = None
strLogPath = None
import configparser, os
from importlib import import_module
import flask
colConfig = configparser.ConfigParser()
colConfig.sections()
colConfig.read('gateway.conf', encoding='utf-8')
#Get log path from config
strLogPath = colConfig["Gateway"]["GWlogpath"]
if strLogPath[0] == '.':
    strLogPath = os.path.dirname(__file__) + strLogPath[1:]
if strLogPath[-1] != '/':
    strLogPath += '/'
os.makedirs(strLogPath, exist_ok=True)
WriteLog(f"Log path set to {strLogPath}", "DEBUG")

objApp = flask.Flask(__name__)

#Redirections for main paths
@objApp.before_request
def Redirections():
    strInPath = flask.request.path
    strOutPath = strInPath
    match strInPath:
        case "/":
            strOutPath = "Requests/Home"
        case "/IsAlive":
            strOutPath = "Requests/IsAlive"
        case "/Documentation":
            strOutPath = "Requests/Documentation"
    if strOutPath != strInPath:
        return flask.redirect(strOutPath, code=302)

#API method handler
#To add new API method, create new file in API folder with the name of the method
#For example, for method "GetUser", create file "API/GetUser.py"
#In the file, create function "run(request)" that will handle the request
#The function should return the response as a JSON object
#Example of API method files can be found in the MethodTemplates folder
@objApp.route('/API/<path:strAPIMethod>', methods=['GET', 'POST', 'PATCH', 'PUT'])
def RunApiMethod(strAPIMethod):
    WriteLog(f"Incomming request: {flask.request.remote_addr} {flask.request.method} {strAPIMethod}")
    if colConfig["Debug"]["GWdebug"]=="False":
        if CheckAlternativeAuthentification(flask.request, str(strAPIMethod)) == True:
            #Checking that API method exitst
            try:
                strAPIModule = strAPIMethod.replace("/", ".")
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
                        if type(strAnswer) == dict:
                            return flask.jsonify(strAnswer), int(intCode)
                        elif type(strAnswer) == str:
                            return strAnswer, int(intCode)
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
                    return flask.jsonify({"error": "Unable connect to OMNITRACKER server. Try later."}), 503
        else:
            WriteLog(f"Unauthorized access attempt to {strAPIMethod}", "WARNING")
            return flask.jsonify({"Error": "Unauthorized access. This method requires authentication."}), 401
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
        if type(strAnswer) == dict:
            return flask.jsonify(strAnswer), int(intCode)
        elif type(strAnswer) == str:
            return strAnswer, int(intCode)

#Generic request handler for requests that do not require OMNITRACKER session
#To add new request, create new file in Requests folder with the name of the request
#For example, for request "IsAlive", create file "Requests/IsAlive.py"
#In the file, create function "run(request, config)" that will handle the request
#The function should return the response as a JSON object or string
@objApp.route('/Requests/<path:strRequest>', methods=['GET', 'POST'])
def RunRequest(strRequest):
    WriteLog(f"Incomming request: {flask.request.remote_addr} {flask.request.method} {strRequest}") 
    if colConfig["Debug"]["GWdebug"]=="False":
        if CheckAlternativeAuthentification(flask.request, str(strRequest)) == True:
            #Checking that API method exitst
            try:
                strAPIModule = strRequest.replace("/", ".")
                objAPIModule = import_module(f"Requests.{strRequest}", "gateway")
            except Exception as objException:
                objAPIModule = None
                strExeption = str(objException)
                WriteLog(f"{flask.request.method} {strRequest} - Exception: {strExeption}", "WARNING")
                flask.abort(404, description="Request not found")
                return flask.jsonify(objAPIModule)
            if not objAPIModule is None:
                #Execute request
                try:
                    strAnswer, intCode = objAPIModule.run(flask.request, colConfig)
                    if type(strAnswer) == dict:
                        return flask.jsonify(strAnswer), int(intCode)
                    elif type(strAnswer) == str:
                        return strAnswer, int(intCode)
                except Exception as objException:
                    #Closing OMNITRACKER session
                    strExeption = str(objException)
                    WriteLog(f"Execution error: {flask.request.method} {strRequest} - {strExeption} ", "ERROR")
                    
                    return flask.jsonify(f"Internal server error: {strExeption}"), 502
        else:
            WriteLog(f"Unauthorized access attempt to {strRequest}", "WARNING")
            return flask.jsonify({"Error": "Unauthorized access. This request requires authentication."}), 401
    else:
        #In debug mode, do not use error handling to simplify API method debugging
        strAPIModule = strRequest.replace("/", ".")
        WriteLog(f"{flask.request.method} {strRequest} recieved", "DEBUG")
        objAPIModule = import_module(f"Requests.{strAPIModule}", "gateway")
        strAnswer, intCode = objAPIModule.run(flask.request, colConfig)
        if type(strAnswer) == dict:
            return flask.jsonify(strAnswer), int(intCode)
        elif type(strAnswer) == str:
            return strAnswer, int(intCode)

#Start local web server if we are in debug mode
if colConfig["Debug"]["GWdebug"]=="True" and __name__ == '__main__':
    WriteLog("Starting gateway in debug mode. DONT USE IT ON YOUR PRODUCTION SITE", "DEBUG")
    objApp.run(host="0.0.0.0", port=colConfig["Debug"]["GWport"], use_reloader=False)