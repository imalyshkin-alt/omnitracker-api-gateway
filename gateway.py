import Modules.BaseFunctions as BaseFunctions
import Modules.OMNIRACKER as OMNIRACKER

#Read configuration file
colConfig = dict(BaseFunctions.LoadConfig())

#Get log path from config
#Use BaseFunctions.WriteLog("message", "type") to write log messages
#Log types: DEBUG (apeears only if GWdebug = true in gateway.ini), INFO, WARNING, ERROR, CRITICAL
import os
strCurrentDir = os.path.dirname(__file__)
strLogPath = colConfig["Gateway"]["GWlogpath"]
if strLogPath[0] == '.':
    strLogPath = strCurrentDir + strLogPath[1:]
if strLogPath[-1] != '/':
    strLogPath += '/'
os.makedirs(strLogPath, exist_ok=True)

#Try to connect to OMNITRACKER to check if configuration is correct
if OMNIRACKER.CheckOMNITRACKERParameters():
    objOtSession = OMNIRACKER.ConnectToOMNITRACKER()
    if objOtSession is None:
        BaseFunctions.WriteLog("Unable to start OMNITRACKER API gateway.", "CRITICAL")
        exit(0)
    #Create web server
    from flask import Flask, request
    objApp = Flask(__name__)

    #API method handler
    #To add new API method, create new file in API folder with the name of the method
    #For example, for method "GetUser", create file "API/GetUser.py"
    #In the file, create function "run(request)" that will handle the request
    #The function should return the response as a JSON object
    #Example of API method files can be found in the MethodTemplates folder
    @objApp.route('/API/<path:APIMethod>', methods=['GET', 'POST'])
    def RunApiMethod(strAPIMethod):
        import importlib
        objAPIModule = importlib.import_module(f"API.{strAPIMethod}")
        return objAPIModule.run(request)

    #Start web server
    if __name__ == '__main__':
        BaseFunctions.WriteLog("Gateway server started")
        objApp.run(host='0.0.0.0', port=int(colConfig["Gateway"]["GWport"]))
        BaseFunctions.WriteLog("Gateway server stopped")
else:
    BaseFunctions.WriteLog("Unable to start OMNITRACKER API gateway.", "CRITICAL")