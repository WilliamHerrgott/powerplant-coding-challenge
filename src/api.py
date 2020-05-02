from flask_restful import Resource
from flask import Flask, request, abort
from ReadJson import openFile

app = Flask(__name__)
app.config["DEBUG"] = True

@app.route('/api/payload', methods=['POST'])
def post():
    reqData = request.get_json()
    if 'payload_path' in reqData:
        path = reqData['payload_path']
        toJson = openFile(path)
        return toJson, 201
    else:
        abort(400)

app.run()