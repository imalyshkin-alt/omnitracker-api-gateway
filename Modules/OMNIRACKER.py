#Function checking availability and correctness of OMNITRACKER parameters in gateway config
colConfig = None

def InitializeConfig(colConf):
    global colConfig
    colConfig = colConf

def CheckOMNITRACKERParameters():
    import Modules.BaseFunctions as BaseFunctions
    #OMNITRACKER server hostname
    strOTHost = colConfig["OMNITRACKER"]["OThost"]
    if strOTHost == "":
        BaseFunctions.WriteLog("OMNITRACKER server is not specified in gateway.ini", "CRITICAL")
        return False
    elif strOTHost.lower() == "localhost":
        BaseFunctions.WriteLog("OMNITRACKER server set as localhost. It's unrecomended for production server", "WARNING")
    #OMNITRACKER connection port
    strOTPort = colConfig["OMNITRACKER"]["OTport"]
    if strOTPort == "":
        BaseFunctions.WriteLog("OMNITRACKER port is not specified in gateway.ini", "CRITICAL")
        return False
    try:
        int(strOTPort)
    except:
        BaseFunctions.WriteLog("OMNITRACKER port is not a number", "CRITICAL")
        return False
    #OMNITRACKER username
    strOTUser = colConfig["OMNITRACKER"]["OTuser"]
    if strOTUser == "":
        BaseFunctions.WriteLog("OMNITRACKER user is not specified in gateway.ini", "CRITICAL")
        return False
    #OMNITRACKER password
    strOTPassword = colConfig["OMNITRACKER"]["OTpassword"]
    if strOTPassword == "":
        BaseFunctions.WriteLog("OMNITRACKER password is not specified gateway.ini", "WARNING")
    return True


def ConnectToOMNITRACKER():
    import Modules.BaseFunctions as BaseFunctions
    try:
        import win32com.client, pythoncom
        objOTapp = win32com.client.Dispatch("OtAut.OtApplication", pythoncom.CoInitialize())
        objOtSession = objOTapp.MakeSession(colConfig["OMNITRACKER"]["OThost"], int(colConfig["OMNITRACKER"]["OTport"]), colConfig["OMNITRACKER"]["OTuser"], colConfig["OMNITRACKER"]["OTpassword"])
        return objOtSession
    except Exception as objExeption:
        strExeption = str(objExeption)
        BaseFunctions.WriteLog(f"Failed to connect to OMNITRACKER server with error: {strExeption}", "CRITICAL")
        objOTapp = None
        objOtSession = None
        return None