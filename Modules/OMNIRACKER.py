def ConnectToOMNITRACKER():
    OTapp = win32com.client.Dispatch("OtAut.OtApplication")
    objOtSession = OTapp.MakeSession("omnidev.xnet.kz", 5085, "kim", "")
    return objOtSession