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