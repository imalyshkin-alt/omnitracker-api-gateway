import Modules.BaseFunctions as BaseFunctions
import Modules.OMNIRACKER as OMNIRACKER
import os, threading, importlib

if __name__ == '__main__':
    #Read configuration file
    colConfig = BaseFunctions.LoadConfig(os.path.dirname(__file__))
    OMNIRACKER.InitializeConfig(colConfig)
    BaseFunctions.WriteLog(" Running OMNITRACKER API gateway")

    #Plan old logs deletion via schedulled task in separate thread
    BaseFunctions.WriteLog("Planing log deletion job...")
    objJobThread = threading.Thread(target=BaseFunctions.LogDeletionSchedule, args=())
    objJobThread.daemon = True
    objJobThread.start()

    #Checking correction of OMNITRACKER connection parameters
    BaseFunctions.WriteLog("Checking OMNITRACKER config...")
    if OMNIRACKER.CheckOMNITRACKERParameters(colConfig):

        #Trying to check OMNITRACKER connections
        BaseFunctions.WriteLog("Checking connection to OMNITRACKER server...")
        objOtSession = OMNIRACKER.ConnectToOMNITRACKER(colConfig)
        if objOtSession is None:
            BaseFunctions.WriteLog("Unable to start OMNITRACKER API gateway.", "CRITICAL")
            exit(0)

        #Create web server
        BaseFunctions.WriteLog("Starting gateway server...")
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
            objAPIModule = importlib.import_module(f"API.{strAPIMethod}")
            return objAPIModule.run(request)

        #Start web server
        BaseFunctions.WriteLog("Gateway server started")
        objApp.run(host='0.0.0.0', port=int(colConfig["Gateway"]["GWport"]), use_reloader=False)
        BaseFunctions.WriteLog("Gateway server stopped")
    else:
        BaseFunctions.WriteLog("Unable to start OMNITRACKER API gateway.", "CRITICAL")
        exit(0)