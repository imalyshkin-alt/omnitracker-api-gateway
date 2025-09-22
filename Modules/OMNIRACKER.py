#Function checking availability and correctness of OMNITRACKER parameters in gateway config
def CheckOMNITRACKERParameters():
    import Modules.BaseFunctions as BaseFunctions
    from gateway import colConfig
    #OMNITRACKER server hostname
    strOTHost = colConfig["OMNITRACKER"]["OThost"]
    if strOTHost == "":
        BaseFunctions.WriteLog("OMNITRACKER server is not specified in config.json.", "CRITICAL")
        return False
    elif strOTHost.lower() == "localhost":
        BaseFunctions.WriteLog("OMNITRACKER server set as localhost. It's unrecomended for production server", "WARNING")
    #OMNITRACKER connection port
    strOTPort = colConfig["OMNITRACKER"]["OTport"]
    if strOTPort == "":
        BaseFunctions.WriteLog("OMNITRACKER port is not specified in config.json.", "CRITICAL")
        return False
    try:
        int(strOTPort)
    except:
        BaseFunctions.WriteLog("OMNITRACKER port is not a number.", "CRITICAL")
        return False
    #OMNITRACKER username
    strOTUser = colConfig["OMNITRACKER"]["OTuser"]
    if strOTUser == "":
        BaseFunctions.WriteLog("OMNITRACKER user is not specified in config.json.", "CRITICAL")
        return False
    #OMNITRACKER password
    strOTPassword = colConfig["OMNITRACKER"]["OTpassword"]
    if strOTPassword == "":
        BaseFunctions.WriteLog("OMNITRACKER password is not specified in config.json.", "WARNING")
    return True


def ConnectToOMNITRACKER():
    import Modules.BaseFunctions as BaseFunctions
    from gateway import colConfig
    try:
        objOTapp = win32com.client.Dispatch("OtAut.OtApplication")
        objOtSession = objOTapp.MakeSession(colConfig["OMNITRACKER"]["OThost"], int(colConfig["OMNITRACKER"]["OTport"]), colConfig["OMNITRACKER"]["OTlogin"], colConfig["OMNITRACKER"]["OTpassword"])
        return objOtSession
    except Exception as objExeption:
        strExeption = str(objExeption)
        BaseFunctions.WriteLog(f"Failed to connect to OMNITRACKER server with error: {strExeption}", "CRITICAL")
        objOTapp = None
        objOtSession = None
        return None