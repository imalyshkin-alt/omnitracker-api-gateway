def LoadConfig():
    import json

    flConfig = open('config.json')
    return json.load(flConfig)
        
def WriteLog(strMessage):
    from datetime import datetime, date
    from gateway import strLogPath
    strLogFile = strLogPath + date.today().strftime("%Y-%m-%d") + ".log"
    with open(strLogFile, 'a', encoding='utf-8') as log:
        log.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - {strMessage}\n")
