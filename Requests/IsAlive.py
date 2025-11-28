def run(objRequest, colConfig): 
#objRequest - Recieved by gateway HTTP request (see Flask documentation)
    strAPIMethod = "GET" #Use the required type of request (GET, POST, PUT, PATCH, etc.)
    objResponse = {}
    intCode = 200 #HTTP response status code
    if objRequest.method == strAPIMethod:
        return "Gateway is alive", 200
    else:
        objResponse["Error"] = "Incorrect request"
        intCode = 404

    return objResponse, intCode