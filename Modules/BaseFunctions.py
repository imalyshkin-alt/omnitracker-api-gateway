def LoadConfig():
    import configparser
    objConfig = configparser.ConfigParser()
    objConfig.sections()
    objConfig.read('gateway.ini', encoding='utf-8')
    return objConfig
        
        
def WriteLog(strMessage, strType=""):
    from datetime import datetime, date
    from gateway import strLogPath
    strLogFile = strLogPath + date.today().strftime("%Y-%m-%d") + ".log"
    match strType:
        case "DEBUG":
            strMessage = "DEBUG: " + strMessage
        case "", "INFO":
            strMessage = "INFO: " + strMessage
        case "WARNING":
            strMessage = "WARNING: " + strMessage
        case "ERROR":
            strMessage = "ERROR: " + strMessage
        case "CRITICAL":
            strMessage = "CRITICAL: " + strMessage
        case _:
            pass
    with open(strLogFile, 'a', encoding='utf-8') as flLog:
        flLog.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - {strMessage}\n")
        flLog.close()
