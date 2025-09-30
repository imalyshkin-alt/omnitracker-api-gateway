import Modules.BaseFunctions as BaseFunctions
import Modules.OMNIRACKER as OMNIRACKER
import os, threading, time

if __name__ == '__main__':
    #Read configuration file
    colConfig = BaseFunctions.LoadConfig(os.path.dirname(__file__))
    OMNIRACKER.InitializeConfig(colConfig)
    BaseFunctions.WriteLog(" Running OMNITRACKER API gateway")

    #Update and regenerate APIs documentation
    BaseFunctions.WriteLog("Trying to start gateway server...")
    objGatewayThread = threading.Thread(target=BaseFunctions.GenerateDocumentation, args=())
    objGatewayThread.daemon = True
    objGatewayThread.start()

    #Plan old logs deletion via schedulled task in separate thread
    BaseFunctions.WriteLog("Planing log deletion job...")
    objLogThread = threading.Thread(target=BaseFunctions.LogDeletionSchedule, args=())
    objLogThread.daemon = True
    objLogThread.start()

    #Start webserver in separate thread
    BaseFunctions.WriteLog("Trying to start gateway server...")
    objGatewayThread = threading.Thread(target=BaseFunctions.StartWebServer, args=())
    objGatewayThread.daemon = True
    objGatewayThread.start()


    #Each 10 seconds check that all functional threads is working and restart them, if not
    while True:
        if not objLogThread.is_alive():
            BaseFunctions.WriteLog("Log deletion thread stopped. Restarting...")
            objLogThread = threading.Thread(target=BaseFunctions.LogDeletionSchedule, args=())
            objLogThread.daemon = True
            objLogThread.start()
        if not objGatewayThread.is_alive():
            BaseFunctions.WriteLog("Gateway thread stopped. Restarting...")
            objGatewayThread = threading.Thread(target=BaseFunctions.StartWebServer, args=())
            objGatewayThread.daemon = True
            objGatewayThread.start()
        time.sleep(10)