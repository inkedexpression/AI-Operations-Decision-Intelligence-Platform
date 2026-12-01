from fastapi import FastAPI

app = FastAPI(title="AI Ops Decision")

@app.get("/health")
def health():
    return {'status':"ok"}

@app.get("/PatientID")
def PatientID():
    return {"ID":1}

@app.get("/investigation/{investagation_id}")
def get_investigation(investagation_id:int,verbose:bool=False):
    return {"investagation_id":investagation_id,"verbose":verbose}

@app.post("/echo")
def payload(payload:dict):
    return{'you_sent':payload}