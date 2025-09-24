strLogPath = None
colConfig = None

#Open config file and store it to colConfig gictionary in gateway.py to make it
#programwide acesseble 
def LoadConfig(strCurrentDir):
    import configparser, os
    global colConfig, strLogPath
    colConfig = configparser.ConfigParser()
    colConfig.sections()
    colConfig.read('gateway.ini', encoding='utf-8')
    #Get log path from config
    strLogPath = colConfig["Gateway"]["GWlogpath"]
    if strLogPath[0] == '.':
        strLogPath = strCurrentDir + strLogPath[1:]
    if strLogPath[-1] != '/':
        strLogPath += '/'
    os.makedirs(strLogPath, exist_ok=True)
    WriteLog(" ___________________________________________________________", "NONE")
    WriteLog(f"Log path set to {strLogPath}", "DEBUG")
    return colConfig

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
        global strLogPath, colConfig
        strLogFile = strLogPath + date.today().strftime("%Y-%m-%d") + ".log"
        match strType:
            case "DEBUG":
                if bool(colConfig["Gateway"]["GWdebug"]):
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

#Delete old logfiles and check for logs obsolescence each day
def LogDeletionSchedule():
    import time, os
    global strLogPath, colConfig
    intLogLifetime = int(colConfig["Gateway"]["GWloglifetime"])
    while True:
        WriteLog("Old log deletion is started", "DEBUG")
        os.chdir(os.path.join(os.getcwd(), strLogPath))
        colFiles = os.listdir()
        current_time = time.time()

        for i in colFiles:
            # get the location of the file
            strLogFilePath = os.path.join(os.getcwd(), i)
            # file_time is the time when the file is modified
            file_time = os.stat(strLogFilePath).st_mtime

            # if a file is modified before GWloglifetime (in gateway.ini) days then delete it
            if(file_time < current_time - 86400 * intLogLifetime):
                WriteLog(f"Deleting logfile {strLogFilePath} due logs lifetime policy", "INFO")
                try:
                    os.remove(strLogFilePath)
                except Exception as objExeption:
                    strExeption = str(objExeption)
                    WriteLog(f"Deleting logfile unsucsessfull: {strLogFilePath} with error: {strExeption}", "ERROR")
        WriteLog("Old log deletion is finished. Next log check after 24 hours.")
        time.sleep(86400) #60 sec * 60 min * 24 hr = 86400 sec = 1 day

def StartWebServer():
    import importlib
    import Modules.OMNIRACKER as OMNIRACKER
    from flask import Flask, request, abort, jsonify
    #Checking correction of OMNITRACKER connection parameters
    WriteLog("Checking OMNITRACKER config...")
    if OMNIRACKER.CheckOMNITRACKERParameters():

        #Trying to check OMNITRACKER connections
        WriteLog("Checking connection to OMNITRACKER server...")
        objOtSession = OMNIRACKER.ConnectToOMNITRACKER()
        if objOtSession is None:
            WriteLog("Unable to start OMNITRACKER API gateway.", "CRITICAL")
            exit(0)
        WriteLog("OMNITRACKER connection sucsessfull")
        #Create web server
        objOtSession.Logoff
        WriteLog("Starting gateway server...")
        objApp = Flask(__name__)
        
        @objApp.errorhandler(404)
        def Error404(strError):
            return jsonify(error=str(strError)), 404
        
        @objApp.errorhandler(503)
        def Error503(strError):
            return jsonify(error=str(strError)), 503
        
        @objApp.errorhandler(502)
        def Error502(strError):
            return jsonify(error=str(strError)), 502
        
        #API method handler
        #To add new API method, create new file in API folder with the name of the method
        #For example, for method "GetUser", create file "API/GetUser.py"
        #In the file, create function "run(request)" that will handle the request
        #The function should return the response as a JSON object
        #Example of API method files can be found in the MethodTemplates folder
        @objApp.route('/API/<path:strAPIMethod>', methods=['GET', 'POST'])
        def RunApiMethod(strAPIMethod):
            WriteLog(f"Incomming connection: {request.method} {strAPIMethod}", "DEBUG")
            #Checking that API method exitst
            try:
                strAPIModule = strAPIMethod.replace("/", ".")
                WriteLog(f"{request.method} {strAPIMethod} recieved", "DEBUG")
                objAPIModule = importlib.import_module(f"API.{strAPIModule}", "gateway")
            except Exception as objException:
                objAPIModule = None
                WriteLog(f"{request.method} {strAPIMethod} not found", "WARNING")
                abort(404, description="API Method not found")
                return jsonify(objAPIModule)
            if not objAPIModule is None:
            #Creating OMNITRACKER session to execute request
                objOtSession = OMNIRACKER.ConnectToOMNITRACKER()
                if not objOtSession is None:
                    WriteLog(f"{request.method} {strAPIMethod} OMNITRACKER session created", "DEBUG")
                    #Execute request
                    #try:
                    strAnswer, intCode = objAPIModule.run(objOtSession, request)
                    return jsonify(strAnswer), int(intCode)
                    '''except Exception as objException:
                        strExeption = str(objException)
                        WriteLog(f"Execution error: {request.method} {strAPIMethod} - {strExeption} ", "ERROR")
                        abort(502, description=f"Internal server error: {strExeption}")
                        return jsonify(objAPIModule)
                    #Closing OMNITRACKER session'''
                    objOtSession.Logoff
                    WriteLog(f"{request.method} {strAPIMethod} OMNITRACKER session closed", "DEBUG")
                    
                else:
                    abort(503, description="Gateway error: Unable connect to OMNITRACKER server. Try later.")
                    return jsonify(objAPIModule)
        #Start web server
        WriteLog("Gateway server started")
        objApp.run(host='0.0.0.0', port=int(colConfig["Gateway"]["GWport"]), use_reloader=False)
        WriteLog("Gateway server stopped")
    else:
        WriteLog("Unable to start OMNITRACKER API gateway.", "CRITICAL")
        exit(0)









    