from flask import Flask, request, abort
from payload import Payload

app = Flask(__name__)
app.config["DEBUG"] = False

@app.route('/api/payload', methods=['POST'])
def post():
    reqData = request.get_json()
    if 'payload_path' in reqData:
        p = Payload(reqData['payload_path'])
        p.generatePower()

        return "Created", 201
    else:
        abort(400)

app.run()